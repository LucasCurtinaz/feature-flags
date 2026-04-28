from fastapi import Depends, Header, HTTPException, status

from app.core.config import Settings, get_settings


def require_admin_api_key(
    x_api_key: str | None = Header(default=None),
    settings: Settings = Depends(get_settings),
) -> None:
    print(x_api_key, settings.admin_api_key)
    if x_api_key != settings.admin_api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid admin API key.",
        )
