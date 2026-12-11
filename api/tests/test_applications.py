import uuid

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import repository
from app.db import get_engine
from app.models import ApplicationStatus, StatusEvent, User
from app.schemas import ApplicationCreate


def test_health(client: TestClient) -> None:
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok", "database": "ok"}


def test_create_then_list(client: TestClient) -> None:
    resp = client.post(
        "/applications",
        json={
            "company_name": "Acme",
            "role_title": "Backend Engineer",
            "posting_url": "https://acme.example/jobs/1",
            "applied_at": "2026-12-01",
        },
    )
    assert resp.status_code == 201, resp.text
    created = resp.json()
    assert created["current_status"] == "applied"
    assert created["company"]["name"] == "Acme"

    listed = client.get("/applications").json()
    assert [a["id"] for a in listed] == [created["id"]]


def test_list_is_newest_first(client: TestClient) -> None:
    for role in ("First", "Second"):
        client.post("/applications", json={"company_name": "Acme", "role_title": role})
    roles = [a["role_title"] for a in client.get("/applications").json()]
    assert roles == ["Second", "First"]


def test_company_names_are_deduplicated(client: TestClient) -> None:
    a = client.post("/applications", json={"company_name": "Acme", "role_title": "A"}).json()
    b = client.post("/applications", json={"company_name": "  acme ", "role_title": "B"}).json()
    assert a["company"]["id"] == b["company"]["id"]


def test_create_records_initial_status_event(client: TestClient) -> None:
    created = client.post(
        "/applications",
        json={"company_name": "Acme", "role_title": "A", "status": "wishlist"},
    ).json()
    with Session(get_engine()) as s:
        events = s.scalars(
            select(StatusEvent).where(StatusEvent.application_id == uuid.UUID(created["id"]))
        ).all()
    assert [(e.from_status, e.to_status) for e in events] == [(None, ApplicationStatus.WISHLIST)]


def test_validation_errors(client: TestClient) -> None:
    resp = client.post("/applications", json={"company_name": "", "role_title": "A"})
    assert resp.status_code == 422
    resp = client.post(
        "/applications", json={"company_name": "A", "role_title": "B", "status": "hired"}
    )
    assert resp.status_code == 422


def test_users_only_see_their_own_applications() -> None:
    with Session(get_engine()) as s:
        alice = User(auth_provider_id="alice")
        bob = User(auth_provider_id="bob")
        s.add_all([alice, bob])
        s.commit()
        repository.create_application(
            s, alice, ApplicationCreate(company_name="Acme", role_title="Alice's job")
        )
        assert repository.list_applications(s, bob) == []
        assert len(repository.list_applications(s, alice)) == 1


def test_liveness(client: TestClient) -> None:
    assert client.get("/health/live").json() == {"status": "ok"}
