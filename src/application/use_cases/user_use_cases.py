from typing import List, Optional
from domain.models.user import User, UserCreate, UserUpdate
from application.interfaces.repository import IRepository
from core.exceptions import NotFoundException, DuplicateEntryException
from core.security import verify_password, get_password_hash

class UserUseCases:
    def __init__(self, user_repository: IRepository[User, int]):
        self.user_repository = user_repository
    
    async def get_user(self, user_id: int) -> User:
        user = await self.user_repository.get_by_id(user_id)
        if not user:
            raise NotFoundException("User not found")
        return user
    
    async def get_users(self, skip: int = 0, limit: int = 100) -> List[User]:
        return await self.user_repository.get_all(skip=skip, limit=limit)
    
    async def create_user(self, user_create: UserCreate) -> User:
        # Check if user already exists
        existing_user = await self.user_repository.get_by_email(user_create.email)
        if existing_user:
            raise DuplicateEntryException("User with this email already exists")
        
        # Hash password
        hashed_password = get_password_hash(user_create.password)
        user_dict = user_create.model_dump()
        user_dict.update({"password": hashed_password})
        
        return await self.user_repository.create(User(**user_dict))
    
    async def update_user(self, user_id: int, user_update: UserUpdate) -> User:
        user = await self.get_user(user_id)
        
        update_data = user_update.model_dump(exclude_unset=True)
        
        # Handle password hashing if password is being updated
        if "password" in update_data:
            update_data["password"] = get_password_hash(update_data["password"])
        
        updated_user = user.model_copy(update=update_data)
        return await self.user_repository.update(user_id, updated_user)
    
    async def delete_user(self, user_id: int) -> bool:
        await self.get_user(user_id)  # Verify user exists
        return await self.user_repository.delete(user_id)