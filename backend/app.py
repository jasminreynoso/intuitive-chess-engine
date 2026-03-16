"""FastAPI backend for the chess engine."""
from __future__ import annotations

from typing import List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from engine.board import Board
from engine.engine import IntuitiveEngine


class BestMoveRequest(BaseModel):
    fen: str = Field(..., description="FEN string for the current position.")
    top_k: int = Field(5, ge=1, le=20, description="Number of candidate moves to return.")


class CandidateMove(BaseModel):
    move: str
    score: float
    gain: float
    risk: float
    notes: str


class Reasoning(BaseModel):
    candidate_moves: List[CandidateMove]
    summary: str


class BestMoveResponse(BaseModel):
    best_move: str
    reasoning: Reasoning


app = FastAPI(title="Intuitive Chess Engine API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_ENGINE = IntuitiveEngine()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/best_move", response_model=BestMoveResponse)
def best_move(payload: BestMoveRequest) -> BestMoveResponse:
    try:
        board = Board.from_fen(payload.fen)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    move, breakdown = _ENGINE.choose_move(board, board.turn)
    if move is None:
        raise HTTPException(status_code=400, detail="No legal moves for the given position")

    analyses = _ENGINE.analyze_moves(board, board.turn)
    sorted_moves = sorted(analyses, key=lambda item: item[1]["final_score"], reverse=True)
    candidates: List[CandidateMove] = []
    for candidate, data in sorted_moves[: payload.top_k]:
        candidates.append(
            CandidateMove(
                move=candidate.uci(),
                score=round(data["final_score"], 3),
                gain=round(data.get("gain", 0.0), 3),
                risk=round(data.get("risk", 0.0), 3),
                notes=f"{data.get('category', 'positional').title()} emphasis",
            )
        )

    summary = (
        f"Engine favors {breakdown.get('category', 'positional')} play with "
        f"score {breakdown.get('final_score', 0.0):.2f}."
    )

    return BestMoveResponse(
        best_move=move.uci(),
        reasoning=Reasoning(candidate_moves=candidates, summary=summary),
    )
