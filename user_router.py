from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Annotated

from schemas.schemas import UserCreate, UserPublic, UserUpdate
from models.models import User, Role
from dependencies.authentication import get_current_user
from dependencies.authorization import get_current_admin_user
from services import auth_service
from data import database
import uuid

router = APIRouter(prefix="/users", tags=["Users"])

@router.post("/", response_model=UserPublic, status_code=status.HTTP_201_CREATED, summary="Create a new user (Admin only)")
async def create_user(
    user_data: UserCreate,
    current_admin: Annotated[User, Depends(get_current_admin_user)]
) -> UserPublic:
    existing_user = database.get_user_by_username(user_data.username)
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already registered")

    hashed_password = auth_service.get_password_hash(user_data.password)
    user_id = str(uuid.uuid4())
    new_user = User(
        id=user_id,
        username=user_data.username,
        email=user_data.email,
        full_name=user_data.full_name,
        role=user_data.role,
        is_active=user_data.is_active,
        hashed_password=hashed_password
    )
    database.create_user(new_user)
    return UserPublic.model_validate(new_user)

@router.get("/", response_model=List[UserPublic], summary="Get all users (Admin only)")
async def read_users(
    current_admin: Annotated[User, Depends(get_current_admin_user)]
) -> List[UserPublic]:
    users = database.get_all_users()
    return [UserPublic.model_validate(user) for user in users]

@router.get("/{user_id}", response_model=UserPublic, summary="Get user by ID (Admin only)")
async def read_user_by_id(
    user_id: str,
    current_admin: Annotated[User, Depends(get_current_admin_user)]
) -> UserPublic:
    user = database.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return UserPublic.model_validate(user)

@router.put("/{user_id}", response_model=UserPublic, summary="Update user by ID (Admin only)")
async def update_user(
    user_id: str,
    user_update_data: UserUpdate,
    current_admin: Annotated[User, Depends(get_current_admin_user)]
) -> UserPublic:
    user_to_update = database.get_user_by_id(user_id)
    if not user_to_update:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    update_dict = user_update_data.model_dump(exclude_unset=True)
    if "password" in update_dict:
        update_dict["hashed_password"] = auth_service.get_password_hash(update_dict["password"])
        del update_dict["password"] # Remove plain password before updating

    updated_user = database.update_user(user_id, update_dict)
    if not updated_user:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update user")
    return UserPublic.model_validate(updated_user)

@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Deactivate/Delete user by ID (Admin only)")
async def delete_user(
    user_id: str,
    current_admin: Annotated[User, Depends(get_current_admin_user)]
):
    # For a learning portal, it's safer to deactivate rather than hard delete.
    # The requirement implicitly mentioned "block inactive accounts", so deactivation is preferred.
    user_to_deactivate = database.get_user_by_id(user_id)
    if not user_to_deactivate:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    if user_to_deactivate.id == current_admin.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot deactivate your own account")

    database.update_user(user_id, {"is_active": False})
    return