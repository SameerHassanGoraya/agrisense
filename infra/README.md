# Infrastructure

Sprint 1 uses Docker Compose with PostgreSQL 16 and a FastAPI container. The application currently creates tables on startup for the initial foundation. Before production deployment, replace startup table creation with Alembic migrations and use managed secrets/database credentials.
