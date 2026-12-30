
import pytest

from app.db.database import Base, engine, SessionLocal
from app.db.models import LeadDB
from app.db.crud import record_follow_up, DatabaseOperationError
from app.models.lead import LeadStatus


@pytest.fixture
def db():
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()

    yield session

    session.close()


def create_test_lead(db, status="Scored"):
    lead = LeadDB(
        source="WEBSITE",
        original_message="I need an AI chatbot.",
        contact_identifier="test@example.com",
        status=status,
        follow_up_count=0,
    )

    db.add(lead)
    db.commit()
    db.refresh(lead)

    return lead


def test_first_follow_up(db):
    lead = create_test_lead(db)

    updated = record_follow_up(db, lead.id)

    assert updated.follow_up_count == 1
    assert updated.status == LeadStatus.FOLLOW_UP_SENT.value
    assert updated.last_follow_up_at is not None


def test_three_follow_ups_allowed(db):
    lead = create_test_lead(db)

    for expected_count in range(1, 4):
        updated = record_follow_up(db, lead.id)
        assert updated.follow_up_count == expected_count


def test_fourth_follow_up_rejected(db):
    lead = create_test_lead(db)

    for _ in range(3):
        record_follow_up(db, lead.id)

    with pytest.raises(DatabaseOperationError):
        record_follow_up(db, lead.id)


def test_opted_out_lead_cannot_receive_follow_up(db):
    lead = create_test_lead(
        db,
        status=LeadStatus.OPTED_OUT.value,
    )

    with pytest.raises(DatabaseOperationError):
        record_follow_up(db, lead.id)


def test_closed_lead_cannot_receive_follow_up(db):
    lead = create_test_lead(
        db,
        status=LeadStatus.CLOSED.value,
    )

    with pytest.raises(DatabaseOperationError):
        record_follow_up(db, lead.id)


def test_follow_up_activity_is_recorded(db):
    lead = create_test_lead(db)

    record_follow_up(db, lead.id)

    activities = lead.activities

    db.refresh(lead)

    assert any(
        activity.activity_type == "follow_up_sent"
        for activity in lead.activities
    )
