import os

os.environ["DATABASE_URL"] = "sqlite+pysqlite:///:memory:"
os.environ["SECRET_KEY"] = "test-secret-key-that-is-long-enough"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.security import hash_password
from app.db.session import Base, get_db
from app.main import app
from app.models import Farm, FarmMembership, FarmRecord, Role, User


@pytest.fixture()
def client():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, expire_on_commit=False)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()

    farm_a = Farm(name="Alpha Farm", location="Gujranwala")
    farm_b = Farm(name="Beta Farm", location="Lahore")
    owner = User(email="owner@example.com", full_name="Farm Owner", password_hash=hash_password("password123"))
    worker = User(email="worker@example.com", full_name="Farm Worker", password_hash=hash_password("password123"))
    db.add_all([farm_a, farm_b, owner, worker])
    db.flush()
    db.add_all([
        FarmMembership(farm_id=farm_a.id, user_id=owner.id, role=Role.OWNER.value),
        FarmMembership(farm_id=farm_a.id, user_id=worker.id, role=Role.WORKER.value),
        FarmMembership(farm_id=farm_b.id, user_id=worker.id, role=Role.OWNER.value),
        FarmRecord(farm_id=farm_a.id, record_type="crop", notes="alpha-only", created_by=owner.id),
        FarmRecord(farm_id=farm_b.id, record_type="dairy", notes="beta-only", created_by=worker.id),
    ])
    db.commit()
    farm_a_id = farm_a.id
    farm_b_id = farm_b.id
    db.close()

    def override_get_db():
        session = TestingSessionLocal()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        test_client.farm_a_id = farm_a_id
        test_client.farm_b_id = farm_b_id
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
