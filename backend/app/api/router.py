from fastapi import APIRouter

from app.api.routes import (
    auth,
    startups,
    founders,
    profile,
    matching,
    email_verification,
    outreach,
    pipeline,
)


api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(startups.router)
api_router.include_router(founders.router)
api_router.include_router(profile.router)
api_router.include_router(matching.router)
api_router.include_router(email_verification.router)
api_router.include_router(outreach.router)
api_router.include_router(pipeline.router)