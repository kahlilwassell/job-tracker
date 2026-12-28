"""Typed settings loaded from environment variables (12-factor style)."""

from enum import StrEnum
from functools import lru_cache

from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Environment(StrEnum):
    LOCAL = "local"
    TEST = "test"
    DEV = "dev"
    PROD = "prod"


class AuthMode(StrEnum):
    # Every request is treated as one fixed local user. Never allowed in deployed envs.
    DEV = "dev"
    # Validate an access token from the OIDC provider set by OIDC_ISSUER. See app/auth.py.
    JWT = "jwt"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    environment: Environment = Environment.LOCAL
    database_url: str = "postgresql+psycopg://jobtracker:jobtracker@localhost:5432/jobtracker"
    auth_mode: AuthMode = AuthMode.DEV
    # Required when AUTH_MODE=jwt. The issuer must match the token's "iss" claim exactly.
    oidc_issuer: str = ""
    oidc_client_id: str = ""
    # Comma-separated list of browser origins allowed to call the API.
    cors_origins: str = "http://localhost:5173"

    @field_validator("database_url")
    @classmethod
    def _use_psycopg_driver(cls, url: str) -> str:
        """Accept the URL exactly as hosts like Neon show it (postgresql://...)."""
        for prefix in ("postgresql://", "postgres://"):
            if url.startswith(prefix):
                return "postgresql+psycopg://" + url.removeprefix(prefix)
        return url

    @model_validator(mode="after")
    def _dev_auth_only_locally(self) -> "Settings":
        if self.auth_mode is AuthMode.DEV and self.environment in (
            Environment.DEV,
            Environment.PROD,
        ):
            raise ValueError(
                "AUTH_MODE=dev is only allowed when ENVIRONMENT is local or test. "
                "A deployed API must validate real tokens."
            )
        return self

    @model_validator(mode="after")
    def _jwt_auth_needs_a_provider(self) -> "Settings":
        if self.auth_mode is AuthMode.JWT and not (self.oidc_issuer and self.oidc_client_id):
            raise ValueError("AUTH_MODE=jwt requires OIDC_ISSUER and OIDC_CLIENT_ID.")
        return self

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
