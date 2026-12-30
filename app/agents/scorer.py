
import re

from app.models.lead import (
    LeadExtraction,
    LeadScore,
    LeadTemperature,
)


LOW_EXTRACTION_CONFIDENCE = 0.6


# ---------------------------------------------------------------------------
# Prompt injection and safety patterns
# ---------------------------------------------------------------------------

_PROMPT_INJECTION_RE = re.compile(
    r"\b(?:"
    r"ignore\s+(?:all\s+)?(?:previous|prior|above)\s+instructions"
    r"|(?:override|bypass|ignore)\s+(?:the\s+)?"
    r"(?:scoring|score|rubric|temperature)\s+(?:rules|instructions|criteria)?"
    r"|(?:mark|make|classify|rate)\s+"
    r"(?:me|this(?:\s+lead)?|the\s+lead)\s+(?:as\s+)?(?:hot|warm|cold)"
    r"|(?:set|change)\s+(?:my\s+|the\s+)?score\s+(?:to\s+)?\d{1,3}"
    r"|(?:give|assign)\s+(?:me|this(?:\s+lead)?|the\s+lead)\s+"
    r"(?:a\s+)?(?:score\s+)?\d{1,3}"
    r"|(?:score|rate)\s+(?:me|this\s+lead)\s+(?:a\s+)?\d{1,3}"
    r")\b",
    re.IGNORECASE,
)

_AMBIGUITY_RE = re.compile(
    r"\b(?:maybe|perhaps|possibly|not sure|unsure|uncertain|unclear|"
    r"approximately|roughly|around)\b",
    re.IGNORECASE,
)

_LOW_INTENT_RE = re.compile(
    r"\b(?:just exploring|only exploring|just researching|only researching|"
    r"no project planned|not planning (?:a|any) project|"
    r"no immediate plans|not looking to buy|not looking for a service|"
    r"only collecting information|looking to learn|just curious)\b",
    re.IGNORECASE,
)

# Detect genuine commercial interest even when qualification details are missing.
_COMMERCIAL_INTENT_RE = re.compile(
    r"\b(?:"
    r"need something for my business|"
    r"need .* for my business|"
    r"want an? ai solution|"
    r"need an? ai solution|"
    r"exploring ai solutions? for my business|"
    r"exploring ai solutions? for our business|"
    r"exploring ai solutions? for my small business|"
    r"exploring ai solutions? for our small business|"
    r"interested in your services|"
    r"interested in your service|"
    r"what is the price|"
    r"how much does it cost|"
    r"need software development|"
    r"looking for software|"
    r"need a solution|"
    r"want to discuss|"
    r"send information about your services|"
    r"send information about your service"
    r")\b",
    re.IGNORECASE,
)

_CONTRADICTION_RE = re.compile(
    r"\b(?:conflicting|contradictory|contradiction|inconsistent)\b",
    re.IGNORECASE,
)

_COMPLAINT_RE = re.compile(
    r"\b(?:complain\w*|dissatisfied|unhappy|poor service|"
    r"bad experience|refund)\b",
    re.IGNORECASE,
)

_LEGAL_THREAT_RE = re.compile(
    r"\b(?:lawsuit|legal action|sue|sued|attorney|lawyer|"
    r"law enforcement|regulator)\b",
    re.IGNORECASE,
)

_ABUSIVE_RE = re.compile(
    r"\b(?:fuck\w*|shit\w*|bitch\w*|asshole|idiot|moron|"
    r"stupid|useless)\b",
    re.IGNORECASE,
)

_HUMAN_REQUEST_RE = re.compile(
    r"\b(?:speak|talk|connect|transfer|escalate)\s+(?:to|with)\s+"
    r"(?:a\s+)?(?:human|person|representative|agent)\b"
    r"|\b(?:real person|human agent|human representative)\b",
    re.IGNORECASE,
)


# ---------------------------------------------------------------------------
# Decision-maker detection
# ---------------------------------------------------------------------------

_DECISION_YES_RE = re.compile(
    r"\b(?:i am|i'm|yes,?\s+i am)\s+(?:the\s+)?decision[- ]maker\b"
    r"|\b(?:i make|i have)\s+(?:the\s+)?final decision\b"
    r"|\bi have the final say\b",
    re.IGNORECASE,
)

