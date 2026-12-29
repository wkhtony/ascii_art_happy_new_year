"""煙火粒子系統：發射、爆炸、淡出與多顆煙火管理。"""

import math
import random

from config import (
    FIREWORK_PALETTES,
    BRIGHT_FIREWORK_PALETTES,
    PARTICLE_CHARS,
    GRAVITY,
    DRAG,
    RISE_SPEED_MIN,
    RISE_SPEED_MAX,
    EXPLODE_PARTICLES_MIN,
    EXPLODE_PARTICLES_MAX,
    PARTICLE_LIFE_MIN,
    PARTICLE_LIFE_MAX,
    SPAWN_INTERVAL_MIN,
    SPAWN_INTERVAL_MAX,
    BRIGHT_WHITE,
    GOLD,
)


class Particle:
    """單一煙火粒子。"""

    def __init__(
        self, x, y, vx, vy, color, life, char="*", gravity=GRAVITY, drag=DRAG, bold=False
    ):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.life = life
        self.max_life = life
        self.char = char
        self.gravity = gravity
        self.drag = drag
        self.bold = bold

    @property
    def alive(self):
        return self.life > 0

    def update(self):
        self.vx *= self.drag
        self.vy = self.vy * self.drag + self.gravity
        self.x += self.vx
        self.y += self.vy
        self.life -= 1

    def current_char(self):
        ratio = 1.0 - (self.life / self.max_life)
        idx = int(ratio * len(PARTICLE_CHARS))
        idx = max(0, min(idx, len(PARTICLE_CHARS) - 1))
        return PARTICLE_CHARS[idx]

    def draw(self, frame):
        x = int(round(self.x))
        y = int(round(self.y))
        if 0 <= x < frame.width and 0 <= y < frame.height:
            frame.set(x, y, self.current_char(), self.color, bold=self.bold)


