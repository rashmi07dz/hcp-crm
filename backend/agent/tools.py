from langchain_core.tools import tool
from sqlalchemy.orm import Session
from database import SessionLocal
import models
import json

def get_db_session():
    return SessionLocal()

@tool
def log_interaction(hcp_name: str, notes: str, hcp_id: int = 1, drug_discussed: str = "", interaction_type: str = "Visit", interaction_date: str = "", rep_name: str = "", outcome: str = "", follow_up_date: str = "") -> str:
    """Tool 1 - Log a new HCP interaction into the database. Use when user wants to record a new meeting, visit, or call with an HCP."""
    db = get_db_session()
    try:
        interaction = models.Interaction(hcp_id=int(hcp_id), hcp_name=hcp_name, rep_name=rep_name, interaction_date=interaction_date, interaction_type=interaction_type, drug_discussed=drug_discussed, notes=notes, outcome=outcome, follow_up_date=follow_up_date, source="chat")
        db.add(interaction)
        db.commit()
        db.refresh(interaction)
        return json.dumps({"status": "success", "message": f"Interaction logged for {hcp_name}", "interaction_id": interaction.id})
    except Exception as e:
        db.rollback()
        return json.dumps({"status": "error", "message": str(e)})
    finally:
        db.close()

@tool
def edit_interaction(interaction_id: int, hcp_name: str = "", notes: str = "", drug_discussed: str = "", outcome: str = "", follow_up_date: str = "", follow_up_notes: str = "") -> str:
    """Tool 2 - Edit or update an existing logged HCP interaction by its ID."""
    db = get_db_session()
    try:
        interaction = db.query(models.Interaction).filter(models.Interaction.id == interaction_id).first()
        if not interaction:
            return json.dumps({"status": "error", "message": f"Interaction ID {interaction_id} not found"})
        if hcp_name: interaction.hcp_name = hcp_name
        if notes: interaction.notes = notes
        if drug_discussed: interaction.drug_discussed = drug_discussed
        if outcome: interaction.outcome = outcome
        if follow_up_date: interaction.follow_up_date = follow_up_date
        if follow_up_notes: interaction.follow_up_notes = follow_up_notes
        db.commit()
        return json.dumps({"status": "success", "message": f"Interaction {interaction_id} updated"})
    except Exception as e:
        db.rollback()
        return json.dumps({"status": "error", "message": str(e)})
    finally:
        db.close()

@tool
def get_hcp_history(hcp_id: int) -> str:
    """Tool 3 - Retrieve full interaction history for a specific HCP by their ID."""
    db = get_db_session()
    try:
        interactions = db.query(models.Interaction).filter(models.Interaction.hcp_id == hcp_id).order_by(models.Interaction.created_at.desc()).all()
        if not interactions:
            return json.dumps({"status": "success", "message": f"No interactions found for HCP ID {hcp_id}", "interactions": []})
        result = [{"id": i.id, "hcp_name": i.hcp_name, "interaction_date": i.interaction_date, "drug_discussed": i.drug_discussed, "notes": i.notes, "sentiment": i.sentiment, "outcome": i.outcome} for i in interactions]
        return json.dumps({"status": "success", "hcp_id": hcp_id, "total": len(result), "interactions": result})
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)})
    finally:
        db.close()

@tool
def schedule_followup(interaction_id: int, hcp_name: str, follow_up_date: str, notes: str = "") -> str:
    """Tool 4 - Schedule a follow-up task for an HCP after an interaction."""
    db = get_db_session()
    try:
        followup = models.FollowUp(interaction_id=interaction_id, hcp_name=hcp_name, follow_up_date=follow_up_date, notes=notes, status="pending")
        db.add(followup)
        interaction = db.query(models.Interaction).filter(models.Interaction.id == interaction_id).first()
        if interaction:
            interaction.follow_up_date = follow_up_date
            interaction.follow_up_notes = notes
        db.commit()
        return json.dumps({"status": "success", "message": f"Follow-up scheduled for {hcp_name} on {follow_up_date}"})
    except Exception as e:
        db.rollback()
        return json.dumps({"status": "error", "message": str(e)})
    finally:
        db.close()

@tool
def analyze_hcp_sentiment(hcp_id: int) -> str:
    """Tool 5 - Analyze overall sentiment and engagement score for an HCP based on interaction history."""
    db = get_db_session()
    try:
        interactions = db.query(models.Interaction).filter(models.Interaction.hcp_id == hcp_id).order_by(models.Interaction.created_at.desc()).limit(10).all()
        if not interactions:
            return json.dumps({"status": "success", "message": f"No interactions for HCP ID {hcp_id}"})
        counts = {"positive": 0, "neutral": 0, "negative": 0}
        for i in interactions:
            s = (i.sentiment or "neutral").lower()
            if s in counts: counts[s] += 1
        total = len(interactions)
        score = round((counts["positive"] * 1.0 + counts["neutral"] * 0.5) / total * 100)
        level = "Highly Engaged" if score >= 70 else "Moderately Engaged" if score >= 40 else "Low Engagement"
        return json.dumps({"status": "success", "hcp_id": hcp_id, "hcp_name": interactions[0].hcp_name, "total_analyzed": total, "sentiment_breakdown": counts, "engagement_score": score, "engagement_level": level})
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)})
    finally:
        db.close()

ALL_TOOLS = [log_interaction, edit_interaction, get_hcp_history, schedule_followup, analyze_hcp_sentiment]
