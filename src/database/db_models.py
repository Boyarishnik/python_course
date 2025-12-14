from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, validates
from sqlalchemy import ForeignKey, String, ARRAY, Integer
from typing import List


class Base(DeclarativeBase):
    ...
    

class Validators:
    def validate_not_empty(self, key, value):
        if not value:
            raise ValueError(f"{key} must not be empty.")
        return value

    def validate_length(self, key, value, min_length):
        if len(value) < min_length:
            raise ValueError(f"{key} must be at least {min_length} characters long.")
        return value
    

class InvestThing(Base, Validators):
    __tablename__ = "invest_items"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(nullable=False)
    price: Mapped[float] = mapped_column(nullable=False)
    description: Mapped[str] = mapped_column(nullable=True)
    
    @validates('name')
    def validate_name(self, key, value):
        self.validate_not_empty(key, value)
        self.validate_length(key, value, 2)
        return value
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "price": self.price,
            "description": self.description
        }
    
    
class User(Base, Validators):
    __tablename__ = "users"
    CardType = String(16)
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    card_number: Mapped[str] = mapped_column(String(16), nullable=False, unique=True)
    password: Mapped[str] = mapped_column(nullable=False)
    name: Mapped[str] = mapped_column(nullable=False)
    second_name: Mapped[str] = mapped_column(nullable=False)
    patronymic: Mapped[str] = mapped_column(nullable=True)
    
    @validates("card_number")
    def validate_card(self, key, value):
        if not value.isdigit():
            raise ValueError(f"{key} must not be empty.")
        return value
    
    @validates("password")
    def validate_password(self, key, value):
        self.validate_not_empty(key, value)
        self.validate_length(key, value, 8)
        return value
    
    @validates('name', 'second_name')
    def validate_name(self, key, value):
        self.validate_not_empty(key, value)
        self.validate_length(key, value, 2)
        return value
    
    @validates('patronymic')
    def validate_patronymic(self, key, value):
        if value is not None:
            self.validate_length(key, value, 2)
        return value
    
    def is_admin(self):
        return self.card_number == "0" * 16
    
    def to_dict(self):
        return {
            "id": self.id,
            "card_number": self.card_number,
            "name": self.name,
            "second_name": self.second_name,
            "patronymic": self.patronymic,
            "password": self.password
        }
    
    
class Purchase(Base):
    __tablename__ = "purchases"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    item_id: Mapped[int] = mapped_column(ForeignKey("invest_items.id"), nullable=False)
    price: Mapped[float] = mapped_column(nullable=False)
    
class History(Base):
    __tablename__ = "history"
    
    # item_id - это и primary key, и foreign key
    item_id: Mapped[int] = mapped_column(
        ForeignKey("invest_items.id"), 
        primary_key=True,  # это первичный ключ
        nullable=False
    )
    
    price_history: Mapped[List[int]] = mapped_column(
        ARRAY(Integer), 
        default=list, 
        nullable=False
    )