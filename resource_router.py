from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Annotated, Optional
from datetime import datetime

from schemas.schemas import ResourceCreate, ResourcePublic, ResourceUpdate
from models.models import User, Role, Resource
from dependencies.authentication import get_current_user
from dependencies.authorization import get_current_admin_user, check_resource_ownership
from services import resource_service
from data import database

router = APIRouter(prefix="/resources", tags=["Learning Resources"])

@router.post("/", response_model=ResourcePublic, status_code=status.HTTP_201_CREATED, summary="Create a new learning resource")
async def create_resource(
    resource_data: ResourceCreate,
    current_user: Annotated[User, Depends(get_current_user)]
) -> ResourcePublic:
    try:
        if current_user.role == Role.ADMIN and resource_data.owner_id:
            # Admin can specify owner_id for resource creation
            owner_to_check = database.get_user_by_id(resource_data.owner_id)
            if not owner_to_check:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Owner user with ID {resource_data.owner_id} not found.")
        elif resource_data.owner_id and resource_data.owner_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Users can only create resources for themselves.")
        else:
            resource_data.owner_id = current_user.id # Ensure user creates for self if not admin
        
        resource = resource_service.create_resource_for_user(resource_data, current_user)
        return ResourcePublic.model_validate(resource)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.get("/", response_model=List[ResourcePublic], summary="Get all learning resources (Admin) or user's resources (User)")
async def read_resources(
    current_user: Annotated[User, Depends(get_current_user)]
) -> List[ResourcePublic]:
    if current_user.role == Role.ADMIN:
        resources = resource_service.get_all_resources()
    else:
        resources = resource_service.get_user_resources(current_user.id)
    return [ResourcePublic.model_validate(res) for res in resources]

@router.get("/{resource_id}", response_model=ResourcePublic, summary="Get a specific learning resource by ID")
async def read_resource(
    resource: Annotated[Resource, Depends(check_resource_ownership)] # Ownership check integrated
) -> ResourcePublic:
    return ResourcePublic.model_validate(resource)

@router.put("/{resource_id}", response_model=ResourcePublic, summary="Update a learning resource by ID")
async def update_resource(
    resource_id: str,
    resource_data: ResourceUpdate,
    resource_to_update: Annotated[Resource, Depends(check_resource_ownership)] # Ownership check integrated
) -> ResourcePublic:
    updated_resource = resource_service.update_resource(resource_id, resource_data)
    if not updated_resource:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update resource")
    return ResourcePublic.model_validate(updated_resource)

@router.delete("/{resource_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a learning resource by ID")
async def delete_resource(
    resource_id: str,
    resource_to_delete: Annotated[Resource, Depends(check_resource_ownership)] # Ownership check integrated
):
    if not resource_service.delete_resource(resource_id):
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete resource")
    return