from typing import Optional
from datetime import timedelta
from passlib.context import CryptContext
from infrastructure.security.jwt_handler import jwt_handler

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

# Delegate to jwt_handler
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    return jwt_handler.create_access_token(data, expires_delta)

def decode_access_token(token: str):
    try:
        return jwt_handler.decode_access_token(token)
    except Exception:
        return None