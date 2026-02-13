# AI Trading Agent

Trading agent that uses OpenRouter AI and the Lighter exchange (crypto). Supports both **TypeScript/Bun** and **Python** backends.

## Python backend (recommended)

See **[README_PYTHON.md](README_PYTHON.md)** for setup and run instructions. The Python stack includes:

- FastAPI server (same `/performance` and `/invocations` API)
- SQLAlchemy + same DB schema as Prisma
- OpenRouter AI agent with create/close position tools
- Price tracker and agent loop

Order signing still uses the Bun **signer bridge** (`lighter_signer_bridge.ts`) because it depends on the Lighter native library.

## TypeScript/Bun backend (original)

To install dependencies:

```bash
bun install
```

To run:

```bash
bun run index.ts
```

This project was created using `bun init` in bun v1.2.22. [Bun](https://bun.com) is a fast all-in-one JavaScript runtime.
# AI-TRADING-AGENT-
