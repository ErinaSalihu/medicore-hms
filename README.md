# MediCore HMS

Hospital-ish full stack project: FastAPI + React/Vite, Postgres, Redis, Mongo in compose if you want.

Stack is layered (routers call services, services call repos). Don't put SQL in services or business rules in repos — we tried to stick to that.

## Run with Docker

```bash
docker compose up
```

API: http://localhost:8000 — docs at `/docs`. Frontend dev server: http://localhost:5173

Compose injects DB/redis/mongo URLs for the backend container. For local backend without docker, copy `backend/.env.example` to `backend/.env` and fix `SECRET_KEY` (don't ship the default).

## Backend without Docker

Need Postgres running. Then:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate   # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
alembic -c alembic.ini upgrade head
PYTHONPATH=. uvicorn app.main:app --reload
```

If you use SQLite for a quick test, the appointment overlap query in `appointment_repository.py` is written for Postgres intervals — it can blow up on SQLite.

## Frontend

```bash
cd frontend
npm install
npm run dev
```

If `VITE_API_URL` is empty the dev server proxies `/api` to localhost:8000.

## Tests

```bash
cd backend && source .venv/bin/activate && PYTHONPATH=. pytest
```

Uses in-memory SQLite with dependency overrides; not the same as prod.

## Where stuff lives

- `backend/app/main.py` — app + CORS + route mount
- `backend/app/core/security.py` — jwt + bcrypt helpers
- `backend/app/websockets/` — ws manager + `/ws` handler
- `backend/app/integrations/` — redis + mongo clients
- `frontend/src/api/axiosClient.js` — bearer header + refresh on 401

You still need to seed roles (`patient`, `staff`, …) yourself if guards should work out of the box.
