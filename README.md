# Kuber – Round 2 Starter

A Docker-first starter for Kuber, a voice-first stock and customer-demand assistant for kirana shops.

## Requirements
- Docker Desktop (or Docker Engine + Docker Compose)
- Git

## Run locally

```bash
cp .env.example .env
docker compose up --build
```

Open:
- App: http://localhost:8080
- API docs: http://localhost:8000/docs
- API health: http://localhost:8000/api/v1/health

The frontend and backend start without any external AI API key. The current starter includes:
- React + TypeScript + Vite frontend
- FastAPI backend
- PostgreSQL database
- Automatic demo product seeding
- Health and product APIs

## Stop

```bash
docker compose down
```

To also delete the local database volume:

```bash
docker compose down -v
```

## Current implementation status

This is the foundation, not the complete Kuber prototype yet. Next modules to implement:
1. Hindi/Hinglish quantity parser
2. Product catalogue matching and intent classification
3. Transaction preview and confirmation
4. Stock movement ledger and undo
5. Unmet customer demand
6. Scratchpad and offline sync
7. Restocking recommendations and reports

Never commit `.env` or real shop/customer data to GitHub.
