from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime


class GroupCreateRequest(BaseModel):
    name: str
    created_at: datetime = Field(default_factory=datetime.now)

class GroupUpdateRequest(BaseModel):
    name: str


class GroupSchema(BaseModel):
    id: int
    name: str
    created_at: datetime = Field(default_factory=datetime.now)
    
    model_config = ConfigDict(from_attributes=True)
    
