from abc import ABC, abstractmethod


class AbstractRepository(ABC):
    
    @abstractmethod
    async def create(self):
        pass
    
    @abstractmethod
    async def update(self):
        pass
    
    @abstractmethod
    async def read(self):
        pass
    
    @abstractmethod
    async def read_all(self):
        pass
    
    @abstractmethod
    async def delete(self):
        pass