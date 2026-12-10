from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import app
from app.routers.submissions import get_gemini_service
from app.services.word_count import count_words
from tests.conftest import FakeGeminiService


def _make_text(word_count: int, prefix: str = "word") -> str:
    return " ".join(f"{prefix}{i}" for i in range(word_count))


def _auth_headers(client: TestClient, email: str = "user@example.com") -> dict[str, str]:
    resp = client.post(
        "/api/auth/signup",
        json={"email": email, "password": "StrongPassword1!"},
    )
    assert resp.status_code == 201
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


def test_submission_validation_and_word_cap_enforcement(client: TestClient) -> None:
    headers = _auth_headers(client)

    # Unauthenticated -> 401
    assert client.post("/api/submissions", json={"texts": [_make_text(180)] * 10}).status_code == 401

    # Wrong number of texts -> 422
    assert client.post("/api/submissions", headers=headers, json={"texts": [_make_text(180)] * 9}).status_code == 422

    # Out-of-range word count (< 150 or > 250) -> 400
    too_short = [_make_text(100)] + [_make_text(180)] * 9
    assert client.post("/api/submissions", headers=headers, json={"texts": too_short}).status_code == 400

    too_long = [_make_text(260)] + [_make_text(180)] * 9
    assert client.post("/api/submissions", headers=headers, json={"texts": too_long}).status_code == 400

    # Gemini returns >100 words on initial attempt AND retry -> code must cap at <= 100 words
    oversized_gemini = FakeGeminiService(
        responses=[
            _make_text(145, prefix="initial"),
            _make_text(120, prefix="retried"),
        ]
    )
    app.dependency_overrides[get_gemini_service] = lambda: oversized_gemini

    valid_payload = {"texts": [_make_text(175, prefix=f"box{i}") for i in range(10)]}
    create_resp = client.post("/api/submissions", headers=headers, json=valid_payload)
    assert create_resp.status_code == 201
    body = create_resp.json()
    assert oversized_gemini.calls == 2
    assert body["cached"] is False
    assert body["analysis_word_count"] <= 100
    assert count_words(body["analysis"]) <= 100

    # Identical submission uses cache and avoids calling Gemini again
    cached_resp = client.post("/api/submissions", headers=headers, json=valid_payload)
    assert cached_resp.status_code == 201
    assert cached_resp.json()["cached"] is True
    assert oversized_gemini.calls == 2


def test_paginated_history_and_ownership_protection(client: TestClient) -> None:
    user1_headers = _auth_headers(client, email="owner@example.com")
    user2_headers = _auth_headers(client, email="other@example.com")

    for idx in range(3):
        payload = {"texts": [_make_text(165, prefix=f"sub{idx}_{box}") for box in range(10)]}
        res = client.post("/api/submissions", headers=user1_headers, json=payload)
        assert res.status_code == 201

    page1 = client.get("/api/submissions?page=1&page_size=2", headers=user1_headers)
    assert page1.status_code == 200
    p1_data = page1.json()
    assert p1_data["total"] == 3
    assert p1_data["total_pages"] == 2
    assert len(p1_data["items"]) == 2

    page2 = client.get("/api/submissions?page=2&page_size=2", headers=user1_headers)
    assert page2.status_code == 200
    assert len(page2.json()["items"]) == 1

    # User 2 sees empty history and gets 403 on User 1's submission
    assert client.get("/api/submissions", headers=user2_headers).json()["total"] == 0
    sub_id = p1_data["items"][0]["id"]
    assert client.get(f"/api/submissions/{sub_id}", headers=user1_headers).status_code == 200
    assert client.get(f"/api/submissions/{sub_id}", headers=user2_headers).status_code == 403
    assert client.get("/api/submissions/999999", headers=user1_headers).status_code == 404


def test_submission_rate_limit(client: TestClient, monkeypatch) -> None:
    monkeypatch.setenv("SUBMISSION_RATE_LIMIT", "2/minute")
    get_settings.cache_clear()
    try:
        headers = _auth_headers(client, email="ratelimit@example.com")
        payload = {"texts": [_make_text(160, prefix="rl") for _ in range(10)]}

        assert client.post("/api/submissions", headers=headers, json=payload).status_code == 201
        assert client.post("/api/submissions", headers=headers, json=payload).status_code == 201
        limited = client.post("/api/submissions", headers=headers, json=payload)
        assert limited.status_code == 429
    finally:
        get_settings.cache_clear()
