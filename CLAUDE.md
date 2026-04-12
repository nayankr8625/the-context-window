# The Context Window — AI Newsletter Platform

## Project Overview

Automated, multi-modal AI media platform that runs weekly to produce:
1. **HTML Newsletter** (email via Resend) — 8 sections: Big Story, Quick Updates, Top Papers, GitHub Repos, Learning Corner, Top Products, Community Pulse, Closing Notes
2. **Comic/Infographic PDF** — AI-generated images + styled layout via WeasyPrint
3. **Audio Podcast** (MP3, 10-15 min) — two-speaker conversational format via Azure Neural TTS

Zero manual intervention after trigger.

---

## Tech Stack

| Layer | Tech |
|---|---|
| LLM | Claude 4.6 (`claude-sonnet-4-6`) |
| Orchestration | LangGraph (Python) |
| Backend API | FastAPI |
| Audio | Azure Neural TTS (`en-US-JennyNeural`, `en-US-GuyNeural`) |
| PDF | WeasyPrint (HTML/CSS → PDF) |
| Images | DALL-E 3 API |
| External Data | MCP (Arxiv, GitHub, Twitter/X, Web Search) |
| Database | Supabase (PostgreSQL) |
| Frontend | Next.js 14 + Tailwind CSS |
| Email | Resend |

---

## Repository Layout

```
the-context-window/
├── CLAUDE.md                   ← you are here
├── Newsletter.md               ← product blueprint
├── .claude/
│   ├── agents/                 ← subagent definitions (researcher, editor, etc.)
│   └── commands/               ← custom slash commands
├── backend/
│   ├── app/
│   │   ├── main.py             ← FastAPI entry point
│   │   ├── config.py           ← env/settings (pydantic-settings)
│   │   ├── agents/
│   │   │   ├── graph.py        ← LangGraph state machine (the full pipeline)
│   │   │   ├── state.py        ← GraphState TypedDict
│   │   │   ├── researcher.py   ← Node 1: MCP tool caller
│   │   │   ├── editor.py       ← Node 2: synthesizer → master_markdown
│   │   │   ├── showrunner.py   ← Node 3A: podcast script + Azure TTS
│   │   │   ├── art_director.py ← Node 3B: image gen + WeasyPrint PDF
│   │   │   ├── publisher.py    ← Node 4: DB write + HTML email assembly
│   │   │   └── distributor.py  ← Node 5: Resend dispatch
│   │   ├── integrations/       ← thin clients for each external service
│   │   ├── media/              ← PDF, audio, image generation helpers
│   │   ├── api/                ← FastAPI routers + Pydantic schemas
│   │   ├── utils/              ← prompts, storage, shared helpers
│   │   └── templates/          ← Jinja2 HTML templates (email + PDF)
│   ├── migrations/             ← SQL migration files
│   ├── tests/
│   ├── pyproject.toml
│   └── .env.example
└── frontend/
    ├── app/
    │   ├── (admin)/            ← dashboard, manual run trigger
    │   └── (public)/           ← archive, audio player, PDF downloads
    ├── components/
    ├── lib/
    └── .env.example
```

---

## LangGraph Pipeline (GraphState flow)

```
Researcher → Editor → [Showrunner ‖ Art Director] → Publisher → Distributor
```

`GraphState` fields:
- `week_focus` → `raw_research` → `master_markdown` → (`podcast_script`, `audio_file_url`, `pdf_file_url`) → `html_email_content` → `distribution_status`

Nodes 3A and 3B run in **parallel** (LangGraph fan-out).

---

## Database Tables (Supabase)

- `subscribers` — id, email, status, joined_at
- `media_archives` — id, edition_number, publish_date, title, content_markdown, pdf_url, podcast_url
- `campaign_metrics` — edition_id (FK), emails_sent, open_rate, click_rate

---

## Development Conventions

- Python 3.12+, use `uv` for package management
- All agent prompts live in `backend/app/utils/prompts.py` — never inline
- Environment variables loaded via `backend/app/config.py` (pydantic-settings), never `os.environ` directly
- Integration clients are singletons initialized in `config.py`, injected via FastAPI dependency
- Tests use `pytest` + `pytest-asyncio`; integration tests hit real Supabase test schema, no mocks for DB
- Frontend: Next.js 14 App Router, server components by default, `use client` only when needed

---

## Environment Variables (see .env.example files)

Backend needs:
- `ANTHROPIC_API_KEY` — Claude 4.6
- `AZURE_TTS_KEY` + `AZURE_TTS_REGION`
- `OPENAI_API_KEY` — DALL-E 3
- `SUPABASE_URL` + `SUPABASE_SERVICE_KEY`
- `RESEND_API_KEY`
- `GITHUB_TOKEN` — for GitHub trending scraper

Frontend needs:
- `NEXT_PUBLIC_API_URL` — backend FastAPI URL
- `NEXT_PUBLIC_SUPABASE_URL` + `NEXT_PUBLIC_SUPABASE_ANON_KEY`

---

## Weekly Run Trigger

- Cron: every Sunday 06:00 UTC → `POST /api/v1/pipeline/run`
- Manual: admin dashboard "Run Now" button
- Pipeline run time target: < 20 minutes end-to-end
