from app.services.profanity_checker_service import ProfanityCheckerService

class ProfanityCheckerController:

    def __init__(self, profanity_checker_service: ProfanityCheckerService | None = None):
        self.profanity_checker_service = profanity_checker_service or ProfanityCheckerService()

    async def check_profanity(self, text: str):
        result = await self.profanity_checker_service.check_profanity(text)
        return result