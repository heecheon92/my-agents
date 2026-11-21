"""Provider-free public-demo guest access tests."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from my_agents.api import create_app
from my_agents.api.assistant import get_graph_runner
from my_agents.auth.models import (
    AuthTokenModel,
    GuestAccessCodeModel,
    GuestAccessRequestModel,
    GuestTrialModel,
    SessionModel,
    UserModel,
)
from my_agents.auth.service import AuthService
from my_agents.conversations.models import AgentRunModel, RunStatus
from my_agents.persistence.database import get_database_session
from my_agents.schemas import RouteDecision

from .conftest import verify_latest_auth_email
from .rag_spy_helpers import rag_update_for_spy

GUEST_REQUEST_EMAIL = "guest-requester@example.com"


class _TextChunk:
    def __init__(self, content: str) -> None:
        self.content = content


class GuestSpyGraph:
    """Small deterministic graph for guest run limit tests."""

    def invoke(self, input: dict[str, Any], **kwargs: Any) -> dict[str, Any]:  # noqa: A002
        rag_update = rag_update_for_spy(input, kwargs)
        return {
            **rag_update,
            "reply": f"guest saw {len(input['messages'])} messages",
            "route": RouteDecision(label="general_assistant", explanation="guest spy"),
        }


class GuestCancellingStreamingGraph:
    """Graph spy that simulates cooperative cancellation for guest limit tests."""

    def invoke(self, input: dict[str, Any]) -> dict[str, Any]:  # noqa: A002, ARG002
        raise AssertionError("streaming endpoint should use graph.stream when available")

    def stream(self, input: dict[str, Any], **kwargs: Any):  # noqa: A002, ANN202
        yield {
            "type": "updates",
            "data": {"retrieve_rag_context": rag_update_for_spy(input, kwargs)},
        }
        _mark_latest_running_run_cancelling(input["conversation_id"])
        yield {"type": "messages", "data": (_TextChunk("cancelled"), {})}


def _client(
    monkeypatch,  # noqa: ANN001
    *,
    guest_enabled: bool = True,
    graph: Any | None = None,
) -> TestClient:
    monkeypatch.setenv("MY_AGENTS_RESPONSE_MODE", "deterministic")
    monkeypatch.setenv("MY_AGENTS_SESSION_COOKIE_SECURE", "false")
    monkeypatch.setenv("MY_AGENTS_GUEST_ACCESS_ENABLED", "true" if guest_enabled else "false")
    # Keep enforcement tests small while production-oriented defaults allow a fuller demo.
    monkeypatch.setenv("MY_AGENTS_GUEST_MAX_CONVERSATIONS", "1")
    monkeypatch.setenv("MY_AGENTS_GUEST_MAX_PROMPTS", "5")
    monkeypatch.setenv("MY_AGENTS_GUEST_MAX_DOCUMENT_UPLOADS", "3")
    app = create_app()
    app.dependency_overrides[get_graph_runner] = lambda: graph or GuestSpyGraph()
    return TestClient(app)


def _guest_login(client: TestClient) -> dict[str, Any]:
    code = _request_guest_code(client, email=GUEST_REQUEST_EMAIL)
    login = client.post("/auth/guest/login", json={"code": code})
    assert login.status_code == 200
    return login.json()


def _request_guest_code(client: TestClient, *, email: str) -> str:
    request_response = client.post("/auth/guest/request", json={"email": email})
    assert request_response.status_code == 200
    assert request_response.json() == {"status": "accepted"}
    return _issue_guest_code(email=email)


def _issue_guest_code(*, email: str) -> str:
    session_generator = get_database_session()
    db = next(session_generator)
    try:
        result = AuthService(db).issue_guest_access_code(email=email, ttl=timedelta(minutes=15))
        return result.code
    finally:
        session_generator.close()


def _signup_login(client: TestClient, email: str) -> None:
    password = "correct horse battery staple"
    signup = client.post(
        "/auth/signup", json={"email": email, "nickname": "Test User", "password": password}
    )
    assert signup.status_code == 201
    verify_latest_auth_email(client, email)
    login = client.post("/auth/login", json={"email": email, "password": password})
    assert login.status_code == 200


def _first_row(model):  # noqa: ANN001 - SQLAlchemy model class
    session_generator = get_database_session()
    db = next(session_generator)
    try:
        return db.scalars(select(model)).first()
    finally:
        session_generator.close()


def _mark_latest_running_run_cancelling(conversation_id: str) -> None:
    session_generator = get_database_session()
    db = next(session_generator)
    try:
        run = db.scalar(
            select(AgentRunModel)
            .where(
                AgentRunModel.conversation_id == conversation_id,
                AgentRunModel.status == RunStatus.RUNNING.value,
            )
            .order_by(AgentRunModel.created_at.desc())
        )
        assert run is not None
        run.status = RunStatus.CANCELLING.value
        db.commit()
    finally:
        session_generator.close()


def test_guest_access_is_disabled_by_default(monkeypatch) -> None:  # noqa: ANN001
    client = _client(monkeypatch, guest_enabled=False)

    code_response = client.post("/auth/guest/request", json={"email": GUEST_REQUEST_EMAIL})
    login_response = client.post("/auth/guest/login", json={"code": "not-a-code"})

    assert code_response.status_code == 403
    assert code_response.json()["detail"] == "guest access disabled"
    assert login_response.status_code == 403
    assert login_response.json()["detail"] == "guest access disabled"


def test_guest_policy_is_public_and_uses_runtime_settings(monkeypatch) -> None:  # noqa: ANN001
    monkeypatch.setenv("MY_AGENTS_GUEST_ACCESS_ENABLED", "true")
    monkeypatch.setenv("MY_AGENTS_GUEST_CODE_AUTO_APPROVAL", "true")
    monkeypatch.setenv("MY_AGENTS_GUEST_CODE_TTL_SECONDS", "600")
    monkeypatch.setenv("MY_AGENTS_GUEST_ACCESS_TTL_SECONDS", "43200")
    monkeypatch.setenv("MY_AGENTS_GUEST_MAX_CONVERSATIONS", "4")
    monkeypatch.setenv("MY_AGENTS_GUEST_MAX_PROMPTS", "24")
    monkeypatch.setenv("MY_AGENTS_GUEST_MAX_DOCUMENT_UPLOADS", "6")
    client = TestClient(create_app())

    response = client.get("/auth/guest/policy")

    assert response.status_code == 200
    assert response.json() == {
        "enabled": True,
        "code_delivery_mode": "automatic_email",
        "code_ttl_seconds": 600,
        "session_ttl_seconds": 43200,
        "max_conversations": 4,
        "max_prompts": 24,
        "max_document_uploads": 6,
        "trial_policy": "one_per_email",
        "active_trial_relogin_supported": True,
        "code_resend_cooldown_seconds": 60,
        "code_email_daily_limit": 5,
    }


def test_guest_policy_reports_manual_approval_when_auto_approval_is_off(
    monkeypatch,
) -> None:  # noqa: ANN001
    monkeypatch.setenv("MY_AGENTS_GUEST_ACCESS_ENABLED", "false")
    monkeypatch.setenv("MY_AGENTS_GUEST_CODE_AUTO_APPROVAL", "false")
    client = TestClient(create_app())

    response = client.get("/auth/guest/policy")

    assert response.status_code == 200
    assert response.json()["enabled"] is False
    assert response.json()["code_delivery_mode"] == "manual_approval"


def test_guest_request_records_email_without_returning_code(monkeypatch) -> None:  # noqa: ANN001
    client = _client(monkeypatch)

    response = client.post("/auth/guest/request", json={"email": "Demo.User@Example.COM"})
    request_row = _first_row(GuestAccessRequestModel)
    code_row = _first_row(GuestAccessCodeModel)

    assert response.status_code == 200
    assert response.json() == {"status": "accepted"}
    assert "code" not in response.json()
    assert request_row is not None
    assert request_row.email == "demo.user@example.com"
    assert request_row.status == "pending"
    assert code_row is None


def test_guest_code_redeems_once_and_me_uses_guest_session(monkeypatch) -> None:  # noqa: ANN001
    client = _client(monkeypatch)
    code = _request_guest_code(client, email=GUEST_REQUEST_EMAIL)

    first_login = client.post("/auth/guest/login", json={"code": code})
    reused_login = client.post("/auth/guest/login", json={"code": code})
    me = client.get("/auth/me")

    assert first_login.status_code == 200
    assert "my_agents_session=" in first_login.headers["set-cookie"].lower()
    assert first_login.json()["user"]["email"] is None
    assert first_login.json()["user"]["is_guest"] is True
    assert first_login.json()["user"]["guest_expires_at"] is not None
    assert "user_type" not in first_login.json()["user"]
    assert "can_manage_system_knowledge" not in first_login.json()["user"]
    assert first_login.json()["csrf_token"]
    assert reused_login.status_code == 400
    assert reused_login.json()["detail"] == "invalid or expired guest code"
    assert me.status_code == 200
    assert me.json()["is_guest"] is True
    assert me.json()["email"] is None
    assert "user_type" not in me.json()
    assert "can_manage_system_knowledge" not in me.json()
    request = _first_row(GuestAccessRequestModel)
    assert request.status == "consumed"


def test_expired_guest_code_and_session_are_rejected(monkeypatch) -> None:  # noqa: ANN001
    client = _client(monkeypatch)
    code = _request_guest_code(client, email=GUEST_REQUEST_EMAIL)

    session_generator = get_database_session()
    db = next(session_generator)
    try:
        guest_code = db.scalar(select(GuestAccessCodeModel))
        assert guest_code is not None
        guest_code.expires_at = datetime.now(UTC) - timedelta(seconds=1)
        db.scalar(select(GuestTrialModel)).last_sent_at = datetime.now(UTC) - timedelta(minutes=2)
        db.add(guest_code)
        db.commit()
    finally:
        session_generator.close()

    expired_login = client.post("/auth/guest/login", json={"code": code})
    assert expired_login.status_code == 400
    assert expired_login.json()["detail"] == "invalid or expired guest code"

    _guest_login(client)
    session_generator = get_database_session()
    db = next(session_generator)
    try:
        guest_user = db.scalar(select(UserModel).where(UserModel.account_type == "guest"))
        session = db.scalar(select(SessionModel).where(SessionModel.user_id == guest_user.id))
        assert guest_user is not None
        assert session is not None
        guest_user.guest_expires_at = datetime.now(UTC) - timedelta(seconds=1)
        session.expires_at = datetime.now(UTC) - timedelta(seconds=1)
        db.add_all([guest_user, session])
        db.commit()
    finally:
        session_generator.close()

    me = client.get("/auth/me")
    assert me.status_code == 401


def test_guest_can_create_only_one_conversation(monkeypatch) -> None:  # noqa: ANN001
    client = _client(monkeypatch)
    _guest_login(client)

    first = client.post("/conversations", json={"title": "Guest chat"})
    second = client.post("/conversations", json={"title": "Another guest chat"})

    assert first.status_code == 201
    assert second.status_code == 429
    assert second.json()["detail"] == "guest conversation limit reached"


def test_guest_prompt_cap_applies_to_chat_runs(monkeypatch) -> None:  # noqa: ANN001
    client = _client(monkeypatch)
    _guest_login(client)
    conversation_id = client.post("/conversations", json={"title": "Guest prompts"}).json()["id"]

    responses = [
        client.post(f"/conversations/{conversation_id}/runs", json={"message": f"Prompt {index}"})
        for index in range(5)
    ]
    limited = client.post(
        f"/conversations/{conversation_id}/runs",
        json={"message": "Prompt 6"},
    )

    assert [response.status_code for response in responses] == [200, 200, 200, 200, 200]
    assert limited.status_code == 429
    assert limited.json()["detail"] == "guest prompt limit reached"
    assert limited.json()["code"] == "guest_prompt_limit_reached"


@pytest.mark.parametrize("model", ["gpt-6.2-sol", "gpt-6.2-astra"])
def test_guest_reasoning_preferences_are_fixed_by_the_server(monkeypatch, model) -> None:  # noqa: ANN001
    monkeypatch.setenv("MY_AGENTS_OPENAI_MODEL", model)
    client = _client(monkeypatch)
    _guest_login(client)
    capability = client.get("/capabilities/reasoning")
    conversation_id = client.post("/conversations", json={"title": "Guest reasoning"}).json()["id"]

    response = client.post(
        f"/conversations/{conversation_id}/runs",
        json={
            "message": "Try costly reasoning",
            "reasoning_mode": "pro",
            "reasoning_effort": "max",
        },
    )

    assert capability.status_code == 200
    assert capability.json()["customizable"] is False
    assert capability.json()["default_effort"] == "medium"
    assert response.status_code == 200
    assert response.json()["reasoning_mode"] == "standard"
    assert response.json()["reasoning_effort"] == "medium"


def test_guest_interrupted_prompt_counts_toward_prompt_cap(monkeypatch) -> None:  # noqa: ANN001
    client = _client(monkeypatch, graph=GuestCancellingStreamingGraph())
    _guest_login(client)
    conversation_id = client.post("/conversations", json={"title": "Guest interrupted"}).json()[
        "id"
    ]

    with client.stream(
        "POST",
        f"/conversations/{conversation_id}/runs/stream",
        json={"message": "Interrupted prompt"},
    ) as response:
        assert response.status_code == 200
        assert "event: run_cancelled" in response.read().decode()

    client.app.dependency_overrides[get_graph_runner] = lambda: GuestSpyGraph()
    followups = [
        client.post(f"/conversations/{conversation_id}/runs", json={"message": f"Prompt {index}"})
        for index in range(4)
    ]
    limited = client.post(
        f"/conversations/{conversation_id}/runs",
        json={"message": "Prompt after interrupted plus four"},
    )

    assert [response.status_code for response in followups] == [200, 200, 200, 200]
    assert limited.status_code == 429
    assert limited.json()["detail"] == "guest prompt limit reached"


def test_guest_document_cap_applies_to_creates_and_uploads(monkeypatch) -> None:  # noqa: ANN001
    client = _client(monkeypatch)
    _guest_login(client)
    kb = client.post("/knowledge-bases", json={"name": "Guest KB", "scope": "personal"})
    assert kb.status_code == 201
    kb_id = kb.json()["id"]

    responses = [
        client.post(
            "/documents",
            json={
                "title": f"Guest doc {index}",
                "content": "demo",
                "knowledge_base_id": kb_id,
            },
        )
        for index in range(3)
    ]
    limited_upload = client.post(
        "/documents/upload",
        data={"title": "Too many", "knowledge_base_id": kb_id},
        files={"file": ("not-a.pdf", b"not a pdf", "application/pdf")},
    )

    assert [response.status_code for response in responses] == [201, 201, 201]
    assert limited_upload.status_code == 429
    assert limited_upload.json()["detail"] == "guest document limit reached"


def test_guest_cannot_use_password_reset_or_email_lifecycle(monkeypatch) -> None:  # noqa: ANN001
    monkeypatch.setenv("MY_AGENTS_AUTH_DEV_OUTBOX_ENABLED", "true")
    client = _client(monkeypatch)
    _guest_login(client)
    guest_user = _first_row(UserModel)
    assert guest_user is not None
    assert guest_user.account_type == "guest"

    reset = client.post("/auth/password-reset/request", json={"email": guest_user.email})
    verify = client.post("/auth/verify-email", json={"token": "not-a-guest-token"})
    outbox = client.get("/auth/dev/outbox")
    token = _first_row(AuthTokenModel)

    assert reset.status_code == 202
    assert verify.status_code == 400
    assert outbox.status_code == 403
    assert outbox.json()["detail"] == "not allowed"
    assert token is None


def test_normal_auth_remains_unchanged_with_guest_enabled(monkeypatch) -> None:  # noqa: ANN001
    client = _client(monkeypatch)

    _signup_login(client, "registered-with-guest@example.com")
    me = client.get("/auth/me")

    assert me.status_code == 200
    assert me.json()["email"] == "registered-with-guest@example.com"
    assert me.json()["is_guest"] is False
    assert me.json()["guest_expires_at"] is None
    assert "user_type" not in me.json()
    assert "can_manage_system_knowledge" not in me.json()
