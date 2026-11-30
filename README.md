# AgriSense

Offline-first, bilingual farm management system for crop and dairy operations in Pakistan.

## Sprint 1 workspace

This branch contains the initial repository, backend environment, authentication, role-based access control, and tenant-isolation foundation.

## Run locally

```bash
cp .env.example .env
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

For PostgreSQL and the API together:

```bash
docker compose -f infra/docker-compose.yml up --build
```

API docs are available at `http://localhost:8000/docs` and health is available at `http://localhost:8000/health`.

## Team contracts

- Roles: `admin`, `owner`, `supervisor`, `worker`, `expert`.
- Login: `POST /api/v1/auth/login`.
- Current session: `GET /api/v1/auth/me`.
- Logout: `POST /api/v1/auth/logout`.
- Farm context is derived from the authenticated session and membership, not trusted from arbitrary client input.
