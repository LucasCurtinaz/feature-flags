from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.repositories.audit_log_repository import AuditLogRepository
from app.repositories.project_repository import ProjectRepository
from app.schemas.project import ProjectCreate


class ProjectService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.projects = ProjectRepository(session)
        self.audit_logs = AuditLogRepository(session)

    def create_project(self, payload: ProjectCreate):
        try:
            project = self.projects.create(
                name=payload.name,
                slug=payload.slug,
                description=payload.description,
            )
            self.audit_logs.create(
                entity_type="project",
                entity_id=payload.slug,
                action="created",
                metadata_json={"name": payload.name},
            )
            self.session.commit()
            self.session.refresh(project)
            return project
        except IntegrityError as exc:
            self.session.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A project with this slug already exists.",
            ) from exc

    def list_projects(self):
        return self.projects.list_all()
