from pydantic import BaseModel
from fastapi import APIRouter, Form, HTTPException
from fastapi.responses import JSONResponse
from database.db import Database
from crypt import TokenData


class LoginForm(BaseModel):
    card_number: str
    password: str
    

router = APIRouter(tags=["Login"])

@router.post("/login")
async def login(data: LoginForm = Form(...)):
    async with Database() as db:
        user = await db.get_user_by_card(data.card_number)
        if not user:
            raise HTTPException(status_code=400, detail="User not found")
        
        if user.password != data.password:
            raise HTTPException(status_code=400, detail="Wrong password")
        
        token = TokenData.create_token(data.card_number)
        
        # FastAPI автоматически конвертирует dict в JSON
        return JSONResponse({"access_token": token, "token_type": "bearer"})