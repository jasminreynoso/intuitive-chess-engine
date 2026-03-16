import type { CandidateMove } from "../services/api";

type EngineAnalysisProps = {
  loading: boolean;
  summary: string;
  candidates: CandidateMove[];
  fallback: boolean;
};

export default function EngineAnalysis({ loading, summary, candidates, fallback }: EngineAnalysisProps) {
  return (
    <div className="glass-card rounded-2xl p-5">
      <div className="flex items-center justify-between">
        <div>
          <div className="text-[11px] uppercase tracking-[0.2em] text-slate-400">Engine reasoning</div>
          <h2 className="mt-2 text-lg font-display tracking-tight text-white">Decision breakdown</h2>
        </div>
        {loading && <div className="h-5 w-5 animate-spin rounded-full border-2 border-white/30 border-t-white"></div>}
      </div>

      {fallback && (
        <div className="mt-4 rounded-xl border border-cyan-500/30 bg-cyan-500/10 px-3 py-2 text-xs text-cyan-100">
          Showing demo analysis while the engine is offline.
        </div>
      )}

      {loading ? (
        <div className="mt-5 space-y-3 animate-pulse">
          <div className="h-4 w-32 rounded bg-white/10"></div>
          <div className="h-10 rounded bg-white/5"></div>
          <div className="h-10 rounded bg-white/5"></div>
          <div className="h-10 rounded bg-white/5"></div>
        </div>
      ) : (
        <>
          <p className="mt-4 text-sm text-slate-300 text-balance">{summary}</p>
          <div className="mt-4 space-y-3">
            {candidates.length === 0 ? (
              <div className="text-sm text-slate-400">No candidate moves yet.</div>
            ) : (
              candidates.map((candidate) => (
                <div
                  key={candidate.move}
                  className="rounded-xl border border-white/10 bg-white/5 p-3 text-sm"
                >
                  <div className="flex items-center justify-between">
                    <div className="font-semibold text-white">{candidate.move}</div>
                    <div className="text-xs text-slate-400">Score {candidate.score.toFixed(2)}</div>
                  </div>
                  <div className="mt-2 flex flex-wrap gap-2 text-xs text-slate-400">
                    <span className="rounded-full border border-emerald-500/30 bg-emerald-500/10 px-2 py-1 text-emerald-100">
                      Gain {candidate.gain.toFixed(1)}
                    </span>
                    <span className="rounded-full border border-amber-500/30 bg-amber-500/10 px-2 py-1 text-amber-100">
                      Risk {candidate.risk.toFixed(1)}
                    </span>
                    <span className="rounded-full border border-white/10 px-2 py-1 text-slate-300">
                      {candidate.notes}
                    </span>
                  </div>
                </div>
              ))
            )}
          </div>
        </>
      )}
    </div>
  );
}
