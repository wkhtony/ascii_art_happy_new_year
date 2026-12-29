# New Year ASCII Animation Project Plan

## Project Overview

Build a Python-based ASCII animation project showcasing the Hong Kong Victoria Harbour night skyline, firework effects, and a New Year celebration atmosphere. All visuals are rendered using ASCII characters and ANSI color codes, with the animation running in the terminal.

## Project Goals

1. Recreate the Hong Kong Victoria Harbour night skyline in ASCII art
2. Simulate firework explosions with colored ASCII
3. Create a New Year celebration atmosphere (ASCII text, decorative elements)
4. Implement firework and building light animations in Python
5. Provide a single Python script to generate and play the animation

## Project Structure

```
ascii_happy_new_year/
├── plan.md                    # This planning document
├── README.md                  # Project description and usage
├── requirements.txt           # Python dependencies
├── ascii_art.py               # ASCII art resources (skyline, New Year text, decorations)
├── fireworks.py               # Firework particle system and explosion animation logic
├── buildings.py               # Victoria Harbour buildings and light animation
├── animation.py               # Animation coordinator, frame rate control, terminal output
├── firework_demo.py           # Standalone firework demo (fireworks only)
├── main.py                    # Program entry point, integrates all modules
├── config.py                  # Configuration (colors, size, frame rate, message)
├── demo.gif                   # README demo GIF
└── tools/
    └── make_gif.py            # Tool to generate the demo GIF (requires Pillow and ffmpeg)
```

## Module Responsibilities

### config.py
- Define ANSI color codes (red, green, blue, yellow, magenta, cyan, white, etc.)
- Terminal width and height settings
- Animation frame rate (FPS)
- New Year greeting text content
- Firework color palettes and particle count settings

### ascii_art.py
- Victoria Harbour skyline ASCII art (landmark silhouettes such as ICC, Central, Tsim Sha Tsui)
- New Year celebration text ASCII art (e.g. "HAPPY NEW YEAR", "2027")
- Decorative elements (stars, balloons, streamers)
- Building window light on/off patterns (random twinkling)

### fireworks.py
- Particle class (position, velocity, color, lifetime)
- Firework launch trail (rising upward)
- Explosion effect (radial particle spread)
- Management of multiple simultaneous firework explosions
- Fade-out effect for residual firework particles

### buildings.py
- ASCII representation of buildings on both sides of Victoria Harbour
- Building windows randomly lighting up and going dark (simulating night lights)
- Water surface reflection effect (ASCII wave characters)
- Boat movement animation (Star Ferry silhouette)

### animation.py
- Terminal screen clearing and cursor control (ANSI escape sequences)
- Frame rate control and time synchronization
- Multi-layer compositing (background water → buildings → fireworks → foreground text)
- Keyboard interrupt handling (graceful exit on Ctrl+C)

### main.py
- Initialize all modules
- Main animation loop
- Argument parsing (command-line options: duration, frame rate, message, etc.)

## Technical Implementation Details

### Color Handling
Use ANSI color escape sequences for colored terminal output:
- `\033[31m` red, `\033[32m` green, `\033[33m` yellow, `\033[34m` blue, `\033[35m` magenta, `\033[36m` cyan, `\033[37m` white
- Optional bold and blink effects

### Animation Principles
- Clear the terminal screen each frame and redraw all elements
- Control frame rate with `time.sleep(1/fps)`
- Firework particles use physics simulation (gravity, drag)

### Cross-Platform Considerations
- Primarily supports macOS Terminal and iTerm2
- Windows uses the `colorama` package for ANSI color compatibility
- Automatic terminal size detection (`shutil.get_terminal_size`)

## Dependencies

- Python 3.8+
- `colorama` (Windows color compatibility, optional)
- No other external dependencies (standard library only)

## Usage

```bash
cd ascii_happy_new_year
python3 main.py
```

Options:
- `--duration 30`: Animation duration in seconds
- `--fps 30`: Frame rate setting
- `--message "新年快樂"`: Custom greeting text

## Next Steps

1. After confirming this planning document, switch to Code mode to begin implementation
2. First create `config.py` and `ascii_art.py` to lay the foundation
3. Implement the core animation logic in `fireworks.py` and `buildings.py`
4. Integrate `animation.py` and `main.py`
5. Test and tune the animation effects