class Firework:
    """一顆煙火：先向上飛升，到達目標高度後爆炸成放射狀粒子。

    scale 控制爆炸規模，大於 1 時會產生更大、更持久的煙火，
    並額外加入內圈與更多中心閃光。
    """

    def __init__(self, x, target_y, palette=None, scale=1.0):
        self.x = float(x)
        self.y = float(target_y + random.randint(8, 16))
        self.target_y = float(target_y)
        self.palette = palette or random.choice(FIREWORK_PALETTES)
        self.color = random.choice(self.palette)
        self.scale = scale
        self.vy = -random.uniform(RISE_SPEED_MIN, RISE_SPEED_MAX)
        self.vx = random.uniform(-0.12, 0.12)
        self.state = "rising"
        self.particles = []
        self.trail = []

    def _burst(self, count, speed_min, speed_max, life_scale, palette, bold=False):
        base_angle = random.random() * math.tau
        # 速度隨 scale 放大，但成長幅度較平緩，避免粒子一閃即逝
        speed_factor = 0.5 + 0.5 * self.scale
        for i in range(count):
            angle = base_angle + (math.tau * i / count) + random.uniform(-0.12, 0.12)
            speed = random.uniform(speed_min, speed_max) * speed_factor
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed * 0.55  # 終端字元較高，垂直方向壓縮
            color = random.choice(palette)
            life = int(
                random.randint(PARTICLE_LIFE_MIN, PARTICLE_LIFE_MAX) * life_scale
            )
            self.particles.append(
                Particle(
                    self.x,
                    self.y,
                    vx,
                    vy,
                    color,
                    life,
                    gravity=GRAVITY * 0.7,
                    bold=bold,
                )
            )

    def explode(self):
        self.state = "exploded"
        is_large = self.scale >= 1.6
        count = int(
            random.randint(EXPLODE_PARTICLES_MIN, EXPLODE_PARTICLES_MAX)
            * self.scale
            * (1.2 if is_large else 1.0)
        )
        life_scale = 0.7 + 0.5 * self.scale

        if is_large:
            # 大型煙火：使用高亮度配色與粗體，讓效果更醒目
            outer_palette = random.choice(BRIGHT_FIREWORK_PALETTES)
            self._burst(count, 0.35, 1.35, life_scale, outer_palette, bold=True)
            inner_palette = random.choice(BRIGHT_FIREWORK_PALETTES)
            self._burst(
                max(16, count // 2),
                0.15,
                0.6,
                life_scale * 0.8,
                inner_palette,
                bold=True,
            )
        else:
            self._burst(count, 0.35, 1.35, life_scale, self.palette)

        # 中心閃光
        flash_count = int(6 * self.scale)
        for _ in range(flash_count):
            self.particles.append(
                Particle(
                    self.x,
                    self.y,
                    random.uniform(-0.2, 0.2),
                    random.uniform(-0.2, 0.2),
                    BRIGHT_WHITE,
                    random.randint(6, 12),
                    char="✦",
                    gravity=0.0,
                    bold=is_large,
                )
            )

    def update(self):
        if self.state == "rising":
            self.trail.append((self.x, self.y))
            if len(self.trail) > 6:
                self.trail.pop(0)
            self.x += self.vx
            self.y += self.vy
            self.vy += 0.012  # 輕微減速
            if self.y <= self.target_y or self.vy >= 0:
                self.explode()
        else:
            for p in self.particles:
                p.update()
            self.particles = [p for p in self.particles if p.alive]

    @property
    def alive(self):
        if self.state == "rising":
            return True
        return bool(self.particles)

    def lights(self):
        """回傳此煙火目前的光源，供海面反射使用：(x, y, 顏色, 強度)。"""
        if self.state == "rising":
            return [(self.x, self.y, self.color, 0.8)]
        return [
            (p.x, p.y, p.color, min(1.0, p.life / p.max_life))
            for p in self.particles
        ]

    def draw(self, frame):
        if self.state == "rising":
            # 尾跡
            for i, (tx, ty) in enumerate(self.trail):
                x = int(round(tx))
                y = int(round(ty))
                if 0 <= x < frame.width and 0 <= y < frame.height:
                    ch = "." if i < len(self.trail) - 2 else "·"
                    frame.set(x, y, ch, GOLD)
            x = int(round(self.x))
            y = int(round(self.y))
            if 0 <= x < frame.width and 0 <= y < frame.height:
                frame.set(x, y, "▲", self.color, bold=True)
        else:
            for p in self.particles:
                p.draw(frame)


class FireworksManager:
    """管理多顆煙火：定時生成、更新與繪製。"""

    def __init__(self, width, height, fps=30, max_fireworks=6, spawn_scale=1.0):
        self.width = width
        self.height = height
        self.fps = fps
        self.max_fireworks = max_fireworks
        self.spawn_scale = spawn_scale
        self.fireworks = []
        self.timer = 0.0
        self.next_spawn = self._next_interval()

    def _next_interval(self):
        return random.uniform(SPAWN_INTERVAL_MIN, SPAWN_INTERVAL_MAX) / self.spawn_scale

    def spawn(self):
        if len(self.fireworks) >= self.max_fireworks:
            return
        # 偶爾施放大型煙火（約 12% 機率）
        if random.random() < 0.12:
            x = random.randint(int(self.width * 0.25), int(self.width * 0.75))
            target_y = random.randint(1, max(2, int(self.height * 0.25)))
            scale = random.uniform(2.4, 3.4)
            self.fireworks.append(Firework(x, target_y, scale=scale))
            return
        x = random.randint(int(self.width * 0.08), int(self.width * 0.92))
        target_y = random.randint(1, max(2, int(self.height * 0.45)))
        self.fireworks.append(Firework(x, target_y))

    def update(self, dt):
        self.timer += dt
        if self.timer >= self.next_spawn:
            self.timer = 0.0
            self.next_spawn = self._next_interval()
            self.spawn()
        for fw in self.fireworks:
            fw.update()
        self.fireworks = [fw for fw in self.fireworks if fw.alive]

    def draw(self, frame):
        for fw in self.fireworks:
            fw.draw(frame)

    def lights(self):
        """收集所有煙火的光源，供海面反射使用。"""
        result = []
        for fw in self.fireworks:
            result.extend(fw.lights())
        return result
