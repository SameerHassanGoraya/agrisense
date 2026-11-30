# AgriSense Sprint 1 Implementation Plan

## Goal
Build the project foundation and complete Sameer's assigned backend work: repository/CI, Docker/FastAPI/PostgreSQL setup, secure login, server-side RBAC, and tenant-aware farm data isolation.

## Sameer's tasks
- S1-1: GitHub/repository, branching, CI pipeline.
- S1-2: Docker, FastAPI skeleton, PostgreSQL development environment.
- S1-6: Password hashing and login API with token sessions.
- S1-10: Server-side role-based access checks.
- S1-13: Farm/tenant data separation in the data layer.

## Shared contract with teammates
- Hassan reviews the user/farm/membership schema and uses the user-management API contract.
- Ali uses the login response, token storage rules, role names, and `/auth/me` contract in the mobile app.
- Backend role names are `admin`, `owner`, `supervisor`, `worker`, and `expert`.
- Every tenant-owned query is scoped through the authenticated user's farm membership.

## Architecture
FastAPI + SQLAlchemy 2 + PostgreSQL in Docker. SQLite is used only by automated tests. JWT access tokens contain user, session, and farm context; the server validates the session and membership on every protected request. Passwords are hashed with bcrypt. Logout revokes the session record.

## Project structure
- `backend/app/core`: settings, security, dependency guards.
- `backend/app/db`: engine and session factory.
- `backend/app/models`: User, Farm, Membership, Session, and sample tenant record.
- `backend/app/schemas`: API request/response models.
- `backend/app/api`: authentication and farm routes.
- `backend/tests`: API, role, session, and cross-tenant isolation tests.
- `infra`: Docker Compose and backend Dockerfile.
- `.github/workflows`: CI checks.
