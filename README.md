# 3-Pieces Tic-Tac-Toe AI

A complete Python Streamlit project for **3-Pieces Tic-Tac-Toe AI**.

## Features

- 3x3 Tic-Tac-Toe board
- Two players: X and O
- Each player can have only 3 pieces maximum
- When a player places a 4th piece, their oldest piece is removed automatically
- Win detection for rows, columns, and diagonals
- Human vs AI mode
- AI vs AI mode
- Move history
- Computation time display
- Winner display
- Experiments page

## AI Algorithms

### Alpha-Beta Pruning

- Depth-limited minimax
- Supported depths: 2, 5, 10
- Heuristic evaluation function based on:
  - Winning lines
  - Two-in-a-row threats
  - Center control
  - Corner control

### Monte Carlo Tree Search

Includes:

- Selection
- Expansion
- Simulation
- Backpropagation

## Experiments

Supported matchups:

- AlphaBeta vs AlphaBeta
- AlphaBeta vs MCTS
- MCTS vs MCTS

## Project Structure

```text
3-pieces-tic-tac-toe-ai/
├── app.py
├── game.py
├── alpha_beta.py
├── mcts.py
├── experiments.py
├── requirements.txt
└── README.md
```

## Installation

```bash
pip install -r requirements.txt
```

## Run

```bash
streamlit run app.py
```

## Notes

This project is written entirely in Python and is ready for GitHub upload.
