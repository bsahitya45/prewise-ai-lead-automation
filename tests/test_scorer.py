import re
import pytest

from app.agents.scorer import _timeline_conflicts, _has_timeline_conflict


@pytest.mark.parametrize(
    "message, expected",
    [
        (
            "We need it ASAP. We can only start six months from now.",
            True,
        ),
        (
            "We need implementation within one week, "
            "but it cannot begin for three months.",
            True,
        ),
        (
            "We plan to start in three months.",
            False,
        ),
        (
            "We can start within three months.",
            False,
        ),
        (
            "Not until next quarter, but delivery is required next week.",
            True,
        ),
        (
            "We can start after two months.",
            False,
        ),
        (
            "We need the project within two weeks.",
            False,
        ),
        (
            "We can begin in one month.",
            False,
        ),
        (
            "We cannot begin for six months, but delivery is required "
            "within one month.",
            True,
        ),
    ],
)
def test_timeline_conflict_cases(message, expected):
    assert _timeline_conflicts(message) is expected


def test_original_message_timeline_conflict():
    original = "We need it ASAP. We can only start six months from now."

    assert _has_timeline_conflict(original, None) is True


def test_extracted_timeline_conflict():
    original = "We need a software solution."
    extracted = "Within one week, but implementation cannot begin for three months."

    assert _has_timeline_conflict(original, extracted) is True


def test_same_timeline_in_original_and_extraction_is_not_conflict():
    original = "We plan to start in three months."
    extracted = "Start in three months."

    assert _has_timeline_conflict(original, extracted) is False


def test_compatible_original_and_extracted_timelines():
    original = "We need implementation within three months."
    extracted = "Implementation within three months."

    assert _has_timeline_conflict(original, extracted) is False