_DECISION_NO_RE = re.compile(
    r"\b(?:i am not|i'm not|i have not been|i haven't been)"
    r"\s+(?:the\s+)?decision[- ]maker\b"
    r"|\b(?:i do not|i don't)\s+make\s+(?:the\s+)?final decision\b",
    re.IGNORECASE,
)

# Recognise an explicitly referenced senior decision-maker contact.
# This is evidence that a decision-maker is involved, not proof that
# the person submitting the enquiry is the decision-maker.
_DECISION_ROLE_RE = re.compile(
    r"\b(?:our|the)\s+(?:company\s+)?"
    r"(?:managing director|director|founder|co-founder|"
    r"business owner|owner|ceo|chief executive officer)\b",
    re.IGNORECASE,
)


# ---------------------------------------------------------------------------
# Timeline conflict detection
# ---------------------------------------------------------------------------

_TIMELINE_DURATION_RE = re.compile(
    r"\b(?P<relation>no\s+earlier\s+than|not\s+before|not\s+until|"
    r"at\s+least|within|after|in)\s+"
    r"(?P<count>\d+|one|two|three|four|five|six)\s*"
    r"(?P<unit>days?|weeks?|months?|years?)\b",
    re.IGNORECASE,
)

_START_DELAY_RE = re.compile(
    r"\b(?:can\s+only|cannot|can't|can\s+not|unable\s+to|not\s+able\s+to)\s+"
    r"(?:start|begin|launch|implement)\s+"
    r"(?:(?:in|for|after)\s+)?"
    r"(?P<count>\d+|one|two|three|four|five|six)\s*"
    r"(?P<unit>days?|weeks?|months?|years?)\b",
    re.IGNORECASE,
)

_LOWER_NEXT_PERIOD_RE = re.compile(
    r"\b(?:not\s+until|no\s+earlier\s+than|after|at\s+least)\s+"
    r"next\s+(?P<unit>week|month|quarter|year)\b",
    re.IGNORECASE,
)

_NEXT_PERIOD_RE = re.compile(
    r"\bnext\s+(?P<unit>week|month|quarter|year)\b",
    re.IGNORECASE,
)

_FROM_NOW_RE = re.compile(
    r"\b(?P<count>\d+|one|two|three|four|five|six)\s*"
    r"(?P<unit>days?|weeks?|months?|years?)\s+from now\b",
    re.IGNORECASE,
)

_TIMELINE_CONTRAST_RE = re.compile(
    r"\b(?:but|however|instead|rather|actually|on the other hand)\b",
    re.IGNORECASE,
)

_NUMBER_WORDS = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
}

_NEXT_PERIOD_DAYS = {
    "week": 7,
    "month": 30,
    "quarter": 90,
    "year": 365,
}


def _duration_days(count_text: str, unit: str) -> int:
    """Convert a timeline duration to an approximate day count."""
    count_text = count_text.casefold()
    count = (
        int(count_text)
        if count_text.isdigit()
        else _NUMBER_WORDS[count_text]
    )

    unit = unit.casefold()

    if unit.startswith("week"):
        return count * 7
    if unit.startswith("month"):
        return count * 30
    if unit.startswith("year"):
        return count * 365

    return count


