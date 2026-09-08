# The Context Window

Weekly AI intelligence — an eight-section newsletter, a two-host podcast, and a magazine PDF, produced by a LangGraph desk and shipped on Sunday.

Eight sections. One sitting. Three surfaces.

## What it does

```
Researcher → Editor → [Showrunner ‖ Art Director] → Publisher → Distributor
```

1. **Researcher** gathers Arxiv, GitHub, Hacker News / web, Product Hunt, and community pulse.
2. **Editor** writes the letter (Claude 4.6, or a desk fallback when no key is set).
3. **Showrunner** writes Jenny / Guy dialogue and synthesizes audio.
4. **Art Director** lays out the PDF (WeasyPrint; DALL-E panels when configured).
5. **Publisher** files the archive and HTML email.
6. **Distributor** sends via Resend, or writes a local outbox in demo mode.

The app is built to stay useful without every vendor key. Missing Claude, Azure, OpenAI, Supabase, or Resend degrades gracefully: local JSON storage, demo letter, placeholder audio, typographic PDF, outbox mail.

## Repository

| Path | Role |
|---|---|
| `backend/` | FastAPI + LangGraph pipeline |
| `frontend/` | Next.js 14 magazine site + control room |
| `mcp-server/` | MCP tools so other agents can read and run the desk |
| `backend/migrations/` | Supabase SQL |

## Run locally

### Backend

```bash
cd backend
uv venv && source .venv/bin/activate
uv pip install -e ".[dev]"
cp .env.example .env   # keys optional
uvicorn app.main:app --reload --port 8000
```

- API docs: http://localhost:8000/docs
- Health: http://localhost:8000/health
- Pilot edition is seeded on first boot into `backend/data/`

### Frontend

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Open http://localhost:3000

| Route | What you get |
|---|---|
| `/` | Landing, subscribe, latest edition |
| `/archive` | Searchable stacks |
| `/archive/[n]` | Eight-section reader + player |
| `/listen` | Podcast shelf |
| `/about` | The six-node machine |
| `/dashboard` | Run the desk, watch the graph |

### Tests

```bash
cd backend
pytest -q
```

## Newsletter MCP

Other agents can treat this publication as a tool.

```bash
cd mcp-server
uv pip install -e .
export CONTEXT_WINDOW_API_URL=http://localhost:8000
context-window-mcp
```

Cursor / Claude Desktop example:

```json
{
  "mcpServers": {
    "the-context-window": {
      "command": "context-window-mcp",
      "env": {
        "CONTEXT_WINDOW_API_URL": "http://localhost:8000"
      }
    }
  }
}
```

Tools: `list_editions`, `get_latest_edition`, `get_edition`, `search_editions`, `subscribe_reader`, `get_publication_status`, `suggest_week_focus`, `trigger_pipeline`, `get_pipeline_status`.

## Weekly trigger

`POST /api/v1/pipeline/run` with `{ "week_focus": "...", "dry_run": false }`

Cron: Sunday 06:00 UTC. Or hit **Run pipeline** in the control room.
