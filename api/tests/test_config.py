import pytest
from pydantic import ValidationError

from app.config import AuthMode, Environment, Settings


@pytest.mark.parametrize("env", [Environment.DEV, Environment.PROD])
def test_dev_auth_is_refused_in_deployed_environments(env: Environment) -> None:
    with pytest.raises(ValidationError, match="AUTH_MODE=dev"):
        Settings(environment=env, auth_mode=AuthMode.DEV)


def test_dev_auth_is_allowed_locally() -> None:
    assert Settings(environment=Environment.LOCAL, auth_mode=AuthMode.DEV)


def test_jwt_mode_requires_bearer_token(monkeypatch: pytest.MonkeyPatch) -> None:
    from fastapi.testclient import TestClient

    from app.config import get_settings
    from app.main import create_app

    app = create_app()
    app.dependency_overrides[get_settings] = lambda: Settings(
        environment=Environment.PROD, auth_mode=AuthMode.JWT
    )
    with TestClient(app) as c:
        assert c.get("/applications").status_code == 401
        assert c.get("/applications", headers={"Authorization": "Bearer x"}).status_code == 501
