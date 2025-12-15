from handlers import users, auth, invests, purchase
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
import uvicorn
from dotenv import load_dotenv
from database.db import Database
import asyncio


async def create_app():
    """Создание и настройка приложения"""
    load_dotenv()
    
    api = FastAPI()
    
    # Подключаем роутеры
    api.include_router(users.router)
    api.include_router(auth.router)
    api.include_router(invests.router)
    api.include_router(purchase.router)
    
    # Подключаем статические файлы
    api.mount("/", StaticFiles(directory="templates"), name="templates")
    
    # Создаем администратора
    async with Database() as db:
        await db.create_admin()
    
    return api


app = asyncio.run(create_app())

config = uvicorn.Config(
    app,
    host="0.0.0.0",
    port=80,
    log_level="info",
    loop="asyncio"
)
server = uvicorn.Server(config)

if __name__ == "__main__":
    asyncio.run(server.serve())