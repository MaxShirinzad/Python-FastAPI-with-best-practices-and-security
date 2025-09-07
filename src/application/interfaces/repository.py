from abc import ABC, abstractmethod
from typing import Generic, TypeVar, List, Optional
from pydantic import BaseModel

T = TypeVar('T', bound=BaseModel)
K = TypeVar('K')

class IRepository(ABC, Generic[T, K]):
    
    @abstractmethod
    async def get_by_id(self, id: K) -> Optional[T]:
        pass
    
    @abstractmethod
    async def get_all(self, skip: int = 0, limit: int = 100) -> List[T]:
        pass
    
    @abstractmethod
    async def create(self, entity: T) -> T:
        pass
    
    @abstractmethod
    async def update(self, id: K, entity: T) -> Optional[T]:
        pass
    
    @abstractmethod
    async def delete(self, id: K) -> bool:
        pass