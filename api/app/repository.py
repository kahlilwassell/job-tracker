"""Data access. Every function takes the owning user, so one user can never read another's rows."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Application, Company, StatusEvent, User
from app.schemas import ApplicationCreate


def _normalize(name: str) -> str:
    return " ".join(name.split()).lower()


def get_or_create_company(session: Session, user: User, name: str) -> Company:
    normalized = _normalize(name)
    company = session.scalar(
        select(Company).where(Company.user_id == user.id, Company.normalized_name == normalized)
    )
    if company is None:
        company = Company(user_id=user.id, name=" ".join(name.split()), normalized_name=normalized)
        session.add(company)
        session.flush()
    return company


def create_application(session: Session, user: User, data: ApplicationCreate) -> Application:
    company = get_or_create_company(session, user, data.company_name)
    application = Application(
        user_id=user.id,
        company=company,
        role_title=data.role_title.strip(),
        posting_url=str(data.posting_url) if data.posting_url else None,
        current_status=data.status,
        applied_at=data.applied_at,
        notes=data.notes,
    )
    session.add(application)
    session.flush()
    session.add(
        StatusEvent(
            user_id=user.id,
            application_id=application.id,
            from_status=None,
            to_status=data.status,
        )
    )
    session.commit()
    session.refresh(application)
    return application


def list_applications(session: Session, user: User) -> list[Application]:
    stmt = (
        select(Application)
        .where(Application.user_id == user.id)
        .order_by(Application.created_at.desc())
    )
    return list(session.scalars(stmt))
