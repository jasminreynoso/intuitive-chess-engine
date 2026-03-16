import { useEffect, useMemo, useState } from "react";
import type { CSSProperties } from "react";
import { Chessboard } from "react-chessboard";

export type ChessBoardProps = {
  position: string;
  onMove: (from: string, to: string) => boolean;
  legalMoves: string[];
  selectedSquare: string | null;
  onSelectSquare: (square: string | null) => void;
};

export default function ChessBoard({
  position,
  onMove,
  legalMoves,
  selectedSquare,
  onSelectSquare
}: ChessBoardProps) {
  const [boardWidth, setBoardWidth] = useState(480);

  useEffect(() => {
    const updateWidth = () => {
      const maxWidth = Math.min(520, window.innerWidth - 32);
      setBoardWidth(Math.max(320, maxWidth));
    };
    updateWidth();
    window.addEventListener("resize", updateWidth);
    return () => window.removeEventListener("resize", updateWidth);
  }, []);

  const customSquareStyles = useMemo(() => {
    const styles: Record<string, CSSProperties> = {};
    legalMoves.forEach((square) => {
      styles[square] = {
        background: "radial-gradient(circle, rgba(59,185,207,0.4) 0%, rgba(59,185,207,0.15) 60%)"
      };
    });
    if (selectedSquare) {
      styles[selectedSquare] = {
        background: "rgba(43, 76, 126, 0.5)"
      };
    }
    return styles;
  }, [legalMoves, selectedSquare]);

  return (
    <div className="glass-card rounded-2xl p-4">
      <Chessboard
        position={position}
        onPieceDrop={onMove}
        onSquareClick={(square) => onSelectSquare(square)}
        customSquareStyles={customSquareStyles}
        boardWidth={boardWidth}
      />
    </div>
  );
}
