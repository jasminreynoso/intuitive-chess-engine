"""Basic evaluator sanity checks."""
from engine.board import Board
from engine.evaluator import Evaluator


def test_material_balance_initial():
    board = Board()
    evaluator = Evaluator()
    white_score = evaluator.evaluate(board, "white")["material"]
    black_score = evaluator.evaluate(board, "black")["material"]
    assert white_score == -black_score


def test_activity_score_nonzero():
    board = Board()
    evaluator = Evaluator()
    activity = evaluator.evaluate(board, "white")["activity"]
    assert activity > 0