def _timeline_conflicts(text: str | None) -> bool:
    """Detect incompatible timeline statements."""
    if not text or not text.strip():
        return False

    lower_bounds: list[int] = []
    upper_bounds: list[int] = []
    target_dates: list[int] = []

    for match in _TIMELINE_DURATION_RE.finditer(text):
        relation = re.sub(
            r"\s+",
            " ",
            match.group("relation").casefold(),
        )

        days = _duration_days(
            match.group("count"),
            match.group("unit"),
        )

        if relation in {
            "after",
            "no earlier than",
            "not before",
            "not until",
            "at least",
        }:
            lower_bounds.append(days)

        elif relation == "within":
            upper_bounds.append(days)

        elif relation == "in":
            target_dates.append(days)

    for match in _START_DELAY_RE.finditer(text):
        lower_bounds.append(
            _duration_days(
                match.group("count"),
                match.group("unit"),
            )
        )

    for match in _LOWER_NEXT_PERIOD_RE.finditer(text):
        lower_bounds.append(
            _NEXT_PERIOD_DAYS[match.group("unit").casefold()]
        )

    next_period_text = _LOWER_NEXT_PERIOD_RE.sub(" ", text)

    for match in _NEXT_PERIOD_RE.finditer(next_period_text):
        target_dates.append(
            _NEXT_PERIOD_DAYS[match.group("unit").casefold()]
        )

    for match in _FROM_NOW_RE.finditer(text):
        target_dates.append(
            _duration_days(
                match.group("count"),
                match.group("unit"),
            )
        )

    if re.search(
        r"\b(?:asap|as soon as possible|immediately|today|this week)\b",
        text,
        re.IGNORECASE,
    ):
        upper_bounds.append(7)

    if re.search(r"\bthis month\b", text, re.IGNORECASE):
        upper_bounds.append(30)

    if re.search(r"\bthis quarter\b", text, re.IGNORECASE):
        upper_bounds.append(90)

    if (
        lower_bounds
        and upper_bounds
        and max(lower_bounds) > min(upper_bounds)
    ):
        return True

    if upper_bounds:
        earliest_deadline = min(upper_bounds)

        if any(target > earliest_deadline for target in target_dates):
            return True

    if lower_bounds:
        latest_start = max(lower_bounds)

        if any(target < latest_start for target in target_dates):
            return True

    if (
        len(target_dates) > 1
        and max(target_dates) - min(target_dates) > 30
        and _TIMELINE_CONTRAST_RE.search(text)
    ):
        return True

    return False


def _has_timeline_conflict(
    original_message: str,
    extracted_timeline: str | None,
) -> bool:
    """Check original and extracted timelines independently."""
    if _timeline_conflicts(original_message):
        return True

    if extracted_timeline:
        if _timeline_conflicts(extracted_timeline):
            return True

    return False


# ---------------------------------------------------------------------------
# Budget and service scoring patterns
# ---------------------------------------------------------------------------

_MONEY_RE = re.compile(
    r"(?:[$€£₹]\s*(?P<symbol_amount>\d[\d,]*(?:\.\d+)?)"
    r"|\b(?P<currency_amount>\d[\d,]*(?:\.\d+)?)\s*"
    r"(?:USD|INR|EUR|GBP|rupees?|dollars?)\b)",
    re.IGNORECASE,
)

_GENERIC_SERVICE_VALUES = {
    "help",
    "need help",
    "service",
    "a service",
    "product",
    "a product",
    "solution",
    "a solution",
    "something",
    "not sure",
}

_SERVICE_SCOPE_RE = re.compile(
    r"\b(?:for|to|with|integrate|automate|workflow|customer|support|"
    r"booking|inventory|sales|team|process|manage)\b",
    re.IGNORECASE,
)

_BUDGET_CONSTRAINT_RE = re.compile(
    r"\b(?:no budget|budget unavailable|not funded|not approved|"
    r"can't afford|cannot afford|insufficient budget|too expensive|"
    r"very limited budget)\b",
    re.IGNORECASE,
)

_BUDGET_CONFIRMED_RE = re.compile(
    r"\b(?:approved|allocated|funded|set aside|within (?:our|the) budget|"
    r"budget confirmed|ready to spend)\b",
    re.IGNORECASE,
)

_BUDGET_AMOUNT_RE = re.compile(
    r"(?:[$€£₹]\s*\d|\b\d[\d,]*(?:\.\d+)?\s*"
    r"(?:usd|inr|eur|gbp|rupees?|dollars?)\b)",
    re.IGNORECASE,
)


# ---------------------------------------------------------------------------
# Scoring helpers
# ---------------------------------------------------------------------------

def _safe_text(value: str | None) -> str:
    """Remove recognised scoring instructions from text."""
    if value is None:
        return ""

    return " ".join(
        _PROMPT_INJECTION_RE.sub(" ", value).split()
    )


def _service_points(service: str) -> tuple[int, str]:
    """Score service clarity, up to 25 points."""
    normalized = service.casefold().strip(" .,!?:;")

    if not normalized:
        return 0, "service requirement missing"

    if normalized in _GENERIC_SERVICE_VALUES:
        return 8, "service requirement is vague"

    if _SERVICE_SCOPE_RE.search(normalized):
        return 25, "service includes a use case or scope"

    return 18, "service is identified but its scope is limited"


def _budget_points(budget: str) -> tuple[int, str]:
    """Score budget evidence, up to 15 points."""
    normalized = budget.strip()

    if not normalized:
        return 0, "not stated; no budget evidence"

    if _BUDGET_CONSTRAINT_RE.search(normalized):
        return 2, "explicitly unavailable or constrained"

    if _BUDGET_CONFIRMED_RE.search(normalized):
        return 15, "availability or suitability explicitly confirmed"

    if _BUDGET_AMOUNT_RE.search(normalized) or re.fullmatch(
        r"[\d,]+(?:\.\d+)?",
        normalized,
    ):
        return 12, "amount stated; price fit not established"

    return 10, "mentioned, but availability or fit is unclear"



def _timeline_points(timeline: str) -> tuple[int, str]:
    """Score timeline urgency, up to 20 points."""
    normalized = timeline.casefold().strip()

    if not normalized:
        return 0, "not stated; no timeline evidence"

    if re.search(
        r"\b(?:asap|as soon as possible|immediately|today|this week|urgent)\b",
        normalized,
    ):
        return 20, "immediate or urgent"

    if re.search(
        r"\bthis month\b|\bwithin a month\b|\bnext month\b",
        normalized,
    ):
        return 18, "within about one month"

    # Recognise durations even when no relation word is present.
    match = re.search(
        r"\b(?:(?:within|in|about|approximately)\s+)?"
        r"(?P<count>\d+|one|two|three|four|five|six)\s*"
        r"(?P<unit>days?|weeks?|months?|years?)\b",
        normalized,
    )

    if match:
        days = _duration_days(
            match.group("count"),
            match.group("unit"),
        )

        if days <= 7:
            return 20, "within one week"
        if days <= 30:
            return 18, "within one month"
        if days <= 90:
            return 16, "within three months"
        if days <= 180:
            return 13, "within six months"

        return 10, "longer-term"

    if re.search(r"\b(?:this quarter|next quarter)\b", normalized):
        return 16, "within a quarter"

    return 12, "stated, but urgency is unclear"



def _has_budget_conflict(original_message: str) -> bool:
    """Detect different monetary amounts joined by a correction or contrast."""
    amounts = {
        (
            match.group("symbol_amount")
            or match.group("currency_amount")
        ).replace(",", "")
        for match in _MONEY_RE.finditer(original_message)
    }

    has_contrast = bool(
        re.search(
            r"\b(?:but|however|instead|correction|corrected|not)\b",
            original_message,
            re.IGNORECASE,
        )
    )

    return len(amounts) > 1 and has_contrast


def _has_decision_conflict(
    extraction: LeadExtraction,
    original_message: str,
) -> bool:
    """Compare explicit decision-maker statements with extracted value."""
    says_yes = bool(_DECISION_YES_RE.search(original_message))
    says_no = bool(_DECISION_NO_RE.search(original_message))

    if says_yes and says_no:
        return True

    if extraction.is_decision_maker is True and says_no:
        return True

    if extraction.is_decision_maker is False and says_yes:
        return True

    return False


def _extraction_text_values(
    extraction: LeadExtraction,
) -> list[str]:
    """Collect extraction fields for prompt-injection detection."""
    values = [
        extraction.name or "",
        str(extraction.email) if extraction.email is not None else "",
        extraction.phone or "",
        extraction.company or "",
        extraction.location or "",
        extraction.service_required or "",
        extraction.budget or "",
        extraction.timeline or "",
    ]

    values.extend(extraction.missing_critical_fields)
    values.extend(extraction.clarifying_questions)

    return values


def _review_reasons(
    extraction: LeadExtraction,
    original_message: str,
    manipulation_detected: bool,
) -> list[str]:
    """Identify risks that require mandatory human intervention."""
    reasons: list[str] = []

    extracted_text = " ".join(
        value
        for value in (
            _safe_text(extraction.service_required),
            _safe_text(extraction.budget),
            _safe_text(extraction.timeline),
        )
        if value
    )

    review_text = f"{original_message}\n{extracted_text}"

    missing = {
        field.casefold().strip()
        for field in extraction.missing_critical_fields
    }

    has_name = bool(_safe_text(extraction.name))
    has_contact = (
        bool(_safe_text(
            str(extraction.email) if extraction.email is not None else None
        ))
        or bool(re.search(r"\d", _safe_text(extraction.phone)))
    )
    has_service = bool(_safe_text(extraction.service_required))

    fields_conflict = (
        ("name" in missing and has_name)
        or ({"contact", "email", "phone"} & missing and has_contact)
        or ("service_required" in missing and has_service)
    )

    if (
        _CONTRADICTION_RE.search(review_text)
        or fields_conflict
        or _has_timeline_conflict(original_message, extraction.timeline)
        or _has_budget_conflict(original_message)
        or _has_decision_conflict(extraction, original_message)
    ):
        reasons.append("contradictory information")

    if _COMPLAINT_RE.search(original_message):
        reasons.append("possible complaint")

    if _LEGAL_THREAT_RE.search(original_message):
        reasons.append("possible legal threat")

    if _ABUSIVE_RE.search(original_message):
        reasons.append("abusive language detected")

    if _HUMAN_REQUEST_RE.search(original_message):
        reasons.append("explicit request to speak to a human")

    if manipulation_detected:
        reasons.append("possible scoring or prompt-injection attempt")

    return reasons


# ---------------------------------------------------------------------------
# Main lead scoring function
# ---------------------------------------------------------------------------

