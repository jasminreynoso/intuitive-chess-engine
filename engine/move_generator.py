"""Move generation and classification."""
from __future__ import annotations

from typing import Dict, List, Tuple

from engine.board import Board, Move, Position
from engine.pieces import Piece, Pawn, Knight, Bishop, Rook, Queen, King


class MoveGenerator:
    """Generate and classify legal moves for a given side."""

    def __init__(self, board: Board) -> None:
        self.board = board

    def generate_legal_moves(self, color: str) -> List[Move]:
        candidates = self.generate_candidate_moves(color)
        legal_moves = []
        for move in candidates:
            self.board.apply_move(move)
            if not self.board.is_in_check(color):
                legal_moves.append(move)
            self.board.undo_move()
        return legal_moves

    def generate_candidate_moves(self, color: str) -> List[Move]:
        moves: List[Move] = []
        for row in range(8):
            for col in range(8):
                piece = self.board.get_piece((row, col))
                if piece and piece.color == color:
                    for target in piece.get_possible_moves(self.board, (row, col)):
                        promotion = None
                        if isinstance(piece, Pawn) and target[0] in (0, 7):
                            promotion = "q"
                        moves.append(Move(start=(row, col), end=target, piece=piece, promotion=promotion))
        return moves

    def categorize_move(self, move: Move) -> str:
        """Categorize a move into attack, defense, development, or positional."""
        target_piece = self.board.get_piece(move.end)
        if target_piece and target_piece.color != move.piece.color:
            return "attack"

        if isinstance(move.piece, (Knight, Bishop, Queen, Rook)):
            if move.piece.has_moved is False:
                return "development"

        if self._is_defensive(move):
            return "defense"

        return "positional"

    def _is_defensive(self, move: Move) -> bool:
        """Detect if a move covers the king or blocks a check."""
        color = move.piece.color
        was_in_check = self.board.is_in_check(color)
        self.board.apply_move(move)
        is_in_check = self.board.is_in_check(color)
        self.board.undo_move()
        return was_in_check and not is_in_check

    def moves_by_category(self, color: str) -> Dict[str, List[Move]]:
        categorized: Dict[str, List[Move]] = {
            "attack": [],
            "defense": [],
            "development": [],
            "positional": [],
        }
        for move in self.generate_legal_moves(color):
            category = self.categorize_move(move)
            categorized[category].append(move)
        return categorized
