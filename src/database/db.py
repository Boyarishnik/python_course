from sqlalchemy import create_engine, select, delete
from sqlalchemy.orm import sessionmaker
from .db_models import Base, User, InvestThing, Purchase, History
from os import environ
from dotenv import load_dotenv
from typing import Optional, List


load_dotenv()


class Database:
    CONNECT_URL = environ["CONNECT_URL"]
    
    def __init__(self, *args, **kwargs):
        self.engine = create_engine(self.CONNECT_URL)
        self.Session = sessionmaker(bind=self.engine)
        Base.metadata.create_all(self.engine)
    
    def __enter__(self):
        self.session = self.Session()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.session.close()
        
    def add_user(self, user: User):
        self.session.add(user)
        self.session.commit()
    
    def create_admin(self):
        try:
            self.add_user(
                User(
                    name="admin", 
                    second_name="admin", 
                    card_number="0000000000000000", 
                    password=environ.get("ADMIN_PASSWORD")
                )
            )
        except:
            ...
        
    def get_user_by_card(self, card_number) -> User:
        query = select(User).where(User.card_number == card_number)
        try:
            user = self.session.execute(query).one()[0]
            return user
        except:
            return None
        
    def get_user_by_id(self, user_id) -> User:
        query = select(User).where(User.id == user_id)
        try:
            user = self.session.execute(query).one()[0]
            return user
        except:
            return None
    
    def add_thing(self, thing: InvestThing):
        try:
            self.session.add(thing)
            self.session.flush()
            
            history = History(
                item_id=thing.id,
                price_history=[int(thing.price)]
            )
            self.session.add(history)
            
            self.session.commit()
        
        except Exception as e:
            self.session.rollback()
            print(f"Error adding thing: {e}")
            raise
        
    def get_thing(self, id) -> InvestThing:
        query = select(InvestThing).where(InvestThing.id == id)
        try:
            thing = self.session.execute(query).one()[0]
            return thing
        except:
            return None
        
    def get_5_thing(self, id) -> InvestThing:
        query = select(InvestThing).where(InvestThing.id >= id).limit(5)
        things = self.session.execute(query).all()
        return things
        
    def update_thing(self, thing: InvestThing) -> bool:
        try:
            # Находим существующую запись
            existing_thing = self.session.query(InvestThing).filter(InvestThing.id == thing.id).first()
            if not existing_thing:
                return False
            
            # Обновляем все поля
            existing_thing.name = thing.name
            existing_thing.price = thing.price
            existing_thing.description = thing.description
            
            # Всегда обновляем историю цен
            # Ищем существующую историю
            history = self.session.query(History).filter(History.item_id == thing.id).first()
            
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
            
            self.session.commit()
            return True
            
        except Exception as e:
            self.session.rollback()
            print(f"Error updating thing: {e}")
            raise
        
    def update_user(self, user_id: int, name=None, second_name=None, patronymic=..., password=None):
        try:
            # Находим существующую запись
            existing_user = self.session.query(User).filter(User.id == user_id).first()
            if not existing_user:
                return False
            
            # Обновляем поля
            if name is not None:
                existing_user.name = name
            if second_name is not None:
                existing_user.price = second_name
            if password is not None:
                existing_user.password = password
            if patronymic != "__":
                existing_user.patronymic = patronymic
            
            self.session.commit()
            return True
            
        except Exception as e:
            self.session.rollback()
            print(f"Error updating thing: {e}")
            raise
        
    def delete_user(self, user_id: int):
        query = delete(User).where(User.id == user_id)
        self.session.execute(query)
        self.session.commit()
        
    def get_all_users(self):
        return self.session.execute(select(User)).all()
    
    def delete_thing(self, thing_id: int):
        query = delete(InvestThing).where(InvestThing.id == thing_id)
        self.session.execute(query)
        self.session.commit()
        
    def add_purchase(self, user_id, item_id):
        item_price = self.get_thing(item_id).price
        purchase = Purchase(user_id=user_id, item_id=item_id, price=item_price)
        self.session.add(purchase)
        self.session.commit()
        
    def get_user_items(self, user_id):
        query = select(Purchase, InvestThing)\
            .join(InvestThing, Purchase.item_id == InvestThing.id)\
            .where(Purchase.user_id == user_id)\
            .order_by(Purchase.id)
        return self.session.execute(query).all()
    
    def update_price(self, item_id: int, new_price: float) -> bool:
        try:
            thing = self.session.get(InvestThing, item_id)
            if not thing:
                raise Exception()
            
            thing.price = new_price
            
            history = self.session.query(History).filter(History.item_id == item_id).first()
            if history:
                new_history = list(history.price_history) + [int(new_price)]
                history.price_history = new_history
            else:
                self.session.add(History(item_id=item_id, price_history=[int(new_price)]))
            
            self.session.commit()
            return True
            
        except Exception as e:
            self.session.rollback()
            raise
        
    def get_price_history(self, item_id: int) -> Optional[List[int]]:
        try:
            history = self.session.query(History).filter(History.item_id == item_id).first()
            if history:
                return history.price_history
            return None
        except Exception as e:
            print(f"Error getting price history: {e}")
            return None