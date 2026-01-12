# Robot Grid Game

A small autonomous robot arena (Tkinter GUI) with random walls, robots that move and shoot, and a headless simulation mode.

![GUI screenshot](gui.png)

## Quick Start

**macOS users** (most common case): If you're using pyenv or Homebrew Python, use Python from python.org:
```bash
# Try Python 3.13 first, or 3.14 if you have it
/Library/Frameworks/Python.framework/Versions/3.13/bin/python3 main.py
```

**Other systems**: Run directly:
```bash
python3 main.py
```

**Install Python** (if needed):
- **macOS**: Download from [python.org](https://www.python.org/downloads/) (includes tkinter)
- **Linux**: `sudo apt install python3 python3-tk` (Debian/Ubuntu)
- **Windows**: Download from [python.org](https://www.python.org/downloads/) (includes tkinter)

## Usage

- **Run GUI** (default):
  - **macOS** (if default python3 fails): `/Library/Frameworks/Python.framework/Versions/3.13/bin/python3 main.py`
  - **Other systems**: `python3 main.py`

- **Run headless simulation** (prints grids + events):
  - **macOS** (if default python3 fails): `/Library/Frameworks/Python.framework/Versions/3.13/bin/python3 main.py --nogui`
  - **Other systems**: `python3 main.py --nogui`

Quick config (edit `main.py` constants):
- `GRID_SIZE` — grid size
- `WALL_PROB` — wall density
- `SHOOT_PROB` — shoot vs move probability
- `MAX_HEALTH` — robot health
