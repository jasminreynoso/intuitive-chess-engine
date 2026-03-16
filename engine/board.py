"""Board representation and move application."""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Tuple

from engine.pieces import (
    Piece,
    Pawn,
    Knight,
    Bishop,
    Rook,
    Queen,
    King,
)

Position = Tuple[int, int]


@dataclass
class Move:
    """Represents a move from one square to another."""

    start: Position
    end: Position
    piece: Piece
    captured: Optional[Piece] = None
    promotion: Optional[str] = None
    prev_en_passant: Optional[Position] = None
    prev_piece_has_moved: Optional[bool] = None
    prev_rook_has_moved: Optional[bool] = None

    def uci(self) -> str:
        return f"{Board.pos_to_square(self.start)}{Board.pos_to_square(self.end)}"


class Board:
    """Chess board with piece placement and move history."""

    def __init__(self) -> None:
        self.grid: List[List[Optional[Piece]]] = [[None for _ in range(8)] for _ in range(8)]
        self.turn: str = "white"
        self.move_history: List[Move] = []
        self.en_passant_target: Optional[Position] = None
        self._setup_starting_position()

    @classmethod
    def from_fen(cls, fen: str) -> "Board":
        """Create a board from a FEN string."""
        parts = fen.strip().split()
        if len(parts) < 4:
            raise ValueError("FEN must have at least 4 fields")

        board_part, turn_part, castling_part, en_passant_part = parts[:4]
        rows = board_part.split("/")
        if len(rows) != 8:
            raise ValueError("FEN board must have 8 ranks")

        board = cls.__new__(cls)
        board.grid = [[None for _ in range(8)] for _ in range(8)]
        board.turn = "white" if turn_part == "w" else "black"
        board.move_history = []
        board.en_passant_target = None

        piece_map = {
            "p": Pawn,
            "n": Knight,
            "b": Bishop,
            "r": Rook,
            "q": Queen,
            "k": King,
        }

        for row_idx, row in enumerate(rows):
            col = 0
            for char in row:
                if char.isdigit():
                    col += int(char)
                    continue
                if char.lower() not in piece_map:
                    raise ValueError(f"Invalid FEN piece: {char}")
                color = "white" if char.isupper() else "black"
                piece_cls = piece_map[char.lower()]
                if col >= 8:
                    raise ValueError("FEN rank has too many files")
                board.grid[row_idx][col] = piece_cls(color)
                col += 1
            if col != 8:
                raise ValueError("FEN rank does not have 8 files")

        if en_passant_part != "-":
            board.en_passant_target = cls.square_to_pos(en_passant_part)

        board._apply_castling_rights(castling_part)
        return board

    def _apply_castling_rights(self, castling_part: str) -> None:
        for row in self.grid:
            for piece in row:
                if isinstance(piece, (King, Rook)):
                    piece.has_moved = True

        if castling_part == "-":
            return

        if "K" in castling_part or "Q" in castling_part:
            king = self.get_piece((7, 4))
            if isinstance(king, King) and king.color == "white":
                king.has_moved = False
        if "k" in castling_part or "q" in castling_part:
            king = self.get_piece((0, 4))
            if isinstance(king, King) and king.color == "black":
                king.has_moved = False
        if "K" in castling_part:
            rook = self.get_piece((7, 7))
            if isinstance(rook, Rook) and rook.color == "white":
                rook.has_moved = False
        if "Q" in castling_part:
            rook = self.get_piece((7, 0))
            if isinstance(rook, Rook) and rook.color == "white":
                rook.has_moved = False
        if "k" in castling_part:
            rook = self.get_piece((0, 7))
            if isinstance(rook, Rook) and rook.color == "black":
                rook.has_moved = False
        if "q" in castling_part:
            rook = self.get_piece((0, 0))
            if isinstance(rook, Rook) and rook.color == "black":
                rook.has_moved = False
    @staticmethod
    def square_to_pos(square: str) -> Position:
        col = ord(square[0].lower()) - ord("a")
        row = 8 - int(square[1])
        return (row, col)

    @staticmethod
    def pos_to_square(pos: Position) -> str:
        row, col = pos
        return f"{chr(col + ord('a'))}{8 - row}"

    def _setup_starting_position(self) -> None:
        """Place pieces in the standard chess starting layout."""
        for col in range(8):
            self.grid[6][col] = Pawn("white")
            self.grid[1][col] = Pawn("black")

        back_rank = [Rook, Knight, Bishop, Queen, King, Bishop, Knight, Rook]
        for col, piece_cls in enumerate(back_rank):
            self.grid[7][col] = piece_cls("white")
            self.grid[0][col] = piece_cls("black")

    def get_piece(self, pos: Position) -> Optional[Piece]:
        row, col = pos
        if 0 <= row < 8 and 0 <= col < 8:
            return self.grid[row][col]
        return None

    def set_piece(self, pos: Position, piece: Optional[Piece]) -> None:
        row, col = pos
        self.grid[row][col] = piece

    def apply_move(self, move: Move) -> None:
        """Apply a move to the board and update state."""
        move.prev_en_passant = self.en_passant_target
        move.prev_piece_has_moved = move.piece.has_moved
        move.captured = self.get_piece(move.end)
        # En passant capture
        if isinstance(move.piece, Pawn) and move.end == self.en_passant_target and move.captured is None:
            capture_row = move.start[0]
            move.captured = self.get_piece((capture_row, move.end[1]))
            self.set_piece((capture_row, move.end[1]), None)
        self.set_piece(move.end, move.piece)
        self.set_piece(move.start, None)
        move.piece.has_moved = True
        # Handle castling rook movement
        if isinstance(move.piece, King) and abs(move.start[1] - move.end[1]) == 2:
            rook_start_col = 7 if move.end[1] == 6 else 0
            rook_end_col = 5 if move.end[1] == 6 else 3
            rook = self.get_piece((move.start[0], rook_start_col))
            if rook:
                move.prev_rook_has_moved = rook.has_moved
                self.set_piece((move.start[0], rook_end_col), rook)
                self.set_piece((move.start[0], rook_start_col), None)
                rook.has_moved = True
        # Handle promotion
        if move.promotion:
            self.set_piece(move.end, move.piece.promote(move.promotion))
        elif isinstance(move.piece, Pawn) and move.end[0] in (0, 7):
            self.set_piece(move.end, move.piece.promote("q"))
            move.promotion = "q"
        # Update en passant target
        self.en_passant_target = None
        if isinstance(move.piece, Pawn) and abs(move.start[0] - move.end[0]) == 2:
            middle_row = (move.start[0] + move.end[0]) // 2
            self.en_passant_target = (middle_row, move.start[1])
        self.move_history.append(move)
        self.turn = "black" if self.turn == "white" else "white"

    def undo_move(self) -> None:
        """Undo the last move."""
        if not self.move_history:
            return
        move = self.move_history.pop()
        self.set_piece(move.start, move.piece)
        self.set_piece(move.end, move.captured)
        if move.prev_piece_has_moved is not None:
            move.piece.has_moved = move.prev_piece_has_moved
        # Undo en passant capture
        if isinstance(move.piece, Pawn) and move.captured and move.prev_en_passant == move.end:
            capture_row = move.start[0]
            self.set_piece((capture_row, move.end[1]), move.captured)
            self.set_piece(move.end, None)
        # Undo castling rook move
        if isinstance(move.piece, King) and abs(move.start[1] - move.end[1]) == 2:
            rook_end_col = 5 if move.end[1] == 6 else 3
            rook_start_col = 7 if move.end[1] == 6 else 0
            rook = self.get_piece((move.start[0], rook_end_col))
            if rook:
                self.set_piece((move.start[0], rook_start_col), rook)
                self.set_piece((move.start[0], rook_end_col), None)
                if move.prev_rook_has_moved is not None:
                    rook.has_moved = move.prev_rook_has_moved
        self.en_passant_target = move.prev_en_passant
        self.turn = "black" if self.turn == "white" else "white"

    def find_king(self, color: str) -> Optional[Position]:
        for row in range(8):
            for col in range(8):
                piece = self.grid[row][col]
                if piece and piece.color == color and isinstance(piece, King):
                    return (row, col)
        return None

    def is_in_check(self, color: str) -> bool:
        king_pos = self.find_king(color)
        if king_pos is None:
            return False
        enemy_color = "black" if color == "white" else "white"
        return self.is_square_attacked(king_pos, enemy_color)

    def is_checkmate(self, color: str) -> bool:
        if not self.is_in_check(color):
            return False
        from engine.move_generator import MoveGenerator

        generator = MoveGenerator(self)
        legal_moves = generator.generate_legal_moves(color)
        return len(legal_moves) == 0

    def clone(self) -> "Board":
        """Create a shallow clone for evaluation purposes."""
        new_board = Board.__new__(Board)
        new_board.grid = [[piece.copy() if piece else None for piece in row] for row in self.grid]
        new_board.turn = self.turn
        new_board.move_history = list(self.move_history)
        new_board.en_passant_target = self.en_passant_target
        return new_board

    def is_square_attacked(self, square: Position, attacker_color: str) -> bool:
        for row in range(8):
            for col in range(8):
                piece = self.grid[row][col]
                if piece and piece.color == attacker_color:
                    if isinstance(piece, Pawn):
                        direction = -1 if piece.color == "white" else 1
                        if square in [(row + direction, col - 1), (row + direction, col + 1)]:
                            return True
                    elif isinstance(piece, King):
                        if max(abs(square[0] - row), abs(square[1] - col)) == 1:
                            return True
                    else:
                        if square in piece.get_possible_moves(self, (row, col)):
                            return True
        return False

    def can_castle(self, color: str, side: str) -> bool:
        king_pos = self.find_king(color)
        if king_pos is None:
            return False
        row, col = king_pos
        if col != 4:
            return False
        king = self.get_piece(king_pos)
        if king is None or king.has_moved:
            return False
        rook_col = 7 if side == "king" else 0
        rook = self.get_piece((row, rook_col))
        if rook is None or rook.has_moved:
            return False
        step = 1 if side == "king" else -1
        path_cols = [col + step, col + 2 * step]
        if side == "queen":
            path_cols.append(col + 3 * step)
        for path_col in path_cols:
            if self.get_piece((row, path_col)) is not None:
                return False
        enemy = "black" if color == "white" else "white"
        # King may not pass through check
        squares_to_check = [(row, col), (row, col + step), (row, col + 2 * step)]
        for square in squares_to_check:
            if self.is_square_attacked(square, enemy):
                return False
        return True

    def __str__(self) -> str:
        rows = []
        for row in range(8):
            row_str = []
            for col in range(8):
                piece = self.grid[row][col]
                row_str.append(piece.symbol() if piece else ".")
            rows.append(" ".join(row_str))
        return "\n".join(rows)
