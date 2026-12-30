
import pytest

from app.agents.router import route_lead, RoutingAction
from app.models.lead import LeadScore, LeadTemperature


def make_score(temperature, human_review=False):
    return LeadScore(
        score=85 if temperature == LeadTemperature.HOT else (
            55 if temperature == LeadTemperature.WARM else 25
        ),
        lead_temperature=temperature,
        reason="Test lead",
        confidence=0.9,
        signals=[],
        human_review=human_review,
    )


def test_hot_lead_routes_to_consultation():
    score = make_score(LeadTemperature.HOT)

    result = route_lead(score, "I need an AI chatbot.")

    assert result.action == RoutingAction.BOOK_CONSULTATION
    assert result.requires_human is False


def test_warm_lead_routes_to_follow_up():
    score = make_score(LeadTemperature.WARM)

    result = route_lead(score, "I am interested in your service.")

    assert result.action == RoutingAction.SEND_FOLLOW_UP
    assert result.requires_human is False


def test_cold_lead_routes_to_nurture():
    score = make_score(LeadTemperature.COLD)

    result = route_lead(score, "Just exploring options.")

    assert result.action == RoutingAction.NURTURE


def test_low_confidence_lead_routes_to_human():
    score = make_score(LeadTemperature.HOT, human_review=True)

    result = route_lead(score, "I need your service.")

    assert result.action == RoutingAction.HUMAN_REVIEW
    assert result.requires_human is True


@pytest.mark.parametrize(
    "message",
    [
        "Stop contacting me.",
        "Please unsubscribe me.",
        "Do not contact me again.",
        "I want to opt out.",
    ],
)
def test_opt_out_prevents_automated_action(message):
    score = make_score(LeadTemperature.HOT)

    result = route_lead(score, message)

    assert result.action == RoutingAction.NO_ACTION
    assert result.requires_human is False


def test_invalid_score_type_raises_error():
    with pytest.raises(TypeError):
        route_lead("HOT", "Test message")


def test_invalid_message_type_raises_error():
    score = make_score(LeadTemperature.HOT)

    with pytest.raises(TypeError):
        route_lead(score, None)
