from database.db import Database
from models import UserModel, UserUpdateModel
from fastapi import APIRouter, Form, Response, Depends
from fastapi.responses import JSONResponse
from crypt import TokenData


router = APIRouter(tags=["User"])

@router.post("/user")
def create_user(user: UserModel = Form(...)):
    with Database() as db:
        try:
            db.add_user(user.into_orm())
            return Response(content="Succesfully added")
        except Exception as e:
            return Response(status_code=400, content=str(e))
        
@router.get("/user")
def get_user_info(user: TokenData = Depends(TokenData)):
    with Database() as db:
        try:
            user = db.get_user_by_card(user.card_number)
            return JSONResponse(user.to_dict())
        except Exception as e:
            return Response(status_code=500, content=str(e))
        
@router.patch("/user")
def update_user_info(token: TokenData = Depends(TokenData), data: UserUpdateModel = Form(...)):
    with Database() as db:
        try:
            user = db.get_user_by_card(token.card_number)
            if db.update_user(user.id, data.name, data.second_name, data.patronymic, data.password):
                return Response(content="Successfully updated")
            else:
                return Response(content="Wrong token, user not found", status_code=400)
        except Exception as e:
            return Response(content=str(e), status_code=500)
            
@router.patch("/user/{user_id}")
def admin_update_user_info(user_id: int, token: TokenData = Depends(TokenData), data: UserUpdateModel = Form(...)):
    with Database() as db:
        try:
            user = db.get_user_by_card(token.card_number)
            if not user.is_admin():
                return Response(content="Only for admins", status_code=403)
            if db.update_user(user_id, data.name, data.second_name, data.patronymic, data.password):
                return Response(content="Successfully updated")
            else:
                return Response(content="Wrong token, user not found", status_code=400)
        except Exception as e:
            return Response(content=str(e), status_code=500)

@router.delete("/user/{user_id}")
def delete_user_for_admin(user_id: int, token: TokenData = Depends(TokenData)):
    with Database() as db:
        try:
            user = db.get_user_by_card(token.card_number)
            if user.is_admin():
                db.delete_user(user_id)
                return Response("Successfully deleted")
            return Response("Not enough rights", status_code=403)
        except Exception as e:
            return Response(str(e), status_code=500)
        
@router.get("/user/{user_id}")
def delete_user_for_admin(user_id: int, token: TokenData = Depends(TokenData)):
    with Database() as db:
        try:
            user = db.get_user_by_card(token.card_number)
            if user.is_admin():
                user = db.get_user_by_id(user_id)
                return JSONResponse(user.to_dict())
            return Response("Not enough rights", status_code=403)
        except Exception as e:
            return Response(str(e), status_code=500)
        
@router.delete("/user")
def delete_user_for_user(token: TokenData = Depends(TokenData)):
    with Database() as db:
        try:
            user = db.get_user_by_card(token.card_number)
            db.delete_user(user.id)
            return Response("Successfully deleted")
        except Exception as e:
            return Response(str(e), status_code=500)

@router.get("/user/all")
def get_all_users(token: TokenData = Depends(TokenData)):
    with Database() as db:
        user = db.get_user_by_card(token.card_number)
        user_data = list()
        if user.is_admin():
            users = db.get_all_users()
            for user in users:
                user_obj = user[0]
                user_data.append(user_obj.to_dict())
            return JSONResponse(user_data)
        return Response("Not enough rights", status_code=403)
    # goida
    