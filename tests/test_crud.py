
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.database import Base
from app.db.crud import (
    create_lead,
    get_lead,
    get_lead_by_idempotency_key,
    update_lead_extraction,
    update_lead_score,
    update_lead_status,
    add_lead_activity,
    get_lead_activities,
)
from app.models.lead import (
    LeadInput,
    LeadSource,
    LeadExtraction,
    LeadScore,
    LeadTemperature,
    LeadStatus,
)


@pytest.fixture
def db():
    """Create a separate temporary database for each test."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
    )

    Base.metadata.create_all(bind=engine)

    TestingSession = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )

    session = TestingSession()

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_create_and_retrieve_lead(db):
    lead_input = LeadInput(
        source=LeadSource.WEBSITE,
        message="We need an AI chatbot for our business.",
        idempotency_key="website-test-001",
    )

    lead = create_lead(db, lead_input)

    assert lead.id is not None
    assert lead.source == "WEBSITE"
    assert lead.original_message == lead_input.message

    retrieved = get_lead(db, lead.id)
    assert retrieved is not None
    assert retrieved.id == lead.id


def test_duplicate_idempotency_key(db):
    first_input = LeadInput(
        source=LeadSource.WEBSITE,
        message="We need a website.",
        idempotency_key="duplicate-test-001",
    )

    second_input = LeadInput(
        source=LeadSource.INSTAGRAM,
        message="We need an AI solution.",
        idempotency_key="duplicate-test-001",
    )

    first_lead = create_lead(db, first_input)
    second_lead = create_lead(db, second_input)

    assert first_lead.id == second_lead.id

    retrieved = get_lead_by_idempotency_key(
        db,
        "duplicate-test-001",
    )

    assert retrieved is not None
    assert retrieved.id == first_lead.id


def test_update_extraction_and_score(db):
    lead = create_lead(
        db,
        LeadInput(
            source=LeadSource.WEBSITE,
            message="We need an AI chatbot. Budget is 50000.",
            idempotency_key="update-test-001",
        ),
    )

    extraction = LeadExtraction(
        name="Rahul",
        email="rahul@example.com",
        company="ABC Technologies",
        location="Hyderabad",
        service_required="AI chatbot",
        budget="50000",
        timeline="Within one month",
        is_decision_maker=True,
        extraction_confidence=0.95,
    )

    updated_lead = update_lead_extraction(
        db,
        lead.id,
        extraction,
    )

    assert updated_lead.name == "Rahul"
    assert updated_lead.service_required == "AI chatbot"

    score = LeadScore(
        score=90,
        lead_temperature=LeadTemperature.HOT,
        reason="Clear requirement, budget and short timeline.",
        confidence=0.95,
        signals=["Clear requirement", "Defined budget"],
        human_review=False,
    )

    scored_lead = update_lead_score(db, lead.id, score)

    assert scored_lead.score == 90
    assert scored_lead.lead_temperature == "HOT"


def test_status_and_activity_history(db):
    lead = create_lead(
        db,
        LeadInput(
            source=LeadSource.INSTAGRAM,
            message="Interested in AI automation.",
            idempotency_key="activity-test-001",
        ),
    )

    updated_lead = update_lead_status(
        db,
        lead.id,
        LeadStatus.QUALIFYING,
    )

    assert updated_lead.status == "Qualifying"

    activity = add_lead_activity(
        db,
        lead.id,
        "status_update",
        "Lead moved to Qualifying.",
    )

    assert activity.id is not None

    activities = get_lead_activities(db, lead.id)

    assert len(activities) == 1
    assert activities[0].description == "Lead moved to Qualifying."
