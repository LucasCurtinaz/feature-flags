from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.project import Project


class ProjectRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, *, name: str, slug: str, description: str | None) -> Project:
        project = Project(name=name, slug=slug, description=description)
        self.session.add(project)
        self.session.flush()
        return project

    def list_all(self) -> list[Project]:
        return list(self.session.scalars(select(Project).order_by(Project.name)))

    def get_by_slug(self, slug: str) -> Project | None:
        return self.session.scalar(select(Project).where(Project.slug == slug))
