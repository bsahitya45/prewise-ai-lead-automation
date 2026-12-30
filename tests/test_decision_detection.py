
import pytest

from app.agents.scorer import _DECISION_YES_RE, _DECISION_NO_RE


@pytest.mark.parametrize(
    "message",
    [
        "I am the decision-maker.",
        "I'm the decision-maker.",
        "Yes, I am the decision-maker.",
        "I make the final decision.",
        "I have the final say.",
    ],
)
def test_positive_decision_detection(message):
    assert _DECISION_YES_RE.search(message)
    assert not _DECISION_NO_RE.search(message)


@pytest.mark.parametrize(
    "message",
    [
        "I am not the decision-maker.",
        "I'm not the decision-maker.",
        "I do not make the final decision.",
        "I don't make the final decision.",
        "I have not been the decision-maker.",
    ],
)
def test_negative_decision_detection(message):
    assert _DECISION_NO_RE.search(message)
    assert not _DECISION_YES_RE.search(message)
