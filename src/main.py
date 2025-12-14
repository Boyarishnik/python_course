from handlers import users, auth, invests, purchase
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
import uvicorn
from dotenv import load_dotenv
from database.db import Database


load_dotenv()

api = FastAPI()
api.include_router(users.router)
api.include_router(auth.router)
api.include_router(invests.router)
api.include_router(purchase.router)
api.mount("/", StaticFiles(directory="templates"), name="templates")

with Database() as db:
    db.create_admin()

if __name__ == "__main__":
    uvicorn.run(api, host="0.0.0.0", port=80)
    