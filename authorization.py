from fastapi import Depends, HTTPException, status
from models.models import User, Role, Resource
from dependencies.authentication import get_current_user
from data import database

def get_current_admin_user(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != Role.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Operation requires Admin privileges",
        )
    return current_user

def check_resource_ownership(resource_id: str, current_user: User = Depends(get_current_user)) -> Resource:
    resource = database.get_resource_by_id(resource_id)
    if not resource:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resource not found")

    if current_user.role == Role.ADMIN:
        return resource # Admin can access any resource

    if resource.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this resource",
        )
    return resource