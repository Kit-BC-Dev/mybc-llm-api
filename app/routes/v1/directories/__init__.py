from fastapi import APIRouter


from app.controllers.directories.directory_controller import DirectoryController

router = APIRouter()
directory_controller = DirectoryController()


@router.post("/directories")
async def get_directories(prompt: str):
    return await directory_controller.get_directories(prompt)