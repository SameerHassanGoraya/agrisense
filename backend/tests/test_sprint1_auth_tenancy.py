def login(client, email, password, farm_id=None):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password, "farm_id": farm_id},
    )
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


def test_health_and_valid_login(client):
    assert client.get("/health").json()["status"] == "ok"
    token = login(client, "owner@example.com", "password123")
    response = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["role"] == "owner"
    assert response.json()["farm_id"] == client.farm_a_id


def test_invalid_password_is_rejected(client):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "owner@example.com", "password": "wrongpass"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_invalid_bearer_session_is_rejected(client):
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer invalid.token.value"},
    )
    assert response.status_code == 401


def test_worker_is_denied_server_side_role_protected_route(client):
    token = login(client, "worker@example.com", "password123", client.farm_a_id)
    response = client.get("/api/v1/farms/current/finance", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 403
    assert response.json()["detail"] == "Insufficient permissions"


def test_logout_revokes_session(client):
    token = login(client, "owner@example.com", "password123")
    headers = {"Authorization": f"Bearer {token}"}
    assert client.post("/api/v1/auth/logout", headers=headers).status_code == 204
    assert client.get("/api/v1/auth/me", headers=headers).status_code == 401


def test_tenant_records_are_limited_to_active_farm(client):
    token_a = login(client, "owner@example.com", "password123", client.farm_a_id)
    response_a = client.get(
        "/api/v1/farms/current/records",
        headers={"Authorization": f"Bearer {token_a}"},
    )
    assert response_a.status_code == 200
    assert [record["notes"] for record in response_a.json()] == ["alpha-only"]

    token_b = login(client, "worker@example.com", "password123", client.farm_b_id)
    response_b = client.get(
        "/api/v1/farms/current/records",
        headers={"Authorization": f"Bearer {token_b}"},
    )
    assert response_b.status_code == 200
    assert [record["notes"] for record in response_b.json()] == ["beta-only"]


def test_user_cannot_force_another_farm_through_query(client):
    token = login(client, "owner@example.com", "password123", client.farm_a_id)
    response = client.get(
        f"/api/v1/farms/current/records?farm_id={client.farm_b_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert all(record["farm_id"] == client.farm_a_id for record in response.json())
