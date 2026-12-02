from app.services.llm_service import LLMService

class DirectoryController:

    def __init__(self, llm_service: LLMService | None = None):
        self.llm_service = llm_service or LLMService()

    async def get_directories(self, prompt: str):
        response = await self.llm_service.get_llm_response(prompt)

        return {
            "directories": response
        }
