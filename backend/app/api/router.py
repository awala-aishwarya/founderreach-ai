from fastapi import APIRouter

from app.api.routes import auth
from app.api.routes import startups
from app.api.routes import founders
from app.api.routes import profile
from app.api.routes import matching


api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(startups.router)
api_router.include_router(founders.router)
api_router.include_router(profile.router)
api_router.include_router(matching.router)