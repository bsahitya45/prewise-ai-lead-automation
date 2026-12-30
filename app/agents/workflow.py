
import logging
from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.agents.extractor import (
    ExtractorError,
    extract_lead_information,
)
from app.agents.router import (
    RoutingAction,
    RoutingDecision,
    route_lead,
)
from app.agents.scorer import score_lead
from app.db.crud import (
    add_lead_activity,
    create_lead,
    get_lead_by_idempotency_key,
    record_follow_up,
    update_lead_extraction,
    update_lead_score,
    update_lead_status,
)
from app.db.models import LeadDB
from app.models.lead import (
    LeadExtraction,
    LeadInput,
    LeadScore,
    LeadStatus,
)

logger = logging.getLogger(__name__)


class WorkflowError(RuntimeError):
    """Raised when lead processing cannot be completed."""


@dataclass
class WorkflowResult:
    """Contains the outcome of processing one lead."""

    lead: LeadDB
    extraction: LeadExtraction | None
    score: LeadScore | None
    routing: RoutingDecision | None
    duplicate: bool = False


# Allowed lead-status transitions.
VALID_TRANSITIONS = {
    LeadStatus.NEW: {
        LeadStatus.QUALIFYING,
        LeadStatus.OPTED_OUT,
    },
    LeadStatus.QUALIFYING: {
        LeadStatus.SCORED,
        LeadStatus.HANDED_OVER,
        LeadStatus.OPTED_OUT,
    },
    LeadStatus.SCORED: {
        LeadStatus.FOLLOW_UP_SENT,
        LeadStatus.HANDED_OVER,
        LeadStatus.CLOSED,
        LeadStatus.OPTED_OUT,
    },
    LeadStatus.FOLLOW_UP_SENT: {
        LeadStatus.HANDED_OVER,
        LeadStatus.CLOSED,
        LeadStatus.OPTED_OUT,
    },
    LeadStatus.HANDED_OVER: {
        LeadStatus.CLOSED,
        LeadStatus.OPTED_OUT,
    },
    LeadStatus.CLOSED: set(),
    LeadStatus.OPTED_OUT: set(),
}


def transition_lead_status(
    db: Session,
    lead: LeadDB,
    new_status: LeadStatus,
) -> LeadDB:
    """Validate and perform a lead-status transition."""

    try:
        current_status = LeadStatus(lead.status)
    except ValueError:
        raise WorkflowError(
            f"Unknown current lead status: {lead.status}"
        ) from None

    if new_status not in VALID_TRANSITIONS[current_status]:
        raise WorkflowError(
            f"Invalid status transition: "
            f"{current_status.value} -> {new_status.value}"
        )

    updated_lead = update_lead_status(
        db,
        lead.id,
        new_status,
    )

    if updated_lead is None:
        raise WorkflowError(
            "Lead not found during status transition."
        )

    add_lead_activity(
        db,
        lead.id,
        "status_change",
        f"Status changed from {current_status.value} "
        f"to {new_status.value}.",
    )

    return updated_lead


def _record_activity(
    db: Session,
    lead_id: int,
    activity_type: str,
    description: str,
) -> None:
    """Record a workflow event."""

    add_lead_activity(
        db,
        lead_id,
        activity_type,
        description,
    )


def process_lead(
    db: Session,
    lead_input: LeadInput,
) -> WorkflowResult:
    """
    Process a lead through extraction, scoring and routing.

    Duplicate requests with an existing idempotency key
    are not processed again.
    """

    if not isinstance(lead_input, LeadInput):
        raise TypeError(
            "lead_input must be a LeadInput instance."
        )

    # Check for duplicate requests.
    if lead_input.idempotency_key:
        existing_lead = get_lead_by_idempotency_key(
            db,
            lead_input.idempotency_key,
        )

        if existing_lead is not None:
            logger.info("Duplicate lead request ignored.")

            return WorkflowResult(
                lead=existing_lead,
                extraction=None,
                score=None,
                routing=None,
                duplicate=True,
            )

    # Step 1: Save incoming lead.
    lead = create_lead(db, lead_input)

    # Step 2: New -> Qualifying.
    lead = transition_lead_status(
        db,
        lead,
        LeadStatus.QUALIFYING,
    )

    _record_activity(
        db,
        lead.id,
        "lead_received",
        f"Lead received from {lead_input.source.value}.",
    )

    try:
        # Step 3: Extract information using Gemini.
        extraction = extract_lead_information(
            lead_input.message
        )

        # Use channel contact identifier if extraction missed it.
        contact = lead_input.contact_identifier

        if contact and not extraction.email and "@" in contact:
            extraction.email = contact

        if extraction.email or extraction.phone:
            extraction.missing_critical_fields = [
                field
                for field in extraction.missing_critical_fields
                if field != "contact"
            ]

            extraction.clarifying_questions = [
                question
                for question in extraction.clarifying_questions
                if "best email address or phone" not in question.lower()
            ]

        updated_lead = update_lead_extraction(
            db,
            lead.id,
            extraction,
        )

        if updated_lead is None:
            raise WorkflowError(
                "Lead disappeared during extraction update."
            )

        # Record missing information.
        if extraction.clarifying_questions:
            _record_activity(
                db,
                lead.id,
                "clarification_required",
                "Clarification required: "
                + " ".join(extraction.clarifying_questions),
            )

        # Step 4: Score the lead.
        score_result = score_lead(
            extraction,
            lead_input.message,
        )

        updated_lead = update_lead_score(
            db,
            lead.id,
            score_result,
        )

        if updated_lead is None:
            raise WorkflowError(
                "Lead disappeared during score update."
            )

        # Step 5: Qualifying -> Scored.
        lead = transition_lead_status(
            db,
            updated_lead,
            LeadStatus.SCORED,
        )

        # Step 6: Determine routing action.
        routing = route_lead(
            score_result,
            lead_input.message,
        )

        # Handle opt-out requests.
        if routing.action == RoutingAction.NO_ACTION:
            lead = transition_lead_status(
                db,
                lead,
                LeadStatus.OPTED_OUT,
            )

        # Route human-review cases to Handed Over.
        elif routing.action == RoutingAction.HUMAN_REVIEW:
            lead = transition_lead_status(
                db,
                lead,
                LeadStatus.HANDED_OVER,
            )

        # Record routing decision.
        _record_activity(
            db,
            lead.id,
            "routing_decision",
            f"Action: {routing.action.value}. "
            f"Reason: {routing.reason}",
        )

        logger.info(
            "Lead %s processed. Temperature: %s. Action: %s.",
            lead.id,
            score_result.lead_temperature.value,
            routing.action.value,
        )

        return WorkflowResult(
            lead=lead,
            extraction=extraction,
            score=score_result,
            routing=routing,
            duplicate=False,
        )

    
    except ExtractorError:
        logger.exception(
            "Lead %s extraction failed.",
            lead.id,
        )

        try:
            db.rollback()
            _record_activity(
                db,
                lead.id,
                "processing_error",
                "AI extraction failed. "
                "Lead requires retry or manual review.",
            )
        except Exception:
            db.rollback()
            logger.exception(
                "Could not record extraction failure for lead %s.",
                lead.id,
            )

        raise WorkflowError(
            "Lead extraction failed. "
            "The lead remains saved for recovery."
        ) from None

    except WorkflowError:
        raise

    except Exception as exc:
        logger.exception(
            "Unexpected workflow failure for lead %s.",
            lead.id,
        )

        db.rollback()

        try:
            _record_activity(
                db,
                lead.id,
                "processing_error",
                "Unexpected processing failure. "
                "Lead requires recovery or manual review.",
            )
        except Exception:
            db.rollback()
            logger.exception(
                "Could not record workflow failure for lead %s.",
                lead.id,
            )

        raise WorkflowError(
            "An unexpected error occurred while processing "
            "the lead. Check the application logs."
        ) from exc
