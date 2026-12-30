
from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, EmailStr, Field, field_validator


class LeadTemperature(str, Enum):
    """Temperature indicating a lead's urgency or conversion likelihood."""

    HOT = "HOT"
    WARM = "WARM"
    COLD = "COLD"


class LeadStatus(str, Enum):
    """Current stage of a lead in the automation workflow."""

    NEW = "New"
    QUALIFYING = "Qualifying"
    SCORED = "Scored"
    FOLLOW_UP_SENT = "Follow-up Sent"
    HANDED_OVER = "Handed Over"
    CLOSED = "Closed"
    OPTED_OUT = "Opted-out"


class LeadSource(str, Enum):
    """Channel where the lead originated."""

    WEBSITE = "WEBSITE"
    INSTAGRAM = "INSTAGRAM"


class LeadExtraction(BaseModel):
    """Information extracted from a lead, without qualification scoring."""

    name: str | None = Field(
        default=None,
        description="Lead's full name."
    )

    email: EmailStr | None = Field(
        default=None,
        description="Lead's email address."
    )

    phone: str | None = Field(
        default=None,
        description="Lead's phone number."
    )

    company: str | None = Field(
        default=None,
        description="Lead's company or organization."
    )

    location: str | None = Field(
        default=None,
        description="Lead's geographic location."
    )

    service_required: str | None = Field(
        default=None,
        description="Product or service the lead is interested in."
    )

    budget: str | None = Field(
        default=None,
        description="Stated or estimated budget, including currency or range."
    )

    timeline: str | None = Field(
        default=None,
        description="When the lead expects to decide or begin."
    )

    is_decision_maker: bool | None = Field(
        default=None,
        description="Whether the lead has purchasing decision authority."
    )

    extraction_confidence: float = Field(
        ge=0,
        le=1,
        description="Confidence in the extracted information, from 0 to 1."
    )

    missing_critical_fields: list[str] = Field(
        default_factory=list,
        description="Critical lead details that are not yet known."
    )

    clarifying_questions: list[str] = Field(
        default_factory=list,
        description="Questions to ask to fill information gaps."
    )


class LeadScore(BaseModel):
    """Qualification assessment produced separately from lead extraction."""

    score: int = Field(
        ge=0,
        le=100,
        description="Lead score from 0 to 100."
    )

    lead_temperature: LeadTemperature = Field(
        description="Lead urgency or likelihood of conversion."
    )

    reason: str = Field(
        description="Explanation supporting the score and temperature."
    )

    confidence: float = Field(
        ge=0,
        le=1,
        description="Confidence in this qualification assessment, from 0 to 1."
    )

    signals: list[str] = Field(
        default_factory=list,
        description="Evidence or indicators used in the assessment."
    )

    human_review: bool = Field(
        default=False,
        description="Whether mandatory human intervention is required."
    )

    clarification_required: bool = Field(
        default=False,
        description="Whether more information should be requested from the lead."
    )


class LeadInput(BaseModel):
    """Original lead enquiry and its submission metadata."""

    source: LeadSource = Field(
        description="Channel through which the lead was received."
    )

    message: str = Field(
        min_length=1,
        description="Original lead enquiry; must contain non-whitespace text."
    )

    contact_identifier: str | None = Field(
        default=None,
        description="Optional email, phone number, or platform user ID for the lead."
    )

    received_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Time the enquiry was received; defaults to current UTC time."
    )

    idempotency_key: str | None = Field(
        default=None,
        description="Optional key for recognizing repeated submissions."
    )

    @field_validator("message")
    @classmethod
    def message_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("message must contain non-whitespace text")
        return value

    @field_validator("received_at")
    @classmethod
    def received_at_must_be_timezone_aware(
        cls,
        value: datetime
    ) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError(
                "received_at must be a timezone-aware datetime"
            )
        return value
