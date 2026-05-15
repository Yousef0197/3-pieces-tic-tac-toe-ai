from __future__ import annotations

import math
import time
from typing import Optional, Tuple

from game import GameState, Move, WIN_LINES, opponent


def evaluate(state: GameState, ai_player: str) -> int:
    winner = state.check_winner()
    if winner == ai_player:
        return 10_000
    if winner == opponent(ai_player):
        return -10_000

    score = 0
    enemy = opponent(ai_player)

    for line in WIN_LINES:
        values = [state.board[r][c] for r, c in line]
        ai_count = values.count(ai_player)
        enemy_count = values.count(enemy)
        empty_count = values.count("")

        if ai_count > 0 and enemy_count == 0:
            score += {1: 10, 2: 80, 3: 1000}.get(ai_count, 0)
            if empty_count:
                score += 3
        elif enemy_count > 0 and ai_count == 0:
            score -= {1: 10, 2: 90, 3: 1000}.get(enemy_count, 0)
            if empty_count:
                score -= 3

    center = state.board[1][1]
    if center == ai_player:
        score += 15
    elif center == enemy:
        score -= 15

    corners = [(0, 0), (0, 2), (2, 0), (2, 2)]
    score += sum(5 for r, c in corners if state.board[r][c] == ai_player)
    score -= sum(5 for r, c in corners if state.board[r][c] == enemy)
    return score


def best_move(state: GameState, depth: int, ai_player: Optional[str] = None) -> Tuple[Optional[Move], int, float]:
    start = time.perf_counter()
    ai_player = ai_player or state.current_player

    maximizing = state.current_player == ai_player
    value, move = _minimax(state, depth, -math.inf, math.inf, maximizing, ai_player)
    elapsed = time.perf_counter() - start
    return move, int(value), elapsed


def _minimax(
    state: GameState,
    depth: int,
    alpha: float,
    beta: float,
    maximizing: bool,
    ai_player: str,
) -> Tuple[float, Optional[Move]]:
    if depth == 0 or state.is_terminal():
        return evaluate(state, ai_player), None

    moves = state.legal_moves()
    if not moves:
        return evaluate(state, ai_player), None

    best: Optional[Move] = None

    if maximizing:
        max_eval = -math.inf
        for move in _ordered_moves(moves):
            child = state.clone()
            child.apply_move(move)
            value, _ = _minimax(child, depth - 1, alpha, beta, False, ai_player)
            if value > max_eval:
                max_eval = value
                best = move
            alpha = max(alpha, value)
            if beta <= alpha:
                break
        return max_eval, best

    min_eval = math.inf
    for move in _ordered_moves(moves):
        child = state.clone()
        child.apply_move(move)
        value, _ = _minimax(child, depth - 1, alpha, beta, True, ai_player)
        if value < min_eval:
            min_eval = value
            best = move
        beta = min(beta, value)
        if beta <= alpha:
            break
    return min_eval, best


def _ordered_moves(moves):
    priority = {(1, 1): 0, (0, 0): 1, (0, 2): 1, (2, 0): 1, (2, 2): 1}
    return sorted(moves, key=lambda m: priority.get(m, 2))
