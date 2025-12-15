from fastapi import APIRouter, Depends, Response
from fastapi.responses import JSONResponse
from crypt import TokenData
from database.db import Database


router = APIRouter(tags=["purchases"], prefix="/purchase")


@router.post("/")
async def buy_thing(item_id: int, token: TokenData = Depends(TokenData)):
    async with Database() as db:
        try:
            user = await db.get_user_by_card(token.card_number)
            await db.add_purchase(user.id, item_id)
            return Response("Successfully added")
        except Exception as e:
            return Response(str(e), status_code=500)
        
@router.get("/")
async def get_user_things(token: TokenData = Depends(TokenData)):
    async with Database() as db:
        try:
            user = await db.get_user_by_card(token.card_number)
            res = []
            ls = await db.get_user_items(user.id)
            for i, j in ls:
                print(i.price, j.price)
                j.price = i.price
                res.append(j.to_dict())
            return JSONResponse(res)
        except Exception as e:
            return Response(str(e), status_code=500)
        