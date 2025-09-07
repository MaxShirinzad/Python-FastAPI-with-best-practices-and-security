from typing import List, Optional
from domain.models.post import Post, PostCreate, PostUpdate
from application.interfaces.repository import IRepository
from core.exceptions import NotFoundException, AuthorizationException

class PostUseCases:
    def __init__(self, post_repository: IRepository[Post, int]):
        self.post_repository = post_repository
    
    async def get_post(self, post_id: int) -> Post:
        post = await self.post_repository.get_by_id(post_id)
        if not post:
            raise NotFoundException("Post not found")
        return post
    
    async def get_posts(self, skip: int = 0, limit: int = 100) -> List[Post]:
        return await self.post_repository.get_all(skip=skip, limit=limit)
    
    async def create_post(self, post_create: PostCreate, author_id: int) -> Post:
        post_data = post_create.model_dump()
        post_data.update({"author_id": author_id})
        return await self.post_repository.create(Post(**post_data))
    
    async def update_post(self, post_id: int, post_update: PostUpdate, user_id: int) -> Post:
        post = await self.get_post(post_id)
        
        # Check if user is the author of the post
        if post.author_id != user_id:
            raise AuthorizationException("You can only update your own posts")
        
        update_data = post_update.model_dump(exclude_unset=True)
        updated_post = post.model_copy(update=update_data)
        return await self.post_repository.update(post_id, updated_post)
    
    async def delete_post(self, post_id: int, user_id: int) -> bool:
        post = await self.get_post(post_id)
        
        # Check if user is the author of the post
        if post.author_id != user_id:
            raise AuthorizationException("You can only delete your own posts")
        
        return await self.post_repository.delete(post_id)