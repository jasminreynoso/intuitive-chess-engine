import axios from "axios";

const baseURL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export const api = axios.create({
  baseURL,
  timeout: 10000
});

export type CandidateMove = {
  move: string;
  score: number;
  gain: number;
  risk: number;
  notes: string;
};

export type EngineResponse = {
  best_move: string;
  reasoning: {
    candidate_moves: CandidateMove[];
    summary: string;
  };
};

const demoResponse: EngineResponse = {
  best_move: "g8f6",
  reasoning: {
    candidate_moves: [
      { move: "g8f6", score: 1.2, gain: 0.6, risk: 0.4, notes: "Develops toward center" },
      { move: "d7d5", score: 0.8, gain: 0.5, risk: 0.6, notes: "Claims central space" },
      { move: "b8c6", score: 0.7, gain: 0.4, risk: 0.5, notes: "Connects pieces" }
    ],
    summary: "Engine favors rapid development with low king exposure and strong central influence."
  }
};

export async function requestBestMove(fen: string): Promise<{ data: EngineResponse; fallback?: boolean }>
{
  try {
    const { data } = await api.post<EngineResponse>("/best_move", { fen });
    return { data };
  } catch (error) {
    return { data: demoResponse, fallback: true };
  }
}
