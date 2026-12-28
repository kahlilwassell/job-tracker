"""Token checks, using a throwaway RSA key in place of the provider's published keys."""

import time
from collections.abc import Callable, Iterator
from types import SimpleNamespace
from typing import Any

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient

from app import auth
from app.config import AuthMode, Environment, Settings, get_settings
from app.main import create_app

ISSUER = "https://issuer.example/pool"
CLIENT_ID = "web-client"
PROVIDER_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
OTHER_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)


def make_token(key: rsa.RSAPrivateKey = PROVIDER_KEY, **overrides: Any) -> str:
    claims = {
        "sub": "user-1",
        "iss": ISSUER,
        "client_id": CLIENT_ID,
        "exp": int(time.time()) + 300,
        **overrides,
    }
    return jwt.encode({k: v for k, v in claims.items() if v is not None}, key, algorithm="RS256")


def use_signing_key(monkeypatch: pytest.MonkeyPatch, lookup: Callable[[str], Any]) -> None:
    fake = SimpleNamespace(get_signing_key_from_jwt=lookup)
    monkeypatch.setattr(auth, "_jwks_client", lambda issuer: fake)


@pytest.fixture
def jwt_client(monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    use_signing_key(monkeypatch, lambda token: SimpleNamespace(key=PROVIDER_KEY.public_key()))
    app = create_app()
    app.dependency_overrides[get_settings] = lambda: Settings(
        environment=Environment.PROD,
        auth_mode=AuthMode.JWT,
        oidc_issuer=ISSUER,
        oidc_client_id=CLIENT_ID,
    )
    with TestClient(app) as c:
        yield c


def bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.parametrize("client_claim", ["client_id", "azp"])
def test_valid_token_is_accepted(jwt_client: TestClient, client_claim: str) -> None:
    token = make_token(**{"client_id": None, client_claim: CLIENT_ID})
    assert jwt_client.get("/applications", headers=bearer(token)).status_code == 200


def test_each_subject_sees_only_their_own_applications(jwt_client: TestClient) -> None:
    first, second = bearer(make_token(sub="user-1")), bearer(make_token(sub="user-2"))
    body = {"company_name": "Acme", "role_title": "Engineer"}
    assert jwt_client.post("/applications", json=body, headers=first).status_code == 201
    assert len(jwt_client.get("/applications", headers=first).json()) == 1
    assert jwt_client.get("/applications", headers=second).json() == []


@pytest.mark.parametrize(
    "token",
    [
        pytest.param("not-a-jwt", id="malformed"),
        pytest.param(make_token(key=OTHER_KEY), id="wrong signature"),
        pytest.param(make_token(exp=int(time.time()) - 10), id="expired"),
        pytest.param(make_token(iss="https://evil.example"), id="wrong issuer"),
        pytest.param(make_token(client_id="another-app"), id="another app's token"),
        pytest.param(make_token(client_id=None, aud=CLIENT_ID), id="ID token"),
        pytest.param(make_token(sub=None), id="no subject"),
        pytest.param(jwt.encode({"sub": "user-1"}, "x" * 32, algorithm="HS256"), id="HS256"),
    ],
)
def test_bad_tokens_are_rejected(jwt_client: TestClient, token: str) -> None:
    assert jwt_client.get("/applications", headers=bearer(token)).status_code == 401


def test_missing_token_is_rejected(jwt_client: TestClient) -> None:
    assert jwt_client.get("/applications").status_code == 401


def test_provider_outage_is_not_reported_as_a_bad_token(
    jwt_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    def unreachable(token: str) -> Any:
        raise jwt.PyJWKClientConnectionError("down")

    use_signing_key(monkeypatch, unreachable)
    assert jwt_client.get("/applications", headers=bearer(make_token())).status_code == 503
