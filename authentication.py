from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from typing import Optional

from schemas.schemas import TokenData
from models.models import User, Role
from services import auth_service
from data import database

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/token")

async def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        token_data: Optional[TokenData] = auth_service.decode_access_token(token)
        if token_data is None:
            raise credentials_exception
    except JWTError as e:
        if "Signature has expired" in str(e):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has expired",
                headers={"WWW-Authenticate": "Bearer"},
            )
        elif "Invalid signature" in str(e) or "Error decoding signature" in str(e):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has an invalid signature",
                headers={"WWW-Authenticate": "Bearer"},
            )
        elif "Missing claim 'sub'" in str(e) or "Missing claim 'role'" in str(e):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token is missing required claims (sub or role)",
                headers={"WWW-Authenticate": "Bearer"},
            )
        else:
            raise credentials_exception # General JWT error

    user = database.get_user_by_username(token_data.username)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, # Changed from 401 to 403 as user is known but inactive
            detail="Account is inactive",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user