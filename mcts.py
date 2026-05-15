from __future__ import annotations

import math
import random
import time
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

from game import GameState, Move, opponent


@dataclass
class MCTSNode:
    state: GameState
    parent: Optional["MCTSNode"] = None
    move: Optional[Move] = None
    children: List["MCTSNode"] = field(default_factory=list)
    visits: int = 0
    wins: float = 0.0
    untried_moves: List[Move] = field(default_factory=list)

    def __post_init__(self):
        if not self.untried_moves:
            self.untried_moves = self.state.legal_moves()

    def is_fully_expanded(self) -> bool:
        return len(self.untried_moves) == 0

    def best_child(self, c_param: float = 1.414) -> "MCTSNode":
        def uct(child: MCTSNode) -> float:
            if child.visits == 0:
                return float("inf")
            exploitation = child.wins / child.visits
            exploration = c_param * math.sqrt(math.log(self.visits + 1) / child.visits)
            return exploitation + exploration

        return max(self.children, key=uct)


def best_move(
    state: GameState,
    iterations: int = 800,
    ai_player: Optional[str] = None,
) -> Tuple[Optional[Move], float, float]:
    start = time.perf_counter()
    ai_player = ai_player or state.current_player
    root = MCTSNode(state.clone())

    if not root.untried_moves:
        return None, 0.0, time.perf_counter() - start

    for _ in range(iterations):
        node = _select(root)
        if not node.state.is_terminal():
            node = _expand(node)
        result = _simulate(node.state.clone(), ai_player)
        _backpropagate(node, result)

    if not root.children:
        return random.choice(root.untried_moves), 0.0, time.perf_counter() - start

    chosen = max(root.children, key=lambda child: child.visits)
    elapsed = time.perf_counter() - start
    win_rate = chosen.wins / chosen.visits if chosen.visits else 0.0
    return chosen.move, win_rate, elapsed


def _select(node: MCTSNode) -> MCTSNode:
    while not node.state.is_terminal() and node.is_fully_expanded() and node.children:
        node = node.best_child()
    return node


def _expand(node: MCTSNode) -> MCTSNode:
    move = node.untried_moves.pop(random.randrange(len(node.untried_moves)))
    child_state = node.state.clone()
    child_state.apply_move(move)
    child = MCTSNode(state=child_state, parent=node, move=move)
    node.children.append(child)
    return child


def _simulate(state: GameState, ai_player: str) -> float:
    safety_limit = 40
    while not state.is_terminal() and safety_limit > 0:
        moves = state.legal_moves()
        if not moves:
            break
        state.apply_move(random.choice(moves))
        safety_limit -= 1

    winner = state.check_winner()
    if winner == ai_player:
        return 1.0
    if winner == opponent(ai_player):
        return 0.0
    return 0.5


def _backpropagate(node: MCTSNode, result: float) -> None:
    while node is not None:
        node.visits += 1
        node.wins += result
        node = node.parent
