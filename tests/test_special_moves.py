"""Tests for castling, en passant, and promotion."""
from engine.board import Board, Move
from engine.move_generator import MoveGenerator
from engine.pieces import King, Rook, Pawn


def empty_board() -> Board:
    board = Board()
    board.grid = [[None for _ in range(8)] for _ in range(8)]
    board.turn = "white"
    board.move_history = []
    board.en_passant_target = None
    return board


def test_kingside_castling():
    board = empty_board()
    board.set_piece((7, 4), King("white"))
    board.set_piece((7, 7), Rook("white"))
    move = Move(start=(7, 4), end=(7, 6), piece=board.get_piece((7, 4)))
    legal = MoveGenerator(board).generate_legal_moves("white")
    assert any(m.start == move.start and m.end == move.end for m in legal)
    board.apply_move(move)
    assert isinstance(board.get_piece((7, 5)), Rook)
    assert board.get_piece((7, 7)) is None


def test_en_passant_capture():
    board = empty_board()
    white_pawn = Pawn("white")
    black_pawn = Pawn("black")
    board.set_piece((3, 4), white_pawn)  # e5
    board.set_piece((1, 3), black_pawn)  # d7
    board.turn = "black"
    black_move = Move(start=(1, 3), end=(3, 3), piece=black_pawn)
    board.apply_move(black_move)
    assert board.en_passant_target == (2, 3)
    board.turn = "white"
    ep_move = Move(start=(3, 4), end=(2, 3), piece=white_pawn)
    legal = MoveGenerator(board).generate_legal_moves("white")
    assert any(m.start == ep_move.start and m.end == ep_move.end for m in legal)
    board.apply_move(ep_move)
    assert board.get_piece((3, 3)) is None
    assert board.get_piece((2, 3)) is not None


def test_pawn_promotion():
    board = empty_board()
    pawn = Pawn("white")
    board.set_piece((1, 0), pawn)  # a7
    move = Move(start=(1, 0), end=(0, 0), piece=pawn, promotion="q")
    board.apply_move(move)
    promoted = board.get_piece((0, 0))
    assert promoted is not None
    assert promoted.symbol().lower() == "q"
