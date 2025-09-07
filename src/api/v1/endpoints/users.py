from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from api.dependencies import get_db, get_current_active_user
from domain.models.user import User, UserCreate, UserUpdate
from infrastructure.repositories.user_repository_impl import UserRepository
from application.use_cases.user_use_cases import UserUseCases
from core.exceptions import NotFoundException, DuplicateEntryException

router = APIRouter()

def get_user_usecases(db: AsyncSession = Depends(get_db)):
    user_repository = UserRepository(db)
    return UserUseCases(user_repository)

@router.get("/users", response_model=list[User])
async def read_users(
    skip: int = 0,
    limit: int = 100,
    use_cases: UserUseCases = Depends(get_user_usecases),
    current_user: User = Depends(get_current_active_user)
):
    return await use_cases.get_users(skip=skip, limit=limit)

@router.get("/users/{user_id}", response_model=User)
async def read_user(
    user_id: int,
    use_cases: UserUseCases = Depends(get_user_usecases),
    current_user: User = Depends(get_current_active_user)
):
    try:
        return await use_cases.get_user(user_id)
    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.post("/users", response_model=User, status_code=status.HTTP_201_CREATED)
async def create_user(
    user: UserCreate,
    use_cases: UserUseCases = Depends(get_user_usecases)
):
    try:
        return await use_cases.create_user(user)
    except DuplicateEntryException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.put("/users/{user_id}", response_model=User)
async def update_user(
    user_id: int,
    user: UserUpdate,
    use_cases: UserUseCases = Depends(get_user_usecases),
    current_user: User = Depends(get_current_active_user)
):
    try:
        return await use_cases.update_user(user_id, user)
    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.delete("/users/{user_id}")
async def delete_user(
    user_id: int,
    use_cases: UserUseCases = Depends(get_user_usecases),
    current_user: User = Depends(get_current_active_user)
):
    try:
        success = await use_cases.delete_user(user_id)
        if success:
            return {"message": "User deleted successfully"}
    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))