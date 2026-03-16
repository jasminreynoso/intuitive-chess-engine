"""Chess piece definitions and move generation."""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple, Optional

Position = Tuple[int, int]


@dataclass
class Piece:
    """Base class for chess pieces."""

    color: str
    has_moved: bool = False

    def get_possible_moves(self, board: "Board", pos: Position) -> List[Position]:
        raise NotImplementedError

    def symbol(self) -> str:
        raise NotImplementedError

    def value(self) -> int:
        raise NotImplementedError

    def copy(self) -> "Piece":
        return type(self)(self.color, self.has_moved)

    def promote(self, kind: str) -> "Piece":
        mapping = {"q": Queen, "r": Rook, "b": Bishop, "n": Knight}
        piece_cls = mapping.get(kind.lower(), Queen)
        return piece_cls(self.color)


class Pawn(Piece):
    def get_possible_moves(self, board: "Board", pos: Position) -> List[Position]:
        moves: List[Position] = []
        direction = -1 if self.color == "white" else 1
        row, col = pos
        forward = (row + direction, col)
        if board.get_piece(forward) is None:
            moves.append(forward)
            start_row = 6 if self.color == "white" else 1
            double_forward = (row + 2 * direction, col)
            if row == start_row and board.get_piece(double_forward) is None:
                moves.append(double_forward)
        for delta_col in (-1, 1):
            capture_pos = (row + direction, col + delta_col)
            target = board.get_piece(capture_pos)
            if target and target.color != self.color:
                moves.append(capture_pos)
            if board.en_passant_target == capture_pos:
                moves.append(capture_pos)
        return [move for move in moves if 0 <= move[0] < 8 and 0 <= move[1] < 8]

    def symbol(self) -> str:
        return "P" if self.color == "white" else "p"

    def value(self) -> int:
        return 1


class Knight(Piece):
    def get_possible_moves(self, board: "Board", pos: Position) -> List[Position]:
        deltas = [
            (2, 1),
            (2, -1),
            (-2, 1),
            (-2, -1),
            (1, 2),
            (1, -2),
            (-1, 2),
            (-1, -2),
        ]
        moves = []
        row, col = pos
        for dr, dc in deltas:
            target = (row + dr, col + dc)
            if 0 <= target[0] < 8 and 0 <= target[1] < 8:
                piece = board.get_piece(target)
                if piece is None or piece.color != self.color:
                    moves.append(target)
        return moves

    def symbol(self) -> str:
        return "N" if self.color == "white" else "n"

    def value(self) -> int:
        return 3


class Bishop(Piece):
    def get_possible_moves(self, board: "Board", pos: Position) -> List[Position]:
        return _ray_moves(board, pos, self.color, [(1, 1), (1, -1), (-1, 1), (-1, -1)])

    def symbol(self) -> str:
        return "B" if self.color == "white" else "b"

    def value(self) -> int:
        return 3


class Rook(Piece):
    def get_possible_moves(self, board: "Board", pos: Position) -> List[Position]:
        return _ray_moves(board, pos, self.color, [(1, 0), (-1, 0), (0, 1), (0, -1)])

    def symbol(self) -> str:
        return "R" if self.color == "white" else "r"

    def value(self) -> int:
        return 5


class Queen(Piece):
    def get_possible_moves(self, board: "Board", pos: Position) -> List[Position]:
        return _ray_moves(
            board,
            pos,
            self.color,
            [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)],
        )

    def symbol(self) -> str:
        return "Q" if self.color == "white" else "q"

    def value(self) -> int:
        return 9


class King(Piece):
    def get_possible_moves(self, board: "Board", pos: Position) -> List[Position]:
        moves = []
        row, col = pos
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                target = (row + dr, col + dc)
                if 0 <= target[0] < 8 and 0 <= target[1] < 8:
                    piece = board.get_piece(target)
                    if piece is None or piece.color != self.color:
                        moves.append(target)
        if board.can_castle(self.color, "king"):
            moves.append((row, col + 2))
        if board.can_castle(self.color, "queen"):
            moves.append((row, col - 2))
        return moves

    def symbol(self) -> str:
        return "K" if self.color == "white" else "k"

    def value(self) -> int:
        return 100


def _ray_moves(board: "Board", pos: Position, color: str, directions: List[Tuple[int, int]]) -> List[Position]:
    moves: List[Position] = []
    for dr, dc in directions:
        row, col = pos
        while True:
            row += dr
            col += dc
            if not (0 <= row < 8 and 0 <= col < 8):
                break
            piece = board.get_piece((row, col))
            if piece is None:
                moves.append((row, col))
            else:
                if piece.color != color:
                    moves.append((row, col))
                break
    return moves


from engine.board import Board  # noqa: E402  # avoid circular import in type checking
