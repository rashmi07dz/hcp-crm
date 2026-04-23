from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class InteractionCreate(BaseModel):
    hcp_id: Optional[int] = 1
    hcp_name: str
    rep_name: Optional[str] = None
    interaction_date: Optional[str] = None
    interaction_type: Optional[str] = "Visit"
    drug_discussed: Optional[str] = None
    notes: Optional[str] = None
    outcome: Optional[str] = None
    follow_up_date: Optional[str] = None
    source: Optional[str] = "form"

class InteractionUpdate(BaseModel):
    hcp_name: Optional[str] = None
    rep_name: Optional[str] = None
    interaction_date: Optional[str] = None
    interaction_type: Optional[str] = None
    drug_discussed: Optional[str] = None
    notes: Optional[str] = None
    outcome: Optional[str] = None
    follow_up_date: Optional[str] = None
    follow_up_notes: Optional[str] = None

class InteractionResponse(BaseModel):
    id: int
    hcp_id: Optional[int]
    hcp_name: str
    rep_name: Optional[str]
    interaction_date: Optional[str]
    interaction_type: Optional[str]
    drug_discussed: Optional[str]
    notes: Optional[str]
    summary: Optional[str]
    sentiment: Optional[str]
    follow_up_date: Optional[str]
    follow_up_notes: Optional[str]
    outcome: Optional[str]
    source: Optional[str]
    created_at: Optional[datetime]

    class Config:
        from_attributes = True

class ChatMessage(BaseModel):
    message: str
    thread_id: Optional[str] = "default"
    hcp_id: Optional[int] = 1
