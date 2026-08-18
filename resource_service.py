import uuid
from datetime import datetime
from typing import List, Optional, Dict

from models.models import Resource, User
from schemas.schemas import ResourceCreate, ResourceUpdate
from data import database

def create_resource_for_user(resource_data: ResourceCreate, current_user: User) -> Resource:
    new_resource_id = str(uuid.uuid4())
    owner_id_to_assign = current_user.id
    if current_user.role.ADMIN and resource_data.owner_id:
        # Admin can create resource for a specific owner_id
        target_owner = database.get_user_by_id(resource_data.owner_id)
        if not target_owner:
            raise ValueError(f"Owner with ID {resource_data.owner_id} not found.")
        owner_id_to_assign = resource_data.owner_id
    elif resource_data.owner_id and resource_data.owner_id != current_user.id:
        raise ValueError("Users can only create resources for themselves.")

    new_resource = Resource(
        id=new_resource_id,
        title=resource_data.title,
        description=resource_data.description,
        owner_id=owner_id_to_assign,
        created_at=datetime.now(),
        updated_at=datetime.now()
    )
    return database.create_resource(new_resource)

def get_resource(resource_id: str) -> Optional[Resource]:
    return database.get_resource_by_id(resource_id)

def get_all_resources() -> List[Resource]:
    return database.get_all_resources()

def get_user_resources(user_id: str) -> List[Resource]:
    return database.get_resources_by_owner_id(user_id)

def update_resource(resource_id: str, resource_data: ResourceUpdate) -> Optional[Resource]:
    updates = resource_data.model_dump(exclude_unset=True)
    return database.update_resource(resource_id, updates)

def delete_resource(resource_id: str) -> bool:
    return database.delete_resource(resource_id)