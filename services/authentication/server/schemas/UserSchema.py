from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict
from server.enums.RoleEnum import Role

#TODO think about models in DB and then start work on schemas
class UserCreateRequest(BaseModel):
    name: Optional[str] = None
    surname: Optional[str] = None
    username: str
    password: str
    phone_number: str
    email: str
    group_id: Optional[int] = None
    

class UserSchema(BaseModel):
    name: Optional[str] = None
    surname: Optional[str] = None
    username: str
    hashed_password: str
    phone_number: str
    email: str
    role: Role = Role.user
    group_id: Optional[int] = None
    image_s3_path: Optional[str] = None
    is_blocked: bool = False
    created_at: datetime = Field(default_factory=datetime.now)
    modified_at: datetime = Field(default_factory=datetime.now)
    
    model_config = ConfigDict(from_attributes=True)

class UserUpdateRequest(BaseModel):
    name: Optional[str] = None
    surname: Optional[str] = None
    username: Optional[str] = None
    phone_number: Optional[str] = None
    email: Optional[str] = None
    #TODO later think about how image_s3_path could be changed

class UserRequest(BaseModel):
    username: Optional[str]
    email: Optional[str]
    phone_number: Optional[str]
    password: str
