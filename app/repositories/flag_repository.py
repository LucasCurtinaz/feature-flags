from sqlalchemy import Select, select
from sqlalchemy.orm import Session, joinedload

from app.models.feature_flag import FeatureFlag


class FeatureFlagRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, flag: FeatureFlag) -> FeatureFlag:
        self.session.add(flag)
        self.session.flush()
        self.session.refresh(flag)
        return flag

    def list_by_project(self, project_slug: str, *, active_only: bool = False) -> list[FeatureFlag]:
        statement: Select[tuple[FeatureFlag]] = (
            select(FeatureFlag)
            .join(FeatureFlag.project)
            .options(joinedload(FeatureFlag.project))
            .where(FeatureFlag.project.has(slug=project_slug))
            .order_by(FeatureFlag.key)
        )
        if active_only:
            statement = statement.where(FeatureFlag.is_archived.is_(False))
        return list(self.session.scalars(statement))

    def get_by_project_and_key(self, project_slug: str, flag_key: str) -> FeatureFlag | None:
        statement = (
            select(FeatureFlag)
            .join(FeatureFlag.project)
            .options(joinedload(FeatureFlag.project))
            .where(FeatureFlag.project.has(slug=project_slug), FeatureFlag.key == flag_key)
        )
        return self.session.scalar(statement)
