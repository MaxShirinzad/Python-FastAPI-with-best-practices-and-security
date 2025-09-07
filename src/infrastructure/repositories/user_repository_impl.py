from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from domain.models.user import User
from application.interfaces.repository import IRepository
from infrastructure.database.models.user_model import UserModel

class UserRepository(IRepository[User, int]):
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def get_by_id(self, id: int) -> Optional[User]:
        result = await self.session.execute(
            select(UserModel).where(UserModel.id == id)
        )
        user_model = result.scalar_one_or_none()
        return User.from_orm(user_model) if user_model else None
    
    async def get_by_email(self, email: str) -> Optional[User]:
        result = await self.session.execute(
            select(UserModel).where(UserModel.email == email)
        )
        user_model = result.scalar_one_or_none()
        return User.from_orm(user_model) if user_model else None
    
    async def get_all(self, skip: int = 0, limit: int = 100) -> List[User]:
        result = await self.session.execute(
            select(UserModel).offset(skip).limit(limit)
        )
        user_models = result.scalars().all()
        return [User.from_orm(user_model) for user_model in user_models]
    
    async def create(self, entity: User) -> User:
        user_model = UserModel(**entity.model_dump(exclude={"id", "created_at", "updated_at"}))
        self.session.add(user_model)
        await self.session.commit()
        await self.session.refresh(user_model)
        return User.from_orm(user_model)
    
    async def update(self, id: int, entity: User) -> Optional[User]:
        await self.session.execute(
            update(UserModel)
            .where(UserModel.id == id)
            .values(**entity.model_dump(exclude={"id", "created_at", "updated_at"}))
        )
        await self.session.commit()
        return await self.get_by_id(id)
    
    async def delete(self, id: int) -> bool:
        await self.session.execute(
            delete(UserModel).where(UserModel.id == id)
        )
        await self.session.commit()
        return True