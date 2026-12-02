from fastapi import APIRouter

from app.routes.v1.directories import router as directories_router
from app.routes.v1.profanity_checker_route import router as profanity_checker_router
router = APIRouter()

router.include_router(
    directories_router,
    prefix="/v1",
    tags=["directories"]
)
router.include_router(
    profanity_checker_router,
    prefix="/v1",
    tags=["profanity_checker"]
)