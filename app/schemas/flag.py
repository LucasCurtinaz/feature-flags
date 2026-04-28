from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.core.constants import Environment


class FlagEnvironmentStates(BaseModel):
    dev: bool
    staging: bool
    prd: bool


class FeatureFlagCreate(BaseModel):
    project: str = Field(min_length=1, max_length=100)
    key: str = Field(min_length=1, max_length=100, pattern=r"^[a-z0-9]+(?:_[a-z0-9]+)*$")
    name: str = Field(min_length=1, max_length=255)
    description: str | None = None
    states: FlagEnvironmentStates


class FeatureFlagUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = None
    states: FlagEnvironmentStates
    is_archived: bool = False


class FeatureFlagResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    key: str
    name: str
    description: str | None
    is_archived: bool
    created_at: datetime
    updated_at: datetime
    states: FlagEnvironmentStates


class FeatureFlagListResponse(BaseModel):
    project: str
    flags: list[FeatureFlagResponse]


class PublicFlagsResponse(BaseModel):
    project: str
    environment: Environment
    flags: dict[str, bool]
