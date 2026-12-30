
import re
from enum import Enum
from dataclasses import dataclass

from app.models.lead import LeadScore, LeadTemperature


class RoutingAction(str, Enum):
    BOOK_CONSULTATION = "Book Consultation"
    SEND_FOLLOW_UP = "Send Follow-up"
    NURTURE = "Nurture"
    HUMAN_REVIEW = "Human Review"
    NO_ACTION = "No Action"


@dataclass
class RoutingDecision:
    action: RoutingAction
    reason: str
    requires_human: bool


# Recognise clear opt-out requests without matching
# unrelated uses of words such as "stop".
_OPT_OUT_PATTERNS = [
    r"\bstop\s+(?:messaging|contacting|texting|emailing)\s+me\b",
    r"\b(?:please\s+)?stop\b(?:\s+(?:all\s+)?(?:messages|emails|texts))?\s*[.!]?$",
    r"\bunsubscribe\b",
    r"\bopt[\s-]?out\b",
    r"\bremove\s+me\s+from\s+(?:your\s+)?(?:list|mailing\s+list)\b",
    r"\bdo\s+not\s+contact\s+me\b",
    r"\bdon't\s+contact\s+me\b",
    r"\bno\s+more\s+(?:messages|emails|texts|calls)\b",
    r"\bdo\s+not\s+send\s+(?:me\s+)?(?:messages|emails|texts)\b",
    r"\bi\s+no\s+longer\s+wish\s+to\s+be\s+contacted\b",
]

_OPT_OUT_RES = [
    re.compile(pattern, re.IGNORECASE)
    for pattern in _OPT_OUT_PATTERNS
]


def is_opt_out_request(message: str) -> bool:
    """Return True when a message contains a clear opt-out request."""

    if not isinstance(message, str):
        raise TypeError("message must be a string.")

    return any(
        pattern.search(message)
        for pattern in _OPT_OUT_RES
    )


def route_lead(
    lead_score: LeadScore,
    original_message: str,
) -> RoutingDecision:
    """
    Decide the next action based on score and safety flags.

    Priority:
    1. Opt-out requests.
    2. Human review.
    3. Hot, warm or cold routing.
    """

    if not isinstance(lead_score, LeadScore):
        raise TypeError(
            "lead_score must be a LeadScore instance."
        )

    if not isinstance(original_message, str):
        raise TypeError(
            "original_message must be a string."
        )

    # Opt-out always takes priority.
    if is_opt_out_request(original_message):
        return RoutingDecision(
            action=RoutingAction.NO_ACTION,
            reason="Lead requested no further contact.",
            requires_human=False,
        )

    # Safety and uncertainty take priority.
    if lead_score.human_review:
        return RoutingDecision(
            action=RoutingAction.HUMAN_REVIEW,
            reason="Lead requires human review before further action.",
            requires_human=True,
        )

    if lead_score.lead_temperature == LeadTemperature.HOT:
        return RoutingDecision(
            action=RoutingAction.BOOK_CONSULTATION,
            reason="Hot lead qualifies for a consultation booking invitation.",
            requires_human=False,
        )

    if lead_score.lead_temperature == LeadTemperature.WARM:
        return RoutingDecision(
            action=RoutingAction.SEND_FOLLOW_UP,
            reason="Warm lead qualifies for a personalised follow-up.",
            requires_human=False,
        )

    if lead_score.lead_temperature == LeadTemperature.COLD:
        return RoutingDecision(
            action=RoutingAction.NURTURE,
            reason="Cold lead should enter the nurture workflow.",
            requires_human=False,
        )

    return RoutingDecision(
        action=RoutingAction.HUMAN_REVIEW,
        reason="Lead temperature could not be recognised.",
        requires_human=True,
    )
