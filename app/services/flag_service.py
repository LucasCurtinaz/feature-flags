from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.constants import Environment
from app.models.feature_flag import FeatureFlag
from app.repositories.audit_log_repository import AuditLogRepository
from app.repositories.flag_repository import FeatureFlagRepository
from app.repositories.project_repository import ProjectRepository
from app.schemas.flag import FeatureFlagCreate, FeatureFlagListResponse, FeatureFlagResponse, FeatureFlagUpdate


class FeatureFlagService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.flags = FeatureFlagRepository(session)
        self.projects = ProjectRepository(session)
        self.audit_logs = AuditLogRepository(session)

    def create_flag(self, payload: FeatureFlagCreate) -> FeatureFlag:
        project = self.projects.get_by_slug(payload.project)
        if project is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")

        flag = FeatureFlag(
            project_id=project.id,
            key=payload.key,
            name=payload.name,
            description=payload.description,
            enabled_dev=payload.states.dev,
            enabled_staging=payload.states.staging,
            enabled_prd=payload.states.prd,
        )
        try:
            created_flag = self.flags.create(flag)
            self.audit_logs.create(
                entity_type="feature_flag",
                entity_id=f"{payload.project}:{payload.key}",
                action="created",
                metadata_json={"states": payload.states.model_dump()},
            )
            self.session.commit()
            self.session.refresh(created_flag)
            return created_flag
        except IntegrityError as exc:
            self.session.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A feature flag with this key already exists for the project.",
            ) from exc

    def list_flags(self, project_slug: str) -> FeatureFlagListResponse:
        project = self.projects.get_by_slug(project_slug)
        if project is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")

        flags = self.flags.list_by_project(project_slug)
        return FeatureFlagListResponse(
            project=project.slug,
            flags=[self._to_response(flag) for flag in flags],
        )

    def update_flag(self, project_slug: str, flag_key: str, payload: FeatureFlagUpdate) -> FeatureFlag:
        project = self.projects.get_by_slug(project_slug)
        if project is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")

        flag = self.flags.get_by_project_and_key(project_slug, flag_key)
        if flag is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Feature flag not found.")

        flag.name = payload.name
        flag.description = payload.description
        flag.enabled_dev = payload.states.dev
        flag.enabled_staging = payload.states.staging
        flag.enabled_prd = payload.states.prd
        flag.is_archived = payload.is_archived

        self.audit_logs.create(
            entity_type="feature_flag",
            entity_id=f"{project_slug}:{flag_key}",
            action="updated",
            metadata_json={
                "states": payload.states.model_dump(),
                "is_archived": payload.is_archived,
            },
        )
        self.session.commit()
        self.session.refresh(flag)
        return flag

    def get_public_flags(self, project_slug: str, environment: Environment) -> dict[str, bool]:
        project = self.projects.get_by_slug(project_slug)
        if project is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")

        flags = self.flags.list_by_project(project_slug, active_only=True)
        return {flag.key: self._environment_value(flag, environment) for flag in flags}

    def _to_response(self, flag: FeatureFlag) -> FeatureFlagResponse:
        return FeatureFlagResponse(
            key=flag.key,
            name=flag.name,
            description=flag.description,
            is_archived=flag.is_archived,
            created_at=flag.created_at,
            updated_at=flag.updated_at,
            states={
                "dev": flag.enabled_dev,
                "staging": flag.enabled_staging,
                "prd": flag.enabled_prd,
            },
        )

    @staticmethod
    def _environment_value(flag: FeatureFlag, environment: Environment) -> bool:
        if environment == Environment.DEV:
            return flag.enabled_dev
        if environment == Environment.STAGING:
            return flag.enabled_staging
        return flag.enabled_prd
