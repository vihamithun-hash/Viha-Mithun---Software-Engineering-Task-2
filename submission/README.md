# Milky Way Maths

A space-themed maths game for Infants School students (Kindergarten and Year 1), built in Python with Tkinter.

## About

The player picks a mission (Addition Asteroid, Minus Moon, or Cosmic Challenge), answers 10 multiple-choice maths questions, and earns a star for every correct answer. Getting an answer wrong costs one of 3 hearts, and scoring 8/10 or higher unlocks the next mission. Progress, a leaderboard, and per-level statistics are saved automatically and reloaded between sessions.

## Features

- 3 levels: Addition Asteroid, Minus Moon, and Cosmic Challenge (a mix of both)
- Multiple choice questions with 4 answer options
- Hearts system (3 lives per attempt) instead of a timer
- A rocket avatar the player can choose and change anytime
- A live progress bar during gameplay showing how close they are to passing
- A leaderboard with one entry per player per level, capped at the top 5
- A Mission Stats screen tracking attempts, best score, and stars earned per level
- Progress saves automatically after every round, pass or fail, and reloads on request

## Requirements

- Python 3.10 or later
- Tkinter (usually included with Python; on some Linux systems it needs to be installed separately with `sudo apt install python3-tk`)
- Pillow (third-party image library, used to load, resize, and crop every image in the game)

## Setup

It's recommended to run this inside a virtual environment, so Pillow doesn't need to be installed system-wide.

```bash
# Create a virtual environment
python3 -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install the one dependency
pip install pillow
```

## Running the game

```bash
python3 main.py
```

The window opens at 900x600. All images load from the `images/` folder using relative paths, so the whole project folder needs to stay together (don't move `main.py` out of this folder on its own).

## Project structure

| File | What it does |
|---|---|
| `main.py` | Starts the program |
| `app.py` | `MathsQuestApp` - the main controller; owns every shared object and handles switching between screens |
| `screens.py` | Every screen in the game (Title, Name Entry, Choose Rocket, Main Menu, How to Play, Level Select, Gameplay, Results, Leaderboard, Mission Stats, Load Mission) |
| `widgets.py` | `ThemedButton` - a custom Label-based button used everywhere instead of `tk.Button` |
| `assets.py` | `AssetManager` - loads, resizes, and caches every image |
| `constants.py` | Every fixed value in one place: colours, fonts, image paths, gameplay rules |
| `levels.py` | `Level` - describes each of the 3 missions |
| `level_manager.py` | `LevelManager` - tracks which levels are unlocked |
| `level_session.py` | `LevelSession` - manages score, hearts, and question progress for one playthrough |
| `question.py` | `Question`, `AdditionQuestion`, `SubtractionQuestion` - generates the maths problems |
| `student_profile.py` | `StudentProfile` - the current player's name and chosen rocket |
| `leaderboard.py` | `Leaderboard` - top scoring attempts, one per player per level |
| `mission_statistics.py` | `MissionStatistics`, `LevelStatistics` - attempt history per level |
| `progress_manager.py` | Reads and writes `progress.json` |
| `images/` | Every image asset (see the third-party resource register for sources) |

## Save data

Progress saves automatically to `progress.json` in this folder every time a level round ends. The leaderboard shows three benchmark scores (8/10 on each level) by default even with no save file present at all - these are set directly in `leaderboard.py`, not stored in the save file, so they can't be lost.

## Third-party resources

See the third-party resource register (submitted separately) for the source and licence of every image used, plus Pillow.