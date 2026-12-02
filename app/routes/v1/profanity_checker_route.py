from fastapi import APIRouter
from app.controllers.profanity_checker_controller import ProfanityCheckerController

router = APIRouter()
profanity_checker_controller = ProfanityCheckerController()

@router.post("/profanity-check")
async def check_profanity(text: str):
    return await profanity_checker_controller.check_profanity(text)