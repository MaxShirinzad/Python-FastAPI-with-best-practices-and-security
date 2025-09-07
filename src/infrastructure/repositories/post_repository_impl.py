from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from domain.models.post import Post
from application.interfaces.repository import IRepository
from infrastructure.database.models.post_model import PostModel

class PostRepository(IRepository[Post, int]):
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def get_by_id(self, id: int) -> Optional[Post]:
        result = await self.session.execute(
            select(PostModel).where(PostModel.id == id)
        )
        post_model = result.scalar_one_or_none()
        return Post.from_orm(post_model) if post_model else None
    
    async def get_all(self, skip: int = 0, limit: int = 100) -> List[Post]:
        result = await self.session.execute(
            select(PostModel).offset(skip).limit(limit)
        )
        post_models = result.scalars().all()
        return [Post.from_orm(post_model) for post_model in post_models]
    
    async def create(self, entity: Post) -> Post:
        post_model = PostModel(**entity.model_dump(exclude={"id", "created_at", "updated_at"}))
        self.session.add(post_model)
        await self.session.commit()
        await self.session.refresh(post_model)
        return Post.from_orm(post_model)
    
    async def update(self, id: int, entity: Post) -> Optional[Post]:
        await self.session.execute(
            update(PostModel)
            .where(PostModel.id == id)
            .values(**entity.model_dump(exclude={"id", "created_at", "updated_at"}))
        )
        await self.session.commit()
        return await self.get_by_id(id)
    
    async def delete(self, id: int) -> bool:
        await self.session.execute(
            delete(PostModel).where(PostModel.id == id)
        )
        await self.session.commit()
        return True