# AgriSense Sprint 1 ToDo

## S1-1 — Repository, branching, and CI
- [ ] Repository contains `backend`, `mobile`, `web`, `infra`, `docs`, and `.github/workflows`.
- [ ] `main` is the stable branch and `sprint-1-foundation` contains current work.
- [ ] CI installs dependencies, runs formatting/compile checks, and runs backend tests.
- [ ] No secrets are committed.

## S1-2 — Development environment
- [ ] Docker Compose starts PostgreSQL and the FastAPI backend.
- [ ] `/health` returns HTTP 200.
- [ ] Database tables can be created through the application startup/migration path.
- [ ] `.env.example` documents required non-secret configuration.

## S1-6 — Secure login and token sessions
- [ ] Valid credentials return an access token and user/farm context.
- [ ] Invalid credentials return a generic error.
- [ ] Passwords are stored as bcrypt hashes, never plaintext.
- [ ] Token sessions expire and revoked sessions cannot access protected endpoints.

## S1-10 — Server-side RBAC
- [ ] The server checks permissions, not only client navigation.
- [ ] Workers cannot access user-management or finance-protected routes.
- [ ] Unauthorized requests return HTTP 403.
- [ ] Role behavior is covered by automated tests.

## S1-13 — Tenant separation
- [ ] Every farm member has an explicit farm membership.
- [ ] Tenant-owned queries use authenticated farm context.
- [ ] A user cannot read or modify another farm's data.
- [ ] Cross-tenant isolation is covered by automated tests.

## Teammate inputs required
- [ ] Hassan confirms the schema and connects his web user-management work to the API.
- [ ] Ali confirms the mobile token storage and role-navigation assumptions.
- [ ] Team agrees on the shared `.env.example`, API base URL, and seed accounts.
