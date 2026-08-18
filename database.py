from typing import Dict, List, Optional
from datetime import datetime
import uuid
from models.models import User, Resource, Role
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# In-memory database
users_db: Dict[str, User] = {}
resources_db: Dict[str, Resource] = {}

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def initialize_data():
    # Clear existing data for fresh start on each run (for demo purposes)
    users_db.clear()
    resources_db.clear()

    # Create default admin and user
    admin_password_hash = get_password_hash("adminpass")
    test_user_password_hash = get_password_hash("userpass")
    inactive_user_password_hash = get_password_hash("inactivepass")

    admin_user = User(
        id="adminuser_id",
        username="adminuser",
        email="admin@example.com",
        full_name="Admin User",
        role=Role.ADMIN,
        is_active=True,
        hashed_password=admin_password_hash
    )
    test_user = User(
        id="testuser_id",
        username="testuser",
        email="user@example.com",
        full_name="Test User",
        role=Role.USER,
        is_active=True,
        hashed_password=test_user_password_hash
    )
    inactive_user = User(
        id="inactiveuser_id",
        username="inactiveuser",
        email="inactive@example.com",
        full_name="Inactive User",
        role=Role.USER,
        is_active=False,
        hashed_password=inactive_user_password_hash
    )

    users_db[admin_user.username] = admin_user
    users_db[test_user.username] = test_user
    users_db[inactive_user.username] = inactive_user

    # Create initial resources
    resource1 = Resource(
        id=str(uuid.uuid4()),
        title="Python Basics for Beginners",
        description="A comprehensive guide to learning Python programming from scratch.",
        owner_id=test_user.id,
        created_at=datetime.now(),
        updated_at=datetime.now()
    )
    resource2 = Resource(
        id=str(uuid.uuid4()),
        title="FastAPI Advanced Topics",
        description="Explore advanced features like dependencies, background tasks, and websockets.",
        owner_id=admin_user.id,
        created_at=datetime.now(),
        updated_at=datetime.now()
    )
    resource3 = Resource(
        id=str(uuid.uuid4()),
        title="Secure Coding Practices",
        description="Best practices for writing secure code in web applications.",
        owner_id=test_user.id,
        created_at=datetime.now(),
        updated_at=datetime.now()
    )

    resources_db[resource1.id] = resource1
    resources_db[resource2.id] = resource2
    resources_db[resource3.id] = resource3

    print("Database initialized with sample data.")

# --- User operations ---
def get_user_by_username(username: str) -> Optional[User]:
    return users_db.get(username)

def get_user_by_id(user_id: str) -> Optional[User]:
    for user in users_db.values():
        if user.id == user_id:
            return user
    return None

def get_all_users() -> List[User]:
    return list(users_db.values())

def create_user(user: User) -> User:
    if user.username in users_db:
        raise ValueError("Username already exists")
    if any(u.id == user.id for u in users_db.values()):
        raise ValueError("User ID already exists")
    users_db[user.username] = user
    return user

def update_user(user_id: str, updates: Dict) -> Optional[User]:
    user_to_update = get_user_by_id(user_id)
    if not user_to_update:
        return None
    for key, value in updates.items():
        setattr(user_to_update, key, value)
    return user_to_update

def delete_user(user_id: str) -> bool:
    user_to_delete = get_user_by_id(user_id)
    if not user_to_delete:
        return False
    del users_db[user_to_delete.username]
    return True

# --- Resource operations ---
def get_resource_by_id(resource_id: str) -> Optional[Resource]:
    return resources_db.get(resource_id)

def get_resources_by_owner_id(owner_id: str) -> List[Resource]:
    return [res for res in resources_db.values() if res.owner_id == owner_id]

def get_all_resources() -> List[Resource]:
    return list(resources_db.values())

def create_resource(resource: Resource) -> Resource:
    if resource.id in resources_db:
        raise ValueError("Resource ID already exists")
    resources_db[resource.id] = resource
    return resource

def update_resource(resource_id: str, updates: Dict) -> Optional[Resource]:
    resource_to_update = resources_db.get(resource_id)
    if not resource_to_update:
        return None
    for key, value in updates.items():
        setattr(resource_to_update, key, value)
    resource_to_update.updated_at = datetime.now()
    return resource_to_update

def delete_resource(resource_id: str) -> bool:
    if resource_id in resources_db:
        del resources_db[resource_id]
        return True
    return False