"""Authentication.

Every route that touches user data depends on `get_current_user`. The rest of the app only
ever sees a `User` row. Tokens are verified with standard OIDC rules, so changing identity
provider means changing OIDC_ISSUER and OIDC_CLIENT_ID, not this file.
"""

from functools import lru_cache
from typing import Annotated, Any

import jwt
from fastapi import Depends, Header, HTTPException, status
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.config import AuthMode, Settings, get_settings
from app.db import get_session
from app.models import User

DEV_USER_SUBJECT = "dev"


def _get_or_create_user(session: Session, subject: str, email: str | None = None) -> User:
    by_subject = select(User).where(User.auth_provider_id == subject)
    user = session.scalar(by_subject)
    if user is None:
        # A browser can send several first requests at once, so tolerate losing the race.
        session.execute(
            insert(User)
            .values(auth_provider_id=subject, email=email)
            .on_conflict_do_nothing(index_elements=[User.auth_provider_id])
        )
        session.commit()
        user = session.scalars(by_subject).one()
    return user


@lru_cache
def _jwks_client(issuer: str) -> jwt.PyJWKClient:
    """Fetches the provider's public signing keys and caches them for the process lifetime."""
    return jwt.PyJWKClient(f"{issuer.rstrip('/')}/.well-known/jwks.json", timeout=5)


def _unauthorized(detail: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


def verify_access_token(settings: Settings, token: str) -> dict[str, Any]:
    """Return the token's claims, or raise 401 if it is not a valid token for this app."""
    try:
        key = _jwks_client(settings.oidc_issuer).get_signing_key_from_jwt(token)
        claims: dict[str, Any] = jwt.decode(
            token,
            key.key,
            algorithms=["RS256"],
            issuer=settings.oidc_issuer,
            # Providers disagree on "aud" in access tokens (Cognito omits it), so the check
            # that the token was issued to this app uses the client ID claim below.
            options={"require": ["exp", "iss", "sub"], "verify_aud": False},
        )
    except jwt.PyJWKClientConnectionError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Could not reach the sign-in provider.",
        ) from exc
    except jwt.PyJWTError as exc:
        raise _unauthorized("Invalid or expired token.") from exc

    # Cognito names this claim "client_id"; Auth0 and most others use "azp". ID tokens from
    # Cognito have neither, so they are rejected here too.
    if (claims.get("client_id") or claims.get("azp")) != settings.oidc_client_id:
        raise _unauthorized("Token was not issued to this app.")
    return claims


def get_current_user(
    settings: Annotated[Settings, Depends(get_settings)],
    session: Annotated[Session, Depends(get_session)],
    authorization: Annotated[str | None, Header()] = None,
) -> User:
    if settings.auth_mode is AuthMode.DEV:
        return _get_or_create_user(session, DEV_USER_SUBJECT, "dev@localhost")

    if not authorization or not authorization.lower().startswith("bearer "):
        raise _unauthorized("Missing bearer token.")
    claims = verify_access_token(settings, authorization.split(" ", 1)[1])
    return _get_or_create_user(session, claims["sub"], claims.get("email"))


CurrentUser = Annotated[User, Depends(get_current_user)]
DbSession = Annotated[Session, Depends(get_session)]
