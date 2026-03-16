"""Positional evaluation for the intuitive engine."""
from __future__ import annotations

from typing import Dict, List, Tuple

from engine.board import Board
from engine.pieces import Pawn, Knight, Bishop, Rook, Queen, King

Position = Tuple[int, int]


class Evaluator:
    """Evaluate a board using positional heuristics."""

    def __init__(self) -> None:
        self.center_squares = {(3, 3), (3, 4), (4, 3), (4, 4)}

    def evaluate(self, board: Board, color: str) -> Dict[str, float]:
        """Return a breakdown of evaluation factors for the given color."""
        material = self._material_score(board, color)
        activity = self._activity_score(board, color)
        king_safety = self._king_safety(board, color)
        center = self._center_control(board, color)
        coordination = self._coordination(board, color)
        pawn_structure = self._pawn_structure(board, color)

        total = material + activity + king_safety + center + coordination + pawn_structure

        return {
            "material": material,
            "activity": activity,
            "king_safety": king_safety,
            "center_control": center,
            "coordination": coordination,
            "pawn_structure": pawn_structure,
            "total": total,
        }

    def _material_score(self, board: Board, color: str) -> float:
        score = 0.0
        for row in range(8):
            for col in range(8):
                piece = board.get_piece((row, col))
                if piece:
                    delta = piece.value()
                    score += delta if piece.color == color else -delta
        return score

    def _activity_score(self, board: Board, color: str) -> float:
        score = 0.0
        for row in range(8):
            for col in range(8):
                piece = board.get_piece((row, col))
                if piece and piece.color == color:
                    mobility = len(piece.get_possible_moves(board, (row, col)))
                    score += 0.1 * mobility
        return score

    def _king_safety(self, board: Board, color: str) -> float:
        king_pos = board.find_king(color)
        if king_pos is None:
            return -5.0
        score = 0.0
        row, col = king_pos
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                neighbor = (row + dr, col + dc)
                piece = board.get_piece(neighbor)
                if piece and piece.color == color:
                    score += 0.2
        if board.is_in_check(color):
            score -= 1.5
        return score

    def _center_control(self, board: Board, color: str) -> float:
        score = 0.0
        for square in self.center_squares:
            piece = board.get_piece(square)
            if piece:
                score += 0.3 if piece.color == color else -0.3
        return score

    def _coordination(self, board: Board, color: str) -> float:
        score = 0.0
        pieces = []
        for row in range(8):
            for col in range(8):
                piece = board.get_piece((row, col))
                if piece and piece.color == color:
                    pieces.append((piece, (row, col)))
        for piece, pos in pieces:
            supported = self._count_support(board, pos, color)
            score += 0.15 * supported
        return score

    def _count_support(self, board: Board, pos: Position, color: str) -> int:
        count = 0
        for row in range(8):
            for col in range(8):
                piece = board.get_piece((row, col))
                if piece and piece.color == color:
                    if pos in piece.get_possible_moves(board, (row, col)):
                        count += 1
        return count

    def _pawn_structure(self, board: Board, color: str) -> float:
        score = 0.0
        pawns_by_file: Dict[int, int] = {i: 0 for i in range(8)}
        for row in range(8):
            for col in range(8):
                piece = board.get_piece((row, col))
                if isinstance(piece, Pawn) and piece.color == color:
                    pawns_by_file[col] += 1
        for file_count in pawns_by_file.values():
            if file_count > 1:
                score -= 0.2 * (file_count - 1)
        return score
