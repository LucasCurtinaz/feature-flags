from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.security import require_admin_api_key
from app.db.session import get_db_session
from app.schemas.flag import (
    FeatureFlagCreate,
    FeatureFlagListResponse,
    FeatureFlagResponse,
    FeatureFlagUpdate,
)
from app.schemas.project import ProjectCreate, ProjectResponse
from app.services.flag_service import FeatureFlagService
from app.services.project_service import ProjectService

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_admin_api_key)])


@router.post("/projects", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ProjectCreate,
    session: Session = Depends(get_db_session),
) -> ProjectResponse:
    service = ProjectService(session)
    return service.create_project(payload)


@router.get("/projects", response_model=list[ProjectResponse])
def list_projects(session: Session = Depends(get_db_session)) -> list[ProjectResponse]:
    service = ProjectService(session)
    return service.list_projects()


@router.post("/flags", response_model=FeatureFlagResponse, status_code=status.HTTP_201_CREATED)
def create_flag(
    payload: FeatureFlagCreate,
    session: Session = Depends(get_db_session),
) -> FeatureFlagResponse:
    service = FeatureFlagService(session)
    return service._to_response(service.create_flag(payload))


@router.get("/flags", response_model=FeatureFlagListResponse)
def list_flags(
    project: str = Query(..., min_length=1),
    session: Session = Depends(get_db_session),
) -> FeatureFlagListResponse:
    service = FeatureFlagService(session)
    return service.list_flags(project)


@router.put("/flags/{flag_key}", response_model=FeatureFlagResponse)
def update_flag(
    flag_key: str,
    payload: FeatureFlagUpdate,
    project: str = Query(..., min_length=1),
    session: Session = Depends(get_db_session),
) -> FeatureFlagResponse:
    service = FeatureFlagService(session)
    return service._to_response(service.update_flag(project, flag_key, payload))
