# Chess Game

A Python chess board project built with Pygame and NumPy. It is a small desktop exercise, not a rated chess engine or a claim of complete tournament-rule coverage.

## Start the app

Use a Python virtual environment and run from the repository root so relative assets resolve:

```bash
python -m pip install -r requirements.txt
python src/main.py
```

[Entry point](src/main.py) · [Dependencies](requirements.txt) · [Source](src/)

Good review exercise: follow a board interaction from mouse input to board state and rendering. Before claiming rule coverage, add repeatable tests for legal moves, king safety, castling and promotion independently of the graphical interface.
