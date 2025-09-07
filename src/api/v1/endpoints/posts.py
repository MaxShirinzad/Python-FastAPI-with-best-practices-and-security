from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from api.dependencies import get_db, get_current_active_user
from domain.models.user import User  # اضافه کردن این import
from domain.models.post import Post, PostCreate, PostUpdate
from infrastructure.repositories.post_repository_impl import PostRepository
from application.use_cases.post_use_cases import PostUseCases
from core.exceptions import NotFoundException, AuthorizationException

router = APIRouter()

def get_post_usecases(db: AsyncSession = Depends(get_db)):
    post_repository = PostRepository(db)
    return PostUseCases(post_repository)

@router.get("/posts", response_model=list[Post])
async def read_posts(
    skip: int = 0,
    limit: int = 100,
    use_cases: PostUseCases = Depends(get_post_usecases)
):
    """Get all posts"""
    return await use_cases.get_posts(skip=skip, limit=limit)

@router.get("/posts/{post_id}", response_model=Post)
async def read_post(
    post_id: int,
    use_cases: PostUseCases = Depends(get_post_usecases)
):
    """Get a specific post by ID"""
    try:
        return await use_cases.get_post(post_id)
    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.post("/posts", response_model=Post, status_code=status.HTTP_201_CREATED)
async def create_post(
    post: PostCreate,
    use_cases: PostUseCases = Depends(get_post_usecases),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new post"""
    return await use_cases.create_post(post, current_user.id)

@router.put("/posts/{post_id}", response_model=Post)
async def update_post(
    post_id: int,
    post: PostUpdate,
    use_cases: PostUseCases = Depends(get_post_usecases),
    current_user: User = Depends(get_current_active_user)
):
    """Update a post"""
    try:
        return await use_cases.update_post(post_id, post, current_user.id)
    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except AuthorizationException as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))

@router.delete("/posts/{post_id}")
async def delete_post(
    post_id: int,
    use_cases: PostUseCases = Depends(get_post_usecases),
    current_user: User = Depends(get_current_active_user)
):
    """Delete a post"""
    try:
        success = await use_cases.delete_post(post_id, current_user.id)
        if success:
            return {"message": "Post deleted successfully"}
    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except AuthorizationException as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))