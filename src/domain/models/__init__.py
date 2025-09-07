# src/domain/models/__init__.py
from .user import User, UserCreate, UserUpdate, UserInDB
from .post import Post, PostCreate, PostUpdate, PostInDB

__all__ = [
    "User", "UserCreate", "UserUpdate", "UserInDB",
    "Post", "PostCreate", "PostUpdate", "PostInDB"
]