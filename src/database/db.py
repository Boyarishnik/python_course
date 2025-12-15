from sqlalchemy import select, delete
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from .db_models import Base, User, InvestThing, Purchase, History
from os import environ
from dotenv import load_dotenv
from typing import Optional, List


load_dotenv()


class Database:
    CONNECT_URL = environ["CONNECT_URL"]
    
    def __init__(self, *args, **kwargs):
        self.engine = create_async_engine(self.CONNECT_URL)
        self.Session = sessionmaker(bind=self.engine, class_=AsyncSession)
    
    async def __aenter__(self):
        self.session = self.Session()
        await self.session.begin()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            await self.session.rollback()
        await self.session.close()
    
    async def add_user(self, user: User):
        try:
            self.session.add(user)
            await self.session.commit()
        except Exception as e:
            print(e)
            await self.session.rollback()
    
    async def create_admin(self):
        await self.add_user(
            User(
                name="admin", 
                second_name="admin", 
                card_number="0000000000000000", 
                password=environ.get("ADMIN_PASSWORD")
            )
        )
            
        
    async def get_user_by_card(self, card_number) -> User:
        query = select(User).where(User.card_number == card_number)
        try:
            result = await self.session.execute(query)
            user = result.scalar_one()
            return user
        except:
            return None
        
    async def get_user_by_id(self, user_id) -> User:
        query = select(User).where(User.id == user_id)
        try:
            result = await self.session.execute(query)
            user = result.scalar_one()
            return user
        except:
            return None
    
    async def add_thing(self, thing: InvestThing):
        try:
            self.session.add(thing)
            await self.session.flush()
            
            history = History(
                item_id=thing.id,
                price_history=[int(thing.price)]
            )
            self.session.add(history)
            
            await self.session.commit()
        
        except Exception as e:
            await self.session.rollback()
            print(f"Error adding thing: {e}")
            raise
        
    async def get_thing(self, id) -> InvestThing:
        query = select(InvestThing).where(InvestThing.id == id)
        try:
            result = await self.session.execute(query)
            thing = result.scalar_one()
            return thing
        except:
            return None
        
    async def get_5_thing(self, id) -> InvestThing:
        query = select(InvestThing).where(InvestThing.id >= id).limit(5)
        result = await self.session.execute(query)
        things = result.scalars().all()
        return things
        
    async def update_thing(self, thing: InvestThing) -> bool:
        try:
            # Находим существующую запись
            existing_thing = await self.session.get(InvestThing, thing.id)
            if not existing_thing:
                return False
            
            # Обновляем все поля
            existing_thing.name = thing.name
            existing_thing.price = thing.price
            existing_thing.description = thing.description
            
            # Всегда обновляем историю цен
            # Ищем существующую историю
            history_query = select(History).where(History.item_id == thing.id)
            history_result = await self.session.execute(history_query)
            history = history_result.scalar_one_or_none()
            
            if history:
                # Добавляем новую цену в историю (даже если не изменилась)
                history.price_history.append(int(thing.price))
            else:
                # Создаем новую запись истории
                history = History(
                    item_id=thing.id,
                    price_history=[int(thing.price)]
                )
                self.session.add(history)
            
            await self.session.commit()
            return True
            
        except Exception as e:
            await self.session.rollback()
            print(f"Error updating thing: {e}")
            raise
        
    async def update_user(self, user_id: int, name=None, second_name=None, patronymic=..., password=None):
        try:
            # Находим существующую запись
            existing_user = await self.session.get(User, user_id)
            if not existing_user:
                return False
            
            # Обновляем поля
            if name is not None:
                existing_user.name = name
            if second_name is not None:
                existing_user.second_name = second_name  # Исправлено с price на second_name
            if password is not None:
                existing_user.password = password
            if patronymic != "__":
                existing_user.patronymic = patronymic
            
            await self.session.commit()
            return True
            
        except Exception as e:
            await self.session.rollback()
            print(f"Error updating user: {e}")
            raise
        
    async def delete_user(self, user_id: int):
        query = delete(User).where(User.id == user_id)
        await self.session.execute(query)
        await self.session.commit()
        
    async def get_all_users(self):
        result = await self.session.execute(select(User))
        return result.scalars().all()
    
    async def delete_thing(self, thing_id: int):
        query = delete(InvestThing).where(InvestThing.id == thing_id)
        await self.session.execute(query)
        await self.session.commit()
        
    async def add_purchase(self, user_id, item_id):
        item = await self.get_thing(item_id)
        item_price = item.price
        purchase = Purchase(user_id=user_id, item_id=item_id, price=item_price)
        self.session.add(purchase)
        await self.session.commit()
        
    async def get_user_items(self, user_id):
        query = select(Purchase, InvestThing)\
            .join(InvestThing, Purchase.item_id == InvestThing.id)\
            .where(Purchase.user_id == user_id)\
            .order_by(Purchase.id)
        result = await self.session.execute(query)
        return result.all()
    
    async def update_price(self, item_id: int, new_price: float) -> bool:
        try:
            thing = await self.session.get(InvestThing, item_id)
            if not thing:
                raise Exception()
            
            thing.price = new_price
            
            history_query = select(History).where(History.item_id == item_id)
            history_result = await self.session.execute(history_query)
            history = history_result.scalar_one_or_none()
            
            if history:
                new_history = list(history.price_history) + [int(new_price)]
                history.price_history = new_history
            else:
                self.session.add(History(item_id=item_id, price_history=[int(new_price)]))
            
            await self.session.commit()
            return True
            
        except Exception as e:
            await self.session.rollback()
            raise
        
    async def get_price_history(self, item_id: int) -> Optional[List[int]]:
        try:
            history_query = select(History).where(History.item_id == item_id)
            history_result = await self.session.execute(history_query)
            history = history_result.scalar_one_or_none()
            
            if history:
                return history.price_history
            return None
        except Exception as e:
            print(f"Error getting price history: {e}")
            return None
    