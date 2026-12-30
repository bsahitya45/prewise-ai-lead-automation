
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
    false,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


def utc_now() -> datetime:
    """Return the current timezone-aware UTC datetime."""
    return datetime.now(timezone.utc)


class LeadDB(Base):
    """Persisted lead details, qualification results and workflow status."""

    __tablename__ = "leads"

    __table_args__ = (
        CheckConstraint(
            "source IN ('WEBSITE', 'INSTAGRAM')",
            name="ck_leads_source",
        ),
        CheckConstraint(
            "score IS NULL OR (score >= 0 AND score <= 100)",
            name="ck_leads_score_range",
        ),
        CheckConstraint(
            "extraction_confidence IS NULL OR "
            "(extraction_confidence >= 0 AND extraction_confidence <= 1)",
            name="ck_leads_extraction_confidence_range",
        ),
        CheckConstraint(
            "confidence IS NULL OR (confidence >= 0 AND confidence <= 1)",
            name="ck_leads_confidence_range",
        ),
        CheckConstraint(
            "lead_temperature IS NULL OR "
            "lead_temperature IN ('HOT', 'WARM', 'COLD')",
            name="ck_leads_temperature",
        ),
        CheckConstraint(
            "status IN ('New', 'Qualifying', 'Scored', "
            "'Follow-up Sent', 'Handed Over', 'Closed', 'Opted-out')",
            name="ck_leads_status",
        ),
        CheckConstraint(
            "follow_up_count >= 0 AND follow_up_count <= 3",
            name="ck_leads_follow_up_count",
        ),
        UniqueConstraint(
            "idempotency_key",
            name="uq_leads_idempotency_key",
        ),
        Index("ix_leads_source_status", "source", "status"),
    )

    # Primary key and lead source
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    source: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        index=True,
    )

    # Contact information
    name: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    email: Mapped[str | None] = mapped_column(
        String(320),
        nullable=True,
        index=True,
    )

    phone: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    company: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    location: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    contact_identifier: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    # Enquiry information
    service_required: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    budget: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    timeline: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    is_decision_maker: Mapped[bool | None] = mapped_column(
        Boolean,
        nullable=True,
    )

    original_message: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    # AI extraction information
    extraction_confidence: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    missing_critical_fields: Mapped[list[str]] = mapped_column(
        JSON,
        nullable=False,
        default=list,
    )

    clarifying_questions: Mapped[list[str]] = mapped_column(
        JSON,
        nullable=False,
        default=list,
    )

    # Lead qualification results
    score: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    lead_temperature: Mapped[str | None] = mapped_column(
        String(10),
        nullable=True,
    )

    reason: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    confidence: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    signals: Mapped[list[str]] = mapped_column(
        JSON,
        nullable=False,
        default=list,
    )

    human_review: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=false(),
    )

    # Workflow information
    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="New",
        server_default=text("'New'"),
        index=True,
    )

    owner: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    # Follow-up tracking
    follow_up_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        server_default=text("0"),
    )

    last_follow_up_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    idempotency_key: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=utc_now,
        index=True,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=utc_now,
        onupdate=utc_now,
    )

    # Lead activity relationship
    activities: Mapped[list["LeadActivityDB"]] = relationship(
        back_populates="lead",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class LeadActivityDB(Base):
    """Stores the history of actions and events performed on a lead."""

    __tablename__ = "lead_activities"

    __table_args__ = (
        Index(
            "ix_lead_activities_lead_created",
            "lead_id",
            "created_at",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    lead_id: Mapped[int] = mapped_column(
        ForeignKey("leads.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    activity_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=utc_now,
    )

    lead: Mapped["LeadDB"] = relationship(
        back_populates="activities",
    )
