
from typing import List, Optional
from pydantic import BaseModel


class Citation(BaseModel):
    text: str
    url: Optional[str] = None
    section: Optional[str] = None


class AgentAnswer(BaseModel):
    answer: str
    citations: List[Citation]
