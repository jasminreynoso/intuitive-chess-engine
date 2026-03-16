"""Risk versus reward analysis for candidate moves."""
from __future__ import annotations

from typing import Dict

from engine.board import Board, Move
from engine.evaluator import Evaluator


class RiskAnalyzer:
    """Score moves based on potential gain versus risk exposure."""

    def __init__(self, risk_weight: float = 1.2) -> None:
        self.risk_weight = risk_weight
        self.evaluator = Evaluator()

    def analyze(self, board: Board, move: Move) -> Dict[str, float]:
        """Return gain, risk, and risk-adjusted score for a move."""
        color = move.piece.color
        opponent = "black" if color == "white" else "white"

        baseline = self.evaluator.evaluate(board, color)["total"]

        board.apply_move(move)
        post_eval = self.evaluator.evaluate(board, color)
        opponent_eval = self.evaluator.evaluate(board, opponent)
        board.undo_move()

        material_gain = 0.0
        target_piece = board.get_piece(move.end)
        if target_piece and target_piece.color != color:
            material_gain = target_piece.value()

        positional_gain = post_eval["center_control"] + post_eval["activity"]
        threat_gain = max(0.0, post_eval["coordination"] - baseline)
        gain = material_gain + positional_gain + threat_gain

        piece_exposure = self._piece_exposure(board, move)
        king_risk = max(0.0, opponent_eval["activity"] - post_eval["king_safety"])
        counter_risk = self._counterattack_risk(board, move)

        risk = piece_exposure + king_risk + counter_risk
        score = gain - (risk * self.risk_weight)

        return {
            "gain": gain,
            "risk": risk,
            "score": score,
            "material_gain": material_gain,
            "positional_gain": positional_gain,
            "threat_gain": threat_gain,
            "piece_exposure": piece_exposure,
            "counter_risk": counter_risk,
            "king_risk": king_risk,
        }

    def _piece_exposure(self, board: Board, move: Move) -> float:
        """Penalize moves that move into attacked squares."""
        opponent = "black" if move.piece.color == "white" else "white"
        board.apply_move(move)
        attacked = self._square_attacked(board, move.end, opponent)
        board.undo_move()
        return 1.0 if attacked else 0.0

    def _counterattack_risk(self, board: Board, move: Move) -> float:
        """Simple check: if the moved piece can be captured immediately."""
        opponent = "black" if move.piece.color == "white" else "white"
        board.apply_move(move)
        risk = 0.0
        for row in range(8):
            for col in range(8):
                piece = board.get_piece((row, col))
                if piece and piece.color == opponent:
                    if move.end in piece.get_possible_moves(board, (row, col)):
                        risk = max(risk, move.piece.value() * 0.3)
        board.undo_move()
        return risk

    def _square_attacked(self, board: Board, square: tuple[int, int], attacker_color: str) -> bool:
        return board.is_square_attacked(square, attacker_color)
