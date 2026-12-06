from fastapi import APIRouter

from app.api.routes import auth
from app.api.routes import startups
from app.api.routes import founders


api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(startups.router)
api_router.include_router(founders.router)