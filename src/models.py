from pydantic import BaseModel, Field
from typing import Optional
from database.db_models import User, InvestThing
from abc import ABC, abstractmethod


class IntoOrm(ABC):
    
    @abstractmethod
    def into_orm(self):
        """Returning object of mapped sqlalchemy class"""
        pass
        

class UserModel(BaseModel, IntoOrm):
    card_number: str
    name: str
    password: str
    second_name: str
    patronymic: Optional[str] = None
    
    def into_orm(self) -> User:
        return User(
            card_number=self.card_number,
            password=self.password,
            name=self.name,
            second_name=self.second_name,
            patronymic=self.patronymic
        )
    
    
class InvestModel(BaseModel, IntoOrm):
    name: str
    price: float
    description: Optional[str]
    
    def into_orm(self) -> InvestThing:
        return InvestThing(
            name=self.name,
            price=self.price,
            description=self.description
        )
        
class UserUpdateModel(BaseModel):
    name: Optional[str] = Field(None, min_length=2, description="Имя пользователя")
    password: Optional[str] = Field(None, min_length=8, description="Пароль (мин. 8 символов)")
    patronymic: Optional[str] = Field("__", min_length=2, description="Отчество")
    second_name: Optional[str] = Field(None, min_length=2, description="Фамилия")