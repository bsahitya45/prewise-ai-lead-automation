
from fastapi import APIRouter, Body, Depends, HTTPException, Response
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.crud import (
    DatabaseOperationError,
    get_lead,
    get_lead_activities,
    record_follow_up,
)
from app.models.lead import LeadInput, LeadStatus
from app.agents.workflow import (
    process_lead,
    transition_lead_status,
    WorkflowError,
)


router = APIRouter(prefix="/api", tags=["Leads"])


def serialize_lead(lead):
    """Convert a database lead into a JSON-friendly dictionary."""
    return {
        "id": lead.id,
        "source": lead.source,
        "name": lead.name,
        "email": lead.email,
        "phone": lead.phone,
        "company": lead.company,
        "location": lead.location,
        "service_required": lead.service_required,
        "budget": lead.budget,
        "timeline": lead.timeline,
        "is_decision_maker": lead.is_decision_maker,
        "extraction_confidence": lead.extraction_confidence,
        "missing_critical_fields": lead.missing_critical_fields,
        "clarifying_questions": lead.clarifying_questions,
        "score": lead.score,
        "lead_temperature": lead.lead_temperature,
        "reason": lead.reason,
        "confidence": lead.confidence,
        "signals": lead.signals,
        "human_review": lead.human_review,
        "status": lead.status,
        "follow_up_count": lead.follow_up_count,
        "created_at": lead.created_at,
        "updated_at": lead.updated_at,
    }


@router.post("/leads")
def create_and_process_lead(
    lead_input: LeadInput,
    response: Response,
    db: Session = Depends(get_db),
):
    """Accept an enquiry and run the lead qualification workflow."""
    try:
        result = process_lead(db, lead_input)

        response.status_code = 200 if result.duplicate else 201

        return {
            "success": True,
            "duplicate": result.duplicate,
            "lead": serialize_lead(result.lead),
            "routing": jsonable_encoder(result.routing),
        }

    except WorkflowError as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        ) from error

    except DatabaseOperationError as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        ) from error


@router.get("/leads/{lead_id}")
def retrieve_lead(
    lead_id: int,
    db: Session = Depends(get_db),
):
    """Retrieve a lead by its database ID."""
    lead = get_lead(db, lead_id)

    if lead is None:
        raise HTTPException(
            status_code=404,
            detail="Lead not found.",
        )

    return {
        "success": True,
        "lead": serialize_lead(lead),
    }


@router.get("/leads/{lead_id}/activities")
def retrieve_lead_activities(
    lead_id: int,
    db: Session = Depends(get_db),
):
    """Retrieve the audit/activity history for a lead."""
    lead = get_lead(db, lead_id)

    if lead is None:
        raise HTTPException(
            status_code=404,
            detail="Lead not found.",
        )

    activities = get_lead_activities(db, lead_id)

    return {
        "success": True,
        "lead_id": lead_id,
        "activities": jsonable_encoder(activities),
    }


@router.post("/leads/{lead_id}/follow-up")
def create_follow_up_record(
    lead_id: int,
    db: Session = Depends(get_db),
):
    """Record an eligible follow-up, respecting opt-out and follow-up limits."""
    try:
        lead = record_follow_up(db, lead_id)

        return {
            "success": True,
            "message": (
                "Follow-up recorded. This endpoint does not send "
                "an external email or message."
            ),
            "lead": serialize_lead(lead),
        }

    except DatabaseOperationError as error:
        message = str(error)
        status_code = 404 if "not found" in message.lower() else 400

        raise HTTPException(
            status_code=status_code,
            detail=message,
        ) from error


@router.post("/leads/{lead_id}/status")
def change_lead_status(
    lead_id: int,
    new_status: LeadStatus = Body(..., embed=True),
    db: Session = Depends(get_db),
):
    """Change a lead's status using workflow transition rules."""
    try:
        # Retrieve the actual database lead object.
        lead = get_lead(db, lead_id)

        if lead is None:
            raise HTTPException(
                status_code=404,
                detail="Lead not found.",
            )

        # Pass the lead object, not the integer ID.
        updated_lead = transition_lead_status(
            db,
            lead,
            new_status,
        )

        return {
            "success": True,
            "message": "Lead status updated successfully.",
            "lead": serialize_lead(updated_lead),
        }

    except WorkflowError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    except DatabaseOperationError as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        ) from error
