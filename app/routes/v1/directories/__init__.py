from fastapi import APIRouter

from app.controllers.directories.directory_controller import DirectoryController
from app.schemas.directory_schema import DirectoryRequest

router = APIRouter()
directory_controller = DirectoryController()


@router.post("/directories")
async def get_directories(request: DirectoryRequest):
    return await directory_controller.get_directories(request.input)