import { useMemo } from "react";

export type MoveHistoryProps = {
  moves: string[];
};

export default function MoveHistory({ moves }: MoveHistoryProps) {
  const rows = useMemo(() => {
    const paired: Array<[string, string | null]> = [];
    for (let i = 0; i < moves.length; i += 2) {
      paired.push([moves[i], moves[i + 1] || null]);
    }
    return paired;
  }, [moves]);

  return (
    <div className="glass-card rounded-2xl p-5">
      <div className="text-[11px] uppercase tracking-[0.2em] text-slate-400">Move history</div>
      <div className="mt-3 space-y-2 text-sm text-slate-200">
        {rows.length === 0 ? (
          <div className="text-sm text-slate-400">No moves yet.</div>
        ) : (
          rows.map((row, index) => (
            <div key={`move-${index}`} className="flex items-center gap-4">
              <div className="w-8 text-xs text-slate-500">{index + 1}.</div>
              <div className="flex-1 text-white">{row[0]}</div>
              <div className="flex-1 text-slate-300">{row[1] || "-"}</div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