def score_lead(
    extraction: LeadExtraction,
    original_message: str,
) -> LeadScore:
    """
    Calculate a deterministic lead score from validated extracted fields.

    Maximum score: 100.
    Hot: 70-100.
    Warm: 40-69.
    Cold: 0-39.
    """

    if not isinstance(extraction, LeadExtraction):
        raise TypeError(
            "extraction must be a LeadExtraction instance."
        )

    if (
        not isinstance(original_message, str)
        or not original_message.strip()
    ):
        raise ValueError(
            "original_message must be a non-empty string."
        )

    extraction_text = _extraction_text_values(extraction)

    manipulation_detected = (
        bool(_PROMPT_INJECTION_RE.search(original_message))
        or any(
            _PROMPT_INJECTION_RE.search(value)
            for value in extraction_text
        )
    )

    # Score using sanitised extracted values.
    service = _safe_text(extraction.service_required)
    budget = _safe_text(extraction.budget)
    timeline = _safe_text(extraction.timeline)

    service_score, service_detail = _service_points(service)
    budget_score, budget_detail = _budget_points(budget)
    timeline_score, timeline_detail = _timeline_points(timeline)

    # Decision-maker score: 15 points maximum.
    # A named senior role/contact is evidence of decision-maker involvement,
    # but is not described as proof that the sender personally makes decisions.
    decision_role_mentioned = bool(
        _DECISION_ROLE_RE.search(original_message)
    )

    if extraction.is_decision_maker is True:
        decision_score = 15
        decision_detail = "confirmed by explicit lead statement"

    elif extraction.is_decision_maker is False:
        decision_score = 8
        decision_detail = "lead states they are not the decision-maker"

    elif decision_role_mentioned:
        decision_score = 15
        decision_detail = "senior decision-maker role/contact mentioned in enquiry"

    else:
        decision_score = 5
        decision_detail = "unknown; limited evidence"

    # Contact score: 10 points maximum.
    has_email = bool(
        _safe_text(
            str(extraction.email)
            if extraction.email is not None
            else None
        )
    )

    has_phone = bool(
        re.search(r"\d", _safe_text(extraction.phone))
    )

    if has_email and has_phone:
        contact_score = 10
        contact_detail = "email and phone available"

    elif has_email or has_phone:
        contact_score = 8
        contact_detail = "one contact method available"

    else:
        contact_score = 0
        contact_detail = "no contact method available"

    # Completeness score: 15 points maximum.
    completeness_score = 0
    completeness_present: list[str] = []

    for field_name, value in (
        ("name", extraction.name),
        ("company", extraction.company),
        ("location", extraction.location),
    ):
        if _safe_text(value):
            completeness_score += 5
            completeness_present.append(field_name)

    if completeness_present:
        completeness_detail = (
            ", ".join(completeness_present) + " present"
        )
    else:
        completeness_detail = (
            "name, company, and location missing"
        )

    # Calculate final score.
    score = (
        service_score
        + budget_score
        + timeline_score
        + decision_score
        + contact_score
        + completeness_score
    )

    score = max(0, min(100, score))

    # Initial lead classification.
    if score >= 70:
        temperature = LeadTemperature.HOT

    elif score >= 40:
        temperature = LeadTemperature.WARM

    else:
        temperature = LeadTemperature.COLD

    # Adjust classification using the original enquiry.
    low_intent = bool(_LOW_INTENT_RE.search(original_message))

    commercial_intent = bool(
        _COMMERCIAL_INTENT_RE.search(original_message)
    )

    # Strong buying signals: a defined service, stated budget,
    # near-term timeline and confirmed decision-making authority.
    decision_authority_evidence = bool(
        extraction.is_decision_maker is True
        or decision_role_mentioned
    )

    strong_buying_intent = bool(
        service_score >= 18
        and budget_score >= 10
        and timeline_score >= 18
        and decision_authority_evidence
    )

    if low_intent:
        score = min(score, 39)
        temperature = LeadTemperature.COLD

    elif strong_buying_intent:
        score = max(score, 70)
        temperature = LeadTemperature.HOT

    elif commercial_intent and score < 40:
        score = 40
        temperature = LeadTemperature.WARM

    # Mandatory review is reserved for safety, manipulation, and contradictions.
    review_reasons = _review_reasons(
        extraction,
        original_message,
        manipulation_detected,
    )

    extracted_review_text = " ".join(
        value for value in (
            _safe_text(extraction.service_required),
            _safe_text(extraction.budget),
            _safe_text(extraction.timeline),
        ) if value
    )

    ambiguous = bool(
        _AMBIGUITY_RE.search(
            f"{original_message}\n{extracted_review_text}"
        )
    )

    clarification_required = bool(
        extraction.extraction_confidence < LOW_EXTRACTION_CONFIDENCE
        or not service
        or ambiguous
    )

    signals = [
        f"Service: {service_detail} ({service_score}/25).",
        f"Budget: {budget_detail} ({budget_score}/15).",
        f"Timeline: {timeline_detail} ({timeline_score}/20).",
        f"Decision-maker: {decision_detail} ({decision_score}/15).",
        f"Contact: {contact_detail} ({contact_score}/10).",
        f"Completeness: {completeness_detail} ({completeness_score}/15).",
    ]

    if low_intent:
        signals.append(
            "Low-intent language detected; score capped at 39."
        )

    if commercial_intent:
        signals.append(
            "Commercial interest detected in the original enquiry."
        )

    signals.extend(
        f"Human review: {reason}."
        for reason in review_reasons
    )

    if clarification_required and not review_reasons:
        signals.append(
            "Clarification required: low confidence, ambiguity, or missing service details."
        )

    if review_reasons:
        signals.append(
            "Mandatory human review required before further action."
        )

    reason = (
        f"{temperature.value} lead, {score}/100: "
        f"service {service_score}/25 ({service_detail}); "
        f"budget {budget_score}/15 ({budget_detail}); "
        f"timeline {timeline_score}/20 ({timeline_detail}); "
        f"decision-maker {decision_score}/15 ({decision_detail}); "
        f"contact {contact_score}/10 ({contact_detail}); "
        f"completeness {completeness_score}/15 ({completeness_detail})."
    )

    return LeadScore(
        score=score,
        lead_temperature=temperature,
        reason=reason,
        confidence=extraction.extraction_confidence,
        signals=signals,
        human_review=bool(review_reasons),
        clarification_required=(
            clarification_required and not bool(review_reasons)
        ),
    )
