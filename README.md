# Generative‑AI Document Q&A Web Application

A full‑stack RAG (retrieval‑augmented generation) web app: users upload documents (PDF/text/transcripts) and ask natural‑language questions. The system extracts text, chunks it, embeds it, searches a vector store, and generates answers with citations via a chat UI. This repo includes a FastAPI backend, a React frontend, Docker Compose for local dev, and a CI skeleton.

## Tech Stack
- Backend: FastAPI, Pydantic, SQLAlchemy, JWT auth (PyJWT), **pgvector** for vector search
- Frontend: React + Vite + TypeScript, **Tailwind v4**, react-markdown
- DB: PostgreSQL (metadata, users, chunks with **embedding_vector** for similarity search)
- Vector store: **pgvector** (persistent, scales to 100k+ pages); in-memory still used for legacy `/qa/ask` with multiple docs
- LLM/Embeddings: Gemini (or stub); **batch embeddings** and **background indexing** for large docs
- DevOps: Docker, docker-compose, GitHub Actions

## Quick Start (local dev)
1. Copy envs and tweak values
   - `cp .env.example .env`
2. **PostgreSQL with pgvector**: ensure your Postgres has the [pgvector](https://github.com/pgvector/pgvector) extension (e.g. `CREATE EXTENSION vector;`). Docker image `pgvector/pgvector` works.
3. Install backend deps (includes pgvector): `cd backend && pip install -r requirements.txt`
4. **Existing DB?** Run the one-time migration to add vector columns and index status:
   - `cd backend && python -m scripts.migrate_pgvector`
5. Start services with Docker Compose (recommended)
   - See **Docker Commands** below.
6. Open apps
   - Backend FastAPI docs: http://localhost:8000/docs
   - Frontend: http://localhost:5173

### Docker Commands

From the **project root** (where `docker-compose.yml` lives):

```bash
# 1. Create .env (if you haven’t)
cp .env.example .env
# Edit .env and set GOOGLE_API_KEY (and optionally LLM_PROVIDER=gemini, EMBEDDINGS_PROVIDER=gemini) for real embeddings/LLM.

# 2. Build and start all services (DB uses pgvector image)
docker compose up --build -d

# If the db container exits immediately: you may have an old Postgres 15 volume. Remove it and start again:
#   docker compose down -v
#   docker compose up -d --build

# 3. (Optional) If you had an existing DB and need new columns, run migration once:
docker compose --profile tools run --rm migrate

# 4. View logs (optional)
docker compose logs -f backend
docker compose logs -f frontend
```

**Useful commands:**

| What you want | Command |
|---------------|--------|
| Start everything | `docker compose up -d` |
| Rebuild after code changes | `docker compose up --build -d` |
| Stop everything | `docker compose down` |
| Stop and remove DB data | `docker compose down -v` |
| Run migration (new columns) | `docker compose --profile tools run --rm migrate` |
| Backend shell | `docker compose exec backend bash` |
| DB shell | `docker compose exec db psql -U rag_user -d rag_db` |

## Structure
- `backend/` FastAPI app and services
- `frontend/` React app with chat, upload, auth pages
- `docker-compose.yml` Local orchestration
- `.github/workflows/ci.yml` CI skeleton (lint/build/tests)

## Backend Overview
- `app/main.py` FastAPI app/routers
- `app/api/v1/` Endpoints: auth, documents, qa
- `app/core/config.py` Settings via env vars
- `app/db/session.py` SQLAlchemy engine/session
- `app/models.py` ORM models (User, Document, Chunk, ChatMessage)
- `app/schemas/` Pydantic request/response models
- `app/services/` Text extraction, chunking, embeddings, vector store (in-memory + **vectorstore_pg**), LLM, **indexing** (background)
- **Scalable RAG**: Upload triggers **background indexing** (extract → page-aware chunking → batch embed → pgvector). Documents get `index_status` (pending → indexing → done/failed) and optional `page_count`. Once indexed, **ask** uses vector similarity over the DB (no full-doc send to the LLM), so it scales to 100k+ pages.
- **Ask flow**: `POST /api/v1/qa/ask_direct/{document_id}` uses RAG when the document is indexed; otherwise falls back to direct Gemini/file for small or not-yet-indexed docs. Citations include `page_range` when available.
- Optional: `POST /api/v1/qa/index/{document_id}` to re-trigger indexing in the background.

## Frontend Overview
- **Layout**: Sidebar (document list with index status + page count) + main chat area.
- **Upload**: Drag-and-drop zone; upload runs background indexing; list auto-refreshes and polls while indexing.
- **Chat**: Message bubbles, **Markdown**-rendered answers, **citations** with page numbers and relevance; single document selected at a time.
- Styling: Tailwind v4, dark theme (CSS variables), DM Sans font.

## Roadmap
- Optional agent layer (multi-step retrieve + plan) for complex queries
- Add Celery/Redis for very large indexing jobs if needed
- Harden auth (password hashing, refresh tokens, RBAC)
- Add admin/metrics and monitoring

## Security Notes
- Keep secrets in env vars or secret manager
- Enforce HTTPS in production; secure cookies
- Validate/uploads: antivirus, file type checks, size limits

## License
This project is provided as a learning scaffold. You may adapt it for your own portfolio and deployments.
