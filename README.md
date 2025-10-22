# Generative‑AI Document Q&A Web Application

A full‑stack RAG (retrieval‑augmented generation) web app: users upload documents (PDF/text/transcripts) and ask natural‑language questions. The system extracts text, chunks it, embeds it, searches a vector store, and generates answers with citations via a chat UI. This repo includes a FastAPI backend, a React frontend, Docker Compose for local dev, and a CI skeleton.

## Tech Stack
- Backend: FastAPI, Pydantic, SQLAlchemy, JWT auth (PyJWT)
- Frontend: React + Vite + TypeScript, Tailwind (optional later)
- DB: PostgreSQL (metadata, users, chats)
- Vector store: In‑memory stub (local dev) → swap with Chroma/pgvector later
- LLM/Embeddings: Provider abstraction; stubbed locally → plug OpenAI/Anthropic later
- DevOps: Docker, docker-compose, GitHub Actions

## Quick Start (local dev)
1. Copy envs and tweak values
   - `cp .env.example .env`
2. Start services
   - `docker compose up --build`
3. Open apps
   - Backend FastAPI docs: http://localhost:8000/docs
   - Frontend: http://localhost:5173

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
- `app/services/` Text extraction, chunking, embeddings, vector store, LLM

Current implementation uses simple, deterministic stub embeddings and an in‑memory vector store to keep the local experience dependency‑light. Swap in Chroma or pgvector for production.

## Frontend Overview
- React + Vite + TS with pages/components for Auth, Upload, Chat
- Streams answers via SSE endpoint (stubbed). Replace with WebSockets if desired.

## Roadmap
- Replace in‑memory vector store with Chroma/pgvector
- Add background workers (Celery/Redis) for heavy processing
- Integrate real embedding/LLM providers (OpenAI/Anthropic/HF)
- Harden auth (password hashing, refresh tokens, RBAC)
- Add admin/metrics and monitoring

## Security Notes
- Keep secrets in env vars or secret manager
- Enforce HTTPS in production; secure cookies
- Validate/uploads: antivirus, file type checks, size limits

## License
This project is provided as a learning scaffold. You may adapt it for your own portfolio and deployments.
