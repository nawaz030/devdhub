from pydantic import BaseModel, ConfigDict
from typing import  Optional
from datetime import datetime

class ServiceOut(BaseModel):
    model_config = ConfigDict(from_attributes = True)
    id : int
    slug : str
    name : str
    description: Optional[str] = None
    icon : Optional[str] = None

class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes = True)
    id : int
    slug : str
    name : str
    service_id : int

class CommandBase(BaseModel):
    command : str 
    short_description : str
    explanation : str
    example : str
    tags : Optional[str] = None

class CommandOut(CommandBase):
    model_config = ConfigDict(from_attributes = True)
    id : int
    category_id : int
    created_at : datetime

class CommandWithContext(CommandOut):
    category_name:str
    service_name:str
    service_slug :str
    rank : Optional[float] = None

class FavoriteCreate(BaseModel):
    session_id: str
    command_id: int

class FavoriteOut(BaseModel):
    model_config = ConfigDict(from_attributes = True)
    id : int
    session_id : str
    command_id : int
    created_at:datetime

class FavoriteWithCommand(BaseModel):
    model_config = ConfigDict(from_attributes = True)
    id : int
    created_at : datetime
    command : CommandOut

class SearchQuery(BaseModel):
    q:str
    service_slug :Optional[str] = None
    limit :int=25
    