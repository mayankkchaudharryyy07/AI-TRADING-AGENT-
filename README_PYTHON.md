# AI Trading Agent — Python

This project has been converted to **Python** while keeping the same behavior as the original TypeScript/Bun backend.

## Structure

| Original (TS/Bun)     | Python equivalent                    |
|----------------------|-------------------------------------|
| `index.ts`           | `app/agent.py` + `run.py` (agent loop) |
| `backend.ts`         | `app/main.py` + `app/routers/api.py` |
| `priceTracker.ts`    | `app/price_tracker.py`               |
| Prisma               | SQLAlchemy + `app/models.py`         |
| `createPosition.ts` / `cancelOrder.ts` | `app/services/signer_bridge.py` + **Bun bridge** `lighter_signer_bridge.ts` |

The **Lighter** exchange uses a native signer (`.dylib`/`.so`). That part stays in TypeScript/Bun. The Python backend calls a small **signer bridge** (`lighter_signer_bridge.ts`) via subprocess for creating and closing orders.

## Requirements

- **Python 3.11+**
- **PostgreSQL** (same `DATABASE_URL` as before)
- **Bun** (for the signer bridge; only needed for live trading)
- **OpenRouter API key** (`OPENROUTER_API_KEY`)

## Setup

1. **Create virtualenv and install dependencies**

   ```bash
   python -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Environment**

   Copy `.env.example` to `.env` and set:

   - `DATABASE_URL` — PostgreSQL connection string (same as Prisma)
   - `OPENROUTER_API_KEY` — OpenRouter API key

   If you already ran the app with Prisma, the same DB and tables can be used (table names: `Models`, `Invocations`, `ToolCalls`, `PortfolioSize`). Otherwise create tables (see below).

3. **Create tables (if starting fresh)**

   Either use Alembic migrations or create tables once:

   ```python
   from app.db import Base, engine
   Base.metadata.create_all(engine)
   ```

4. **Signer bridge (for create/close orders)**

   - Install **Bun** and install deps for the existing TS project:  
     `bun install` (at project root).
   - The bridge script is `lighter_signer_bridge.ts`; Python runs it with `bun run lighter_signer_bridge.ts`. Keep `createPosition.ts`, `cancelOrder.ts`, and the `lighter-sdk-ts` folder as-is.

## Run

Start the API, agent loop (every 5 min), and price tracker (every 2 min):

```bash
python run.py
```

- API: **http://localhost:3000** (same port as the original backend)
- Endpoints: `GET /performance`, `GET /invocations?limit=30`

Run only the API (no agent, no price tracker):

```bash
uvicorn app.main:app --host 0.0.0.0 --port 3000
```

## Frontend

The existing React frontend in `frontend/` works with this backend. Point it to the Python server, e.g.:

- Local: `BACKEND_URL=http://localhost:3000` (or set in `frontend/src/App.tsx` / env).

## Config

- `app/config.py`: `database_url`, `openrouter_api_key`, `base_url`, `api_key_index`, `signer_bridge_path`, `bun_path` (from env or `.env`).

## Summary

- **Backend** (FastAPI), **DB** (SQLAlchemy), **agent** (OpenRouter + tools), **indicators**, **markets**, **portfolio**, **positions**, and **price tracker** are all in Python.
- **Order signing** still goes through the Bun/TS signer bridge because it relies on the Lighter native library; the rest of the flow is in Python.
