from fastapi import APIRouter, Depends, Form, Response
from fastapi.responses import JSONResponse
from models import InvestModel
from crypt import TokenData
from database.db import Database


router = APIRouter(tags=["Invests"], prefix="/invest")

@router.post("/")
async def add_invest(token: TokenData = Depends(TokenData), data: InvestModel = Form(...)):
    async with Database() as db:
        user = await db.get_user_by_card(token.card_number)
        if user.is_admin():
            await db.add_thing(data.into_orm())
            return Response(content="Succesfully added")
        else:
            return Response(content="Not enough rights", status_code=403)
        
@router.get("/five")
async def get_5(start_id: int):
    async with Database() as db:
        try:
            things = await db.get_5_thing(start_id)
            thing_data = []
            for thing in things:
                thing_obj = thing
                thing_data.append(thing_obj.to_dict())
            return JSONResponse(thing_data)
        except Exception as e:
            return Response(status_code=500, content=str(e))
        
@router.get("/{thing_id}")
async def get_invest(thing_id: int):
    async with Database() as db:
        try:
            thing = await db.get_thing(thing_id)
            return JSONResponse(thing.to_dict())
        except Exception as e:
            return Response(status_code=500, content=str(e))
                
@router.put("/price")
async def change_price(invest_id: int, price: float, token: TokenData = Depends(TokenData)):
    async with Database() as db:
        try:
            user = await db.get_user_by_card(token.card_number)
            if user.is_admin():
                await db.update_price(invest_id, price)
                return JSONResponse(db.get_price_history(invest_id))
        except Exception as e:
            return Response(str(e), status_code=500)
        
@router.put("/{thing_id}")
async def update_invest(
    thing_id: int, 
    token: TokenData = Depends(TokenData), 
    data: InvestModel = Form(...)
):
    async with Database() as db:
        user = await db.get_user_by_card(token.card_number)
        if not user.is_admin():
            return Response(content="Not enough rights", status_code=403)
        
        try:
            updated_thing = data.into_orm()
            updated_thing.id = thing_id
            
            # Выполняем обновление в базе данных
            await db.update_thing(updated_thing)
            
            return Response(content="Successfully updated")
            
        except Exception as e:
            # Если запись не найдена
            if "not found" in str(e).lower():
                return Response(content="Investment not found", status_code=404)
            return Response(status_code=500, content=str(e))
        
@router.delete("/{invest_id}")
async def delete_user_for_user(invest_id: int, token: TokenData = Depends(TokenData)):
    async with Database() as db:
        try:
            user = await db.get_user_by_card(token.card_number)
            if user.is_admin():
                await db.delete_thing(invest_id)
                return Response("Success")
            return Response("Not enough rights", status_code=403)
        except Exception as e:
            return Response(str(e), status_code=500)

@router.get("/{item_id}/history")
async def get_item_price_history(item_id: int):
    async with Database() as db:
        result = await db.get_price_history(item_id)
        
        if result is None:
            return Response(
                status_code=404, 
                content=f"Инвестиционный объект с ID {item_id} не найден"
            )
        
        return JSONResponse(result)
    