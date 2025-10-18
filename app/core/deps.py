from typing import Optional
from fastapi import HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from app.models.models import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def get_current_active_user(current_user: User) -> User:
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

def get_current_active_superuser(current_user: User) -> User:
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    return current_user