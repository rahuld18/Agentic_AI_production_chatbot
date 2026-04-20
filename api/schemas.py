from pydantic import BaseModel, Field
from typing import List, Optional

class ChatRequest(BaseModel):
    user_id: str = Field(..., description="Unique ID for the user session")
    message: str = Field(..., description="User's question or message")

class ChatResponse(BaseModel):
    response: str
    needs_human: bool
    status: str
    tokens_used: Optional[int] = None
    cost: Optional[float] = None

class FeedbackRequest(BaseModel):
    user_id: str
    message_id: str
    rating: int = Field(..., ge=1, le=5, description="Rating from 1 to 5")
    comment: Optional[str] = None
