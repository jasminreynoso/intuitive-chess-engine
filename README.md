# Intuitive Chess Engine

An experimental chess engine that prioritizes human-like decision-making over brute-force search. It scores candidate moves using heuristics like material balance, king safety, center control, and risk vs reward.

## Philosophy

Instead of deep minimax search, the engine:

1. Generates legal moves
2. Scores each move using positional heuristics
3. Evaluates risk vs gain
4. Chooses the best weighted move

A shallow search can be added later, but the primary focus is intuitive evaluation.

## Evaluation Factors

- **Material**: piece values and balance
- **Piece activity**: mobility and active squares
- **King safety**: nearby defenders and check status
- **Center control**: occupancy of key center squares
- **Coordination**: pieces supporting each other
- **Pawn structure**: penalties for doubled pawns

## CLI Usage

Run a game against the engine:

```bash
python -m cli.play_game
```

Moves are entered in UCI-style: `e2e4`.

## Tests

```bash
pytest
```

## Frontend UI

The React frontend lets you play against the engine and view move reasoning.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn backend.app:app --reload
```

Then run the frontend:

```bash
cd frontend
npm install
npm run dev
```

Configure the backend base URL in `frontend/.env`:

```bash
VITE_API_BASE_URL=http://localhost:8000
```

The frontend expects a `POST /best_move` endpoint that accepts `{ "fen": "..." }` and returns:

```json
{
  "best_move": "g8f6",
  "reasoning": {
    "candidate_moves": [
      { "move": "g8f6", "score": 1.2, "gain": 0.6, "risk": 0.4, "notes": "Develops toward center" }
    ],
    "summary": "Engine favors rapid development with low king exposure."
  }
}
```

## Example Output

```
Engine analysis:
Move: g8f6
Material impact: +0.0
Center control bonus: +0.3
Risk exposure: -0.9
Final score: +0.10
Chosen move: g8f6
```

## Project Structure

```
chess-engine/
  engine/
    board.py
    pieces.py
    move_generator.py
    evaluator.py
    risk_analysis.py
    engine.py
  cli/
    play_game.py
  tests/
```
