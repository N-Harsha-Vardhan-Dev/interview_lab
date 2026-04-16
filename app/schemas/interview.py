from pydantic import BaseModel
from typing import Optional

class CreateInterview(BaseModel):
    role: str
    experience: str
    difficulty: str
    duration: int