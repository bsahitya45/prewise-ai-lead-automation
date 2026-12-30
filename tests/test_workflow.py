from app.db.database import Base, engine, SessionLocal
from app.models.lead import LeadInput, LeadSource
from app.agents.workflow import process_lead


def test_process_lead(monkeypatch):
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    def fake_extract(message):
        from app.models.lead import LeadExtraction
        return LeadExtraction(
            name="Rahul",
            email="rahul@example.com",
            service_required="AI chatbot development",
            budget="₹50,000",
            timeline="Within 30 days",
            is_decision_maker=True,
            extraction_confidence=0.95,
            missing_critical_fields=[],
            clarifying_questions=[]
        )

    monkeypatch.setattr(
        "app.agents.workflow.extract_lead_information",
        fake_extract
    )

    lead_input = LeadInput(
        source=LeadSource.WEBSITE,
        message="I need an AI chatbot for my business. Budget ₹50,000. I want it within 30 days.",
        contact_identifier="rahul@example.com",
        idempotency_key=None
    )

    try:
        result = process_lead(db, lead_input)

        assert result.lead is not None
        assert result.extraction is not None
        assert result.score is not None
        assert result.routing is not None
        assert result.lead.status == "Scored"
    finally:
        db.close()