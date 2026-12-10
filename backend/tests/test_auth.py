from fastapi.testclient import TestClient


def test_signup_login_me_and_logout_flow(client: TestClient) -> None:
    # Signup -> 201 Created
    signup_resp = client.post(
        "/api/auth/signup",
        json={"email": "Alice@Example.com", "password": "StrongPassword1!"},
    )
    assert signup_resp.status_code == 201
    signup_data = signup_resp.json()
    assert signup_data["token_type"] == "bearer"
    assert signup_data["user"]["email"] == "alice@example.com"
    token = signup_data["access_token"]

    # Duplicate email -> 400 Bad Request
    dup_resp = client.post(
        "/api/auth/signup",
        json={"email": "alice@example.com", "password": "StrongPassword1!"},
    )
    assert dup_resp.status_code == 400

    # Short password -> 422 Validation Error
    weak_resp = client.post(
        "/api/auth/signup",
        json={"email": "bob@example.com", "password": "short"},
    )
    assert weak_resp.status_code == 422

    # Wrong password -> 401 Unauthorized
    bad_login = client.post(
        "/api/auth/login",
        json={"email": "alice@example.com", "password": "WrongPassword"},
    )
    assert bad_login.status_code == 401

    # Valid login -> 200 OK
    good_login = client.post(
        "/api/auth/login",
        json={"email": "alice@example.com", "password": "StrongPassword1!"},
    )
    assert good_login.status_code == 200
    login_token = good_login.json()["access_token"]

    # Protected /me works with Bearer token and fails without it
    assert client.get("/api/auth/me").status_code == 401
    me_resp = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_resp.status_code == 200
    assert me_resp.json()["email"] == "alice@example.com"

    # Logout revokes the token immediately
    logout_resp = client.post("/api/auth/logout", headers={"Authorization": f"Bearer {token}"})
    assert logout_resp.status_code == 200

    revoked_resp = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert revoked_resp.status_code == 401

    # Login token remains valid because it has a distinct jti
    still_valid = client.get("/api/auth/me", headers={"Authorization": f"Bearer {login_token}"})
    assert still_valid.status_code == 200
