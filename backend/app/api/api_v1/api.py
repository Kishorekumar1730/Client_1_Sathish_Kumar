from fastapi import APIRouter

from app.api.api_v1.endpoints import (
    agent,
    auth,
    categories,
    enquiries,
    health,
    loans,
    recommendations,
    schemes,
    tracking,
)

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(health.router, prefix="/health", tags=["health"])
api_router.include_router(categories.router, prefix="/categories", tags=["categories"])
api_router.include_router(schemes.router, prefix="/schemes", tags=["schemes"])
api_router.include_router(loans.router, prefix="/loans", tags=["loans"])
api_router.include_router(recommendations.router, prefix="/recommendations", tags=["recommendations"])
api_router.include_router(enquiries.router, prefix="/enquiries", tags=["enquiries"])
api_router.include_router(agent.router, prefix="/agent", tags=["agent"])
api_router.include_router(tracking.router, prefix="/tracking", tags=["tracking"])
