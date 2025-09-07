from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from core.config import settings
from core.exceptions import AuthenticationException

class JWTHandler:
    def __init__(self):
        self.secret_key = settings.SECRET_KEY
        self.algorithm = settings.ALGORITHM
        self.access_token_expire_minutes = settings.ACCESS_TOKEN_EXPIRE_MINUTES

    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None) -> str:
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt

    def decode_access_token(self, token: str) -> dict:
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except JWTError:
            raise AuthenticationException("Could not validate credentials")

    def verify_token(self, token: str) -> bool:
        try:
            self.decode_access_token(token)
            return True
        except AuthenticationException:
            return False

    def get_user_id_from_token(self, token: str) -> int:
        payload = self.decode_access_token(token)
        user_id: str = payload.get("sub")
        if user_id is None:
            raise AuthenticationException("Invalid token: user ID not found")
        return int(user_id)

# Create global instance
jwt_handler = JWTHandler()