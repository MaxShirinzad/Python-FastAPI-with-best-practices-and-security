from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import timedelta

from api.dependencies import get_db, get_current_active_user
from domain.models.user import User, UserCreate
from schemas.token import Token  # تغییر این خط
from infrastructure.repositories.user_repository_impl import UserRepository
from application.use_cases.user_use_cases import UserUseCases
from core.security import verify_password
from infrastructure.security.jwt_handler import jwt_handler
from core.config import settings
from core.exceptions import AuthenticationException, DuplicateEntryException

router = APIRouter()

def get_user_usecases(db: AsyncSession = Depends(get_db)):
    user_repository = UserRepository(db)
    return UserUseCases(user_repository)

@router.post("/register", response_model=User)
async def register(
    user_data: UserCreate,
    use_cases: UserUseCases = Depends(get_user_usecases)
):
    """Register a new user"""
    try:
        return await use_cases.create_user(user_data)
    except DuplicateEntryException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    use_cases: UserUseCases = Depends(get_user_usecases)
):
    """Login user and return access token"""
    # Get user by email
    user_repository = use_cases.user_repository
    user = await user_repository.get_by_email(form_data.username)
    
    if not user or not verify_password(form_data.password, user.password):
        raise AuthenticationException("Incorrect email or password")
    
    if not user.is_active:
        raise AuthenticationException("Inactive user")
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = jwt_handler.create_access_token(
        data={"sub": str(user.id)},
        expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me", response_model=User)
async def read_users_me(
    current_user: User = Depends(get_current_active_user)
):
    """Get current user information"""
    return current_user