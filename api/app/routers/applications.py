from fastapi import APIRouter, status

from app import repository
from app.auth import CurrentUser, DbSession
from app.models import Application
from app.schemas import ApplicationCreate, ApplicationRead

router = APIRouter(prefix="/applications", tags=["applications"])


@router.get("", response_model=list[ApplicationRead])
def list_applications(user: CurrentUser, session: DbSession) -> list[Application]:
    return repository.list_applications(session, user)


@router.post("", response_model=ApplicationRead, status_code=status.HTTP_201_CREATED)
def create_application(
    payload: ApplicationCreate, user: CurrentUser, session: DbSession
) -> Application:
    return repository.create_application(session, user, payload)
