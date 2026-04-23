from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from agent.graph import run_agent
import models, schemas
from typing import List

router = APIRouter()

@router.post("/chat")
def chat_with_agent(payload: schemas.ChatMessage):
    result = run_agent(user_message=payload.message, thread_id=payload.thread_id)
    return {"reply": result["response"], "tools_used": result["tools_used"], "source": "agent"}

@router.post("/form", response_model=schemas.InteractionResponse)
def log_interaction_form(payload: schemas.InteractionCreate, db: Session = Depends(get_db)):
    interaction = models.Interaction(**payload.dict())
    db.add(interaction)
    db.commit()
    db.refresh(interaction)
    return interaction

@router.get("/", response_model=List[schemas.InteractionResponse])
def get_all_interactions(db: Session = Depends(get_db)):
    return db.query(models.Interaction).order_by(models.Interaction.created_at.desc()).limit(100).all()

@router.get("/hcp/{hcp_id}", response_model=List[schemas.InteractionResponse])
def get_hcp_interactions(hcp_id: int, db: Session = Depends(get_db)):
    return db.query(models.Interaction).filter(models.Interaction.hcp_id == hcp_id).order_by(models.Interaction.created_at.desc()).all()

@router.put("/{interaction_id}", response_model=schemas.InteractionResponse)
def update_interaction(interaction_id: int, payload: schemas.InteractionUpdate, db: Session = Depends(get_db)):
    interaction = db.query(models.Interaction).filter(models.Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    for key, value in payload.dict(exclude_unset=True).items():
        setattr(interaction, key, value)
    db.commit()
    db.refresh(interaction)
    return interaction

@router.delete("/{interaction_id}")
def delete_interaction(interaction_id: int, db: Session = Depends(get_db)):
    interaction = db.query(models.Interaction).filter(models.Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    db.delete(interaction)
    db.commit()
    return {"message": f"Interaction {interaction_id} deleted"}
