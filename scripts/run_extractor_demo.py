
from app.agents.extractor import _apply_critical_field_rules
from app.models.lead import LeadExtraction


def test_email_is_sufficient_contact():
    extraction = LeadExtraction(
        name="Rahul",
        email="rahul@example.com",
        phone=None,
        service_required="AI chatbot",
        extraction_confidence=0.95,
    )

    result = _apply_critical_field_rules(extraction)

    assert result.missing_critical_fields == []
    assert result.clarifying_questions == []


def test_phone_is_sufficient_contact():
    extraction = LeadExtraction(
        name="Rahul",
        email=None,
        phone="9876543210",
        service_required="AI chatbot",
        extraction_confidence=0.95,
    )

    result = _apply_critical_field_rules(extraction)

    assert result.missing_critical_fields == []
    assert result.clarifying_questions == []


def test_missing_both_contact_methods():
    extraction = LeadExtraction(
        name="Rahul",
        email=None,
        phone=None,
        service_required="AI chatbot",
        extraction_confidence=0.8,
    )

    result = _apply_critical_field_rules(extraction)

    assert result.missing_critical_fields == ["contact"]
    assert len(result.clarifying_questions) <= 2


def test_missing_name_and_service():
    extraction = LeadExtraction(
        name=None,
        email="rahul@example.com",
        phone=None,
        service_required=None,
        extraction_confidence=0.5,
    )

    result = _apply_critical_field_rules(extraction)

    assert result.missing_critical_fields == [
        "name",
        "service_required",
    ]
    assert len(result.clarifying_questions) == 2
