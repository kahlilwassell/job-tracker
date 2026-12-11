"""Authentication seam.

Every route that touches user data depends on `get_current_user`. The rest of the app only
ever sees a `User` row, so choosing an identity provider later (Cognito, Clerk, Auth0) means
implementing `_user_from_token` and nothing else.
"""

from typing import Annotated

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import AuthMode, Settings, get_settings
from app.db import get_session
from app.models import User

DEV_USER_SUBJECT = "dev"


def _get_or_create_user(session: Session, subject: str, email: str | None = None) -> User:
    user = session.scalar(select(User).where(User.auth_provider_id == subject))
    if user is None:
        user = User(auth_provider_id=subject, email=email)
        session.add(user)
        session.commit()
    return user


def _user_from_token(session: Session, token: str) -> User:
    # TODO(auth): verify the JWT signature against the provider's JWKS, check iss/aud/exp,
    # then call _get_or_create_user(session, claims["sub"], claims.get("email")).
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Token authentication is not implemented yet.",
    )


def get_current_user(
    settings: Annotated[Settings, Depends(get_settings)],
    session: Annotated[Session, Depends(get_session)],
    authorization: Annotated[str | None, Header()] = None,
) -> User:
    if settings.auth_mode is AuthMode.DEV:
        return _get_or_create_user(session, DEV_USER_SUBJECT, "dev@localhost")

    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing bearer token.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return _user_from_token(session, authorization.split(" ", 1)[1])


CurrentUser = Annotated[User, Depends(get_current_user)]
DbSession = Annotated[Session, Depends(get_session)]
