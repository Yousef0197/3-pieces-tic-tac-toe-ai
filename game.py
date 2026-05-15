from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Tuple

Player = str
Move = Tuple[int, int]

WIN_LINES = [
    [(0, 0), (0, 1), (0, 2)],
    [(1, 0), (1, 1), (1, 2)],
    [(2, 0), (2, 1), (2, 2)],
    [(0, 0), (1, 0), (2, 0)],
    [(0, 1), (1, 1), (2, 1)],
    [(0, 2), (1, 2), (2, 2)],
    [(0, 0), (1, 1), (2, 2)],
    [(0, 2), (1, 1), (2, 0)],
]


@dataclass
class GameState:
    board: List[List[str]] = field(default_factory=lambda: [["" for _ in range(3)] for _ in range(3)])
    current_player: Player = "X"
    piece_history: dict = field(default_factory=lambda: {"X": [], "O": []})
    move_history: List[str] = field(default_factory=list)
    winner: Optional[Player] = None

    def clone(self) -> "GameState":
        return GameState(
            board=[row[:] for row in self.board],
            current_player=self.current_player,
            piece_history={"X": self.piece_history["X"][:], "O": self.piece_history["O"][:]},
            move_history=self.move_history[:],
            winner=self.winner,
        )

    def legal_moves(self) -> List[Move]:
        if self.winner:
            return []
        return [(r, c) for r in range(3) for c in range(3) if self.board[r][c] == ""]

    def apply_move(self, move: Move) -> bool:
        r, c = move
        if self.winner or not (0 <= r < 3 and 0 <= c < 3) or self.board[r][c] != "":
            return False

        player = self.current_player
        removed = None

        if len(self.piece_history[player]) >= 3:
            old_r, old_c = self.piece_history[player].pop(0)
            self.board[old_r][old_c] = ""
            removed = (old_r, old_c)

        self.board[r][c] = player
        self.piece_history[player].append((r, c))

        text = f"{player} -> ({r + 1}, {c + 1})"
        if removed:
            text += f" | removed oldest ({removed[0] + 1}, {removed[1] + 1})"
        self.move_history.append(text)

        self.winner = self.check_winner()
        if not self.winner:
            self.current_player = opponent(player)
        return True

    def check_winner(self) -> Optional[Player]:
        for line in WIN_LINES:
            values = [self.board[r][c] for r, c in line]
            if values[0] and values[0] == values[1] == values[2]:
                return values[0]
        return None

    def is_terminal(self) -> bool:
        return self.winner is not None or len(self.legal_moves()) == 0

    def reset(self) -> None:
        self.board = [["" for _ in range(3)] for _ in range(3)]
        self.current_player = "X"
        self.piece_history = {"X": [], "O": []}
        self.move_history = []
        self.winner = None


def opponent(player: Player) -> Player:
    return "O" if player == "X" else "X"


def new_game() -> GameState:
    return GameState()
