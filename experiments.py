from __future__ import annotations

import time
from typing import Dict, List

import pandas as pd

from alpha_beta import best_move as alpha_beta_move
from game import GameState
from mcts import best_move as mcts_move


def choose_move(state: GameState, agent: str, depth: int = 5, iterations: int = 800):
    if agent == "AlphaBeta":
        move, score, elapsed = alpha_beta_move(state, depth=depth, ai_player=state.current_player)
        return move, score, elapsed
    if agent == "MCTS":
        move, score, elapsed = mcts_move(state, iterations=iterations, ai_player=state.current_player)
        return move, score, elapsed
    raise ValueError(f"Unknown agent: {agent}")


def play_game(agent_x: str, agent_o: str, depth: int = 5, iterations: int = 800, max_turns: int = 40) -> Dict:
    state = GameState()
    total_time = {"X": 0.0, "O": 0.0}

    for turn in range(max_turns):
        agent = agent_x if state.current_player == "X" else agent_o
        player = state.current_player
        move, score, elapsed = choose_move(state, agent, depth=depth, iterations=iterations)
        total_time[player] += elapsed
        if move is None:
            break
        state.apply_move(move)
        if state.winner:
            break

    return {
        "Winner": state.winner or "Draw",
        "Turns": len(state.move_history),
        "X Agent": agent_x,
        "O Agent": agent_o,
        "X Time (s)": round(total_time["X"], 4),
        "O Time (s)": round(total_time["O"], 4),
        "History": " | ".join(state.move_history),
    }


def run_matchup(agent_x: str, agent_o: str, games: int = 10, depth: int = 5, iterations: int = 800) -> pd.DataFrame:
    rows: List[Dict] = []
    start = time.perf_counter()
    for i in range(games):
        result = play_game(agent_x, agent_o, depth=depth, iterations=iterations)
        result["Game"] = i + 1
        rows.append(result)
    df = pd.DataFrame(rows)
    df.attrs["total_time"] = round(time.perf_counter() - start, 4)
    return df


def summarize(df: pd.DataFrame) -> pd.DataFrame:
    return df["Winner"].value_counts().rename_axis("Result").reset_index(name="Count")
