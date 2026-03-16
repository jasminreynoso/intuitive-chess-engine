import { useEffect, useMemo, useState } from "react";
import { Chess } from "chess.js";
import ChessBoard from "../components/ChessBoard";
import EngineAnalysis from "../components/EngineAnalysis";
import MoveHistory from "../components/MoveHistory";
import { requestBestMove } from "../services/api";
import type { CandidateMove } from "../services/api";

const initialChess = new Chess();

export default function Game() {
  const [game, setGame] = useState(initialChess);
  const [fen, setFen] = useState(initialChess.fen());
  const [selectedSquare, setSelectedSquare] = useState<string | null>(null);
  const [legalMoves, setLegalMoves] = useState<string[]>([]);
  const [analysisLoading, setAnalysisLoading] = useState(false);
  const [analysisFallback, setAnalysisFallback] = useState(false);
  const [analysisSummary, setAnalysisSummary] = useState("Awaiting the engine's evaluation.");
  const [candidateMoves, setCandidateMoves] = useState<CandidateMove[]>([]);

  useEffect(() => {
    setFen(game.fen());
  }, [game]);

  const history = useMemo(() => game.history(), [game]);

  const resetGame = () => {
    const fresh = new Chess();
    setGame(fresh);
    setSelectedSquare(null);
    setLegalMoves([]);
    setAnalysisSummary("Awaiting the engine's evaluation.");
    setCandidateMoves([]);
    setAnalysisFallback(false);
  };

  const handleSquareSelect = (square: string | null) => {
    if (!square) {
      setSelectedSquare(null);
      setLegalMoves([]);
      return;
    }
    if (game.turn() !== "w") {
      setSelectedSquare(null);
      setLegalMoves([]);
      return;
    }
    const moves = game.moves({ square, verbose: true });
    setSelectedSquare(square);
    setLegalMoves(moves.map((move) => move.to));
  };

  const handleMove = (from: string, to: string) => {
    if (game.turn() !== "w") {
      return false;
    }
    const next = new Chess(game.fen());
    const move = next.move({ from, to, promotion: "q" });
    if (!move) {
      return false;
    }
    setGame(next);
    setSelectedSquare(null);
    setLegalMoves([]);
    void requestEngineMove(next.fen());
    return true;
  };

  const requestEngineMove = async (position: string) => {
    setAnalysisLoading(true);
    const result = await requestBestMove(position);
    setAnalysisLoading(false);
    setAnalysisFallback(Boolean(result.fallback));
    setAnalysisSummary(result.data.reasoning.summary);
    setCandidateMoves(result.data.reasoning.candidate_moves);

    const engineMove = result.data.best_move;
    const updated = new Chess(position);
    updated.move({
      from: engineMove.slice(0, 2),
      to: engineMove.slice(2, 4),
      promotion: engineMove.length === 5 ? engineMove[4] : "q"
    });
    setGame(updated);
  };

  return (
    <div className="app-shell min-h-screen">
      <div className="mx-auto flex w-full max-w-6xl flex-col gap-6 px-6 py-8 lg:flex-row">
        <div className="flex-1">
          <div className="mb-4 flex items-center justify-between">
            <div>
              <div className="text-[11px] uppercase tracking-[0.2em] text-slate-400">Live match</div>
              <h1 className="mt-2 text-2xl font-display tracking-tight text-white">Intuitive Chess Engine</h1>
              <p className="mt-1 text-sm text-slate-400 text-balance">
                Play as White. The engine responds with a human-like evaluation and risk perspective.
              </p>
            </div>
            <button
              type="button"
              onClick={resetGame}
              className="rounded-full border border-white/10 px-4 py-2 text-xs uppercase tracking-wide text-slate-200 hover:bg-white/5"
            >
              Reset
            </button>
          </div>
          <ChessBoard
            position={fen}
            onMove={handleMove}
            legalMoves={legalMoves}
            selectedSquare={selectedSquare}
            onSelectSquare={handleSquareSelect}
          />
        </div>
        <div className="flex w-full flex-col gap-4 lg:w-[360px]">
          <EngineAnalysis
            loading={analysisLoading}
            summary={analysisSummary}
            candidates={candidateMoves}
            fallback={analysisFallback}
          />
          <MoveHistory moves={history} />
        </div>
      </div>
    </div>
  );
}
