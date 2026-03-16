"""Main decision engine using intuitive heuristics."""
from __future__ import annotations

from typing import Dict, List, Tuple

from engine.board import Board, Move
from engine.evaluator import Evaluator
from engine.move_generator import MoveGenerator
from engine.risk_analysis import RiskAnalyzer


class IntuitiveEngine:
    """Choose moves using weighted heuristics and shallow search."""

    def __init__(self, depth: int = 2) -> None:
        self.depth = depth
        self.evaluator = Evaluator()
        self.risk = RiskAnalyzer()

    def choose_move(self, board: Board, color: str) -> Tuple[Move | None, Dict[str, float]]:
        generator = MoveGenerator(board)
        moves = generator.generate_legal_moves(color)
        if not moves:
            return None, {}

        scored_moves: List[Tuple[Move, Dict[str, float]]] = []
        for move in moves:
            breakdown = self._score_move(board, move)
            scored_moves.append((move, breakdown))

        scored_moves.sort(key=lambda item: item[1]["final_score"], reverse=True)
        return scored_moves[0]

    def _score_move(self, board: Board, move: Move) -> Dict[str, float]:
        """Score a move with evaluation, risk, and tactical heuristics."""
        color = move.piece.color
        category = MoveGenerator(board).categorize_move(move)
        base_eval = self.evaluator.evaluate(board, color)["total"]

        board.apply_move(move)
        post_eval = self.evaluator.evaluate(board, color)
        board.undo_move()

        eval_delta = post_eval["total"] - base_eval
        risk_data = self.risk.analyze(board, move)

        search_bonus = 0.0
        if self.depth > 0:
            board.apply_move(move)
            search_score = self._minimax(board, self.depth - 1, color, False)
            board.undo_move()
            search_bonus = 0.1 * search_score

        tactical_bonus = 0.0
        if move.captured:
            tactical_bonus += move.captured.value() * 0.4
        if category == "development":
            tactical_bonus += 0.3
        if category == "defense":
            tactical_bonus += 0.2
        if category == "attack":
            tactical_bonus += 0.4

        final_score = eval_delta + risk_data["score"] + tactical_bonus + search_bonus

        return {
            "eval_delta": eval_delta,
            "risk_score": risk_data["score"],
            "tactical_bonus": tactical_bonus,
            "search_bonus": search_bonus,
            "final_score": final_score,
            "category": category,
            **risk_data,
        }

    def analyze_moves(self, board: Board, color: str) -> List[Tuple[Move, Dict[str, float]]]:
        """Return analysis for all moves for CLI output."""
        generator = MoveGenerator(board)
        moves = generator.generate_legal_moves(color)
        return [(move, self._score_move(board, move)) for move in moves]

    def _minimax(self, board: Board, depth: int, color: str, maximizing: bool) -> float:
        if depth == 0:
            return self.evaluator.evaluate(board, color)["total"]

        current_color = color if maximizing else ("black" if color == "white" else "white")
        moves = MoveGenerator(board).generate_legal_moves(current_color)
        if not moves:
            return self.evaluator.evaluate(board, color)["total"]

        if maximizing:
            best = float("-inf")
            for move in moves:
                board.apply_move(move)
                best = max(best, self._minimax(board, depth - 1, color, False))
                board.undo_move()
            return best
        best = float("inf")
        for move in moves:
            board.apply_move(move)
            best = min(best, self._minimax(board, depth - 1, color, True))
            board.undo_move()
        return best
