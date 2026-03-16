"""Command-line interface to play against the engine."""
from __future__ import annotations

from typing import Tuple

from engine.board import Board, Move
from engine.engine import IntuitiveEngine
from engine.move_generator import MoveGenerator


def parse_move(move_str: str) -> Tuple[int, int, int, int, str | None]:
    move_str = move_str.strip().lower()
    if len(move_str) not in (4, 5):
        raise ValueError("Move must be in format e2e4 or e7e8q")
    start = Board.square_to_pos(move_str[:2])
    end = Board.square_to_pos(move_str[2:])
    promotion = move_str[4] if len(move_str) == 5 else None
    return start[0], start[1], end[0], end[1], promotion


def print_board(board: Board) -> None:
    print("\n  a b c d e f g h")
    for row_idx, row in enumerate(board.grid):
        rank = 8 - row_idx
        row_str = " ".join(piece.symbol() if piece else "." for piece in row)
        print(f"{rank} {row_str} {rank}")
    print("  a b c d e f g h\n")


def main() -> None:
    board = Board()
    engine = IntuitiveEngine()

    print("Welcome to Intuitive Chess Engine!")
    print("Enter moves like e2e4. Type 'quit' to exit.\n")

    while True:
        print_board(board)
        if board.turn == "white":
            user_move = input("Your move (white): ")
            if user_move.lower() in {"quit", "exit"}:
                break
            try:
                sr, sc, er, ec, promotion = parse_move(user_move)
            except ValueError as exc:
                print(f"Invalid input: {exc}")
                continue
            piece = board.get_piece((sr, sc))
            if not piece or piece.color != "white":
                print("No white piece on that square.")
                continue
            move = Move(start=(sr, sc), end=(er, ec), piece=piece, promotion=promotion)
            legal_moves = MoveGenerator(board).generate_legal_moves("white")
            if not any(m.start == move.start and m.end == move.end for m in legal_moves):
                print("That move is not legal.")
                continue
            board.apply_move(move)
        else:
            print("Engine thinking...")
            best_move, analysis = engine.choose_move(board, "black")
            if not best_move:
                print("No legal moves available.")
                break
            print("Engine analysis:")
            print(f"Move: {best_move.uci()}")
            print(f"Material impact: {analysis.get('material_gain', 0):+.1f}")
            print(f"Center control bonus: {analysis.get('positional_gain', 0):+.1f}")
            print(f"Risk exposure: {analysis.get('risk', 0):+.1f}")
            print(f"Final score: {analysis.get('final_score', 0):+.2f}")
            print(f"Chosen move: {best_move.uci()}\n")
            board.apply_move(best_move)


if __name__ == "__main__":
    main()
