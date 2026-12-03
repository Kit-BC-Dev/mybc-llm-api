from pydantic import BaseModel


class DirectoryRequest(BaseModel):
    input: str