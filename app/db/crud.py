
import logging
from typing import NoReturn, TypeVar
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.db.models import LeadActivityDB, LeadDB
from app.models.lead import (
    LeadExtraction,
    LeadInput,
    LeadScore,
    LeadStatus,
)

logger = logging.getLogger(__name__)

ModelT = TypeVar("ModelT")

MAX_FOLLOW_UPS = 3


class DatabaseOperationError(RuntimeError):
    """Safe error raised when a database operation fails."""


def _raise_database_error(db: Session, operation: str) -> NoReturn:
    logger.exception("Database operation failed: %s", operation)

    try:
        db.rollback()
    except SQLAlchemyError:
        logger.exception("Database rollback failed after: %s", operation)

    raise DatabaseOperationError(
        f"Database operation failed: {operation}"
    ) from None


def _commit_and_refresh(
    db: Session,
    instance: ModelT,
    operation: str,
) -> ModelT:
    try:
        db.commit()
        db.refresh(instance)
        return instance
    except SQLAlchemyError:
        _raise_database_error(db, operation)


def _is_idempotency_conflict(error: IntegrityError) -> bool:
    original_error = error.orig

    diagnostic = getattr(original_error, "diag", None)
    constraint_name = getattr(diagnostic, "constraint_name", None)

    if constraint_name:
        return constraint_name == "uq_leads_idempotency_key"

    error_message = str(original_error).lower()

    return (
        "unique constraint failed: leads.idempotency_key" in error_message
        or "uq_leads_idempotency_key" in error_message
    )


def get_lead_by_idempotency_key(
    db: Session,
    key: str,
) -> LeadDB | None:
    try:
        statement = select(LeadDB).where(
            LeadDB.idempotency_key == key
        )
        return db.scalar(statement)
    except SQLAlchemyError:
        _raise_database_error(db, "retrieve lead by idempotency key")


def create_lead(
    db: Session,
    lead_input: LeadInput,
) -> LeadDB:
    key = lead_input.idempotency_key

    if key is not None:
        existing_lead = get_lead_by_idempotency_key(db, key)

        if existing_lead is not None:
            return existing_lead

    lead = LeadDB(
        source=lead_input.source.value,
        original_message=lead_input.message,
        contact_identifier=lead_input.contact_identifier,
        idempotency_key=key,
    )

    try:
        db.add(lead)
        db.commit()
        db.refresh(lead)
        return lead

    except IntegrityError as error:
        db.rollback()

        if key is not None and _is_idempotency_conflict(error):
            existing_lead = get_lead_by_idempotency_key(db, key)

            if existing_lead is not None:
                logger.info("Duplicate lead request detected.")
                return existing_lead

        logger.exception("Lead creation failed due to an integrity error.")
        raise DatabaseOperationError(
            "Lead creation failed because of a database constraint."
        ) from None

    except SQLAlchemyError:
        _raise_database_error(db, "create lead")


def get_lead(
    db: Session,
    lead_id: int,
) -> LeadDB | None:
    try:
        return db.get(LeadDB, lead_id)
    except SQLAlchemyError:
        _raise_database_error(db, "retrieve lead")


def update_lead_extraction(
    db: Session,
    lead_id: int,
    extraction: LeadExtraction,
) -> LeadDB | None:
    lead = get_lead(db, lead_id)

    if lead is None:
        return None

    try:
        lead.name = extraction.name
        lead.email = (
            str(extraction.email)
            if extraction.email is not None
            else None
        )
        lead.phone = extraction.phone
        lead.company = extraction.company
        lead.location = extraction.location
        lead.service_required = extraction.service_required
        lead.budget = extraction.budget
        lead.timeline = extraction.timeline
        lead.is_decision_maker = extraction.is_decision_maker
        lead.extraction_confidence = extraction.extraction_confidence
        lead.missing_critical_fields = extraction.missing_critical_fields
        lead.clarifying_questions = extraction.clarifying_questions

        return _commit_and_refresh(
            db,
            lead,
            "update lead extraction",
        )

    except SQLAlchemyError:
        _raise_database_error(db, "update lead extraction")


