from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.constants import Environment
from app.db.session import get_db_session
from app.schemas.flag import PublicFlagsResponse
from app.services.flag_service import FeatureFlagService

router = APIRouter(tags=["flags"])


@router.get("/flags", response_model=PublicFlagsResponse)
def get_flags(
    project: str = Query(..., min_length=1),
    environment: Environment = Query(...),
    session: Session = Depends(get_db_session),
) -> PublicFlagsResponse:
    service = FeatureFlagService(session)
    flags = service.get_public_flags(project, environment)
    return PublicFlagsResponse(project=project, environment=environment, flags=flags)
