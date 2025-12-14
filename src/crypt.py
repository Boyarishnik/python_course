from jwt import encode, decode
from os import environ
from datetime import datetime, timezone, timedelta
from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


class TokenData:
    __slots__ = ("card_number", "expire")
    
    @classmethod
    def create_token(cls, card_number):
        return encode(
            {
                "card_number": card_number,
                "expire": (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
            }, 
            key=cls.get_key(), 
            algorithm=cls.get_algo()
        )
    
    @staticmethod
    def get_key():
        return environ.get("JWT_ENCODE_KEY")
    
    @staticmethod
    def get_algo():
        return environ.get("JWT_ENCODE_ALGO")

    def __init__(self, jwt_token: str = Depends(oauth2_scheme)):
        print(jwt_token)
        data = decode(jwt_token, self.get_key(), self.get_algo())
        print(data)
        for i, j in data.items():
            setattr(self, i, j)