def update_lead_score(
    db: Session,
    lead_id: int,
    score_result: LeadScore,
) -> LeadDB | None:
    lead = get_lead(db, lead_id)

    if lead is None:
        return None

    try:
        lead.score = score_result.score
        lead.lead_temperature = score_result.lead_temperature.value
        lead.reason = score_result.reason
        lead.confidence = score_result.confidence
        lead.signals = score_result.signals
        lead.human_review = score_result.human_review

        return _commit_and_refresh(
            db,
            lead,
            "update lead score",
        )

    except SQLAlchemyError:
        _raise_database_error(db, "update lead score")


def update_lead_status(
    db: Session,
    lead_id: int,
    new_status: LeadStatus,
) -> LeadDB | None:
    lead = get_lead(db, lead_id)

    if lead is None:
        return None

    try:
        lead.status = new_status.value

        return _commit_and_refresh(
            db,
            lead,
            "update lead status",
        )

    except SQLAlchemyError:
        _raise_database_error(db, "update lead status")


def record_follow_up(
    db: Session,
    lead_id: int,
) -> LeadDB:
    """
    Record one follow-up, enforcing the maximum of three.

    Only eligible leads can receive follow-ups.
    """

    try:
        lead = db.execute(
            select(LeadDB)
            .where(LeadDB.id == lead_id)
            .with_for_update()
        ).scalar_one_or_none()

        if lead is None:
            raise DatabaseOperationError("Lead not found.")

        if lead.status in (
            LeadStatus.OPTED_OUT.value,
            LeadStatus.CLOSED.value,
            LeadStatus.HANDED_OVER.value,
        ):
            raise DatabaseOperationError(
                "Follow-up is not allowed for this lead status."
            )

        if lead.follow_up_count >= MAX_FOLLOW_UPS:
            raise DatabaseOperationError(
                "Maximum follow-up limit reached."
            )

        if lead.status not in (
            LeadStatus.SCORED.value,
            LeadStatus.FOLLOW_UP_SENT.value,
        ):
            raise DatabaseOperationError(
                "Lead is not eligible for a follow-up."
            )

        lead.follow_up_count += 1
        lead.last_follow_up_at = datetime.now(timezone.utc)
        lead.status = LeadStatus.FOLLOW_UP_SENT.value

        activity = LeadActivityDB(
            lead_id=lead_id,
            activity_type="follow_up_sent",
            description=(
                f"Follow-up {lead.follow_up_count} of "
                f"{MAX_FOLLOW_UPS} recorded."
            ),
        )

        db.add(activity)
        db.commit()
        db.refresh(lead)

        return lead

    except DatabaseOperationError:
        db.rollback()
        raise

    except SQLAlchemyError:
        _raise_database_error(db, "record follow-up")


def add_lead_activity(
    db: Session,
    lead_id: int,
    activity_type: str,
    description: str,
) -> LeadActivityDB:
    activity = LeadActivityDB(
        lead_id=lead_id,
        activity_type=activity_type,
        description=description,
    )

    try:
        db.add(activity)
        return _commit_and_refresh(
            db,
            activity,
            "add lead activity",
        )

    except SQLAlchemyError:
        _raise_database_error(db, "add lead activity")


def get_lead_activities(
    db: Session,
    lead_id: int,
) -> list[LeadActivityDB]:
    try:
        statement = (
            select(LeadActivityDB)
            .where(LeadActivityDB.lead_id == lead_id)
            .order_by(
                LeadActivityDB.created_at,
                LeadActivityDB.id,
            )
        )

        return list(db.scalars(statement).all())

    except SQLAlchemyError:
        _raise_database_error(db, "retrieve lead activities")
