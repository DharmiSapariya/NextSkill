"""Boundary cases for the standalone taxonomy matcher."""

import io
import json
from unittest.mock import patch

import pytest

from audit_nextjs import sample_descriptions

from skills_taxonomy import extractor


@pytest.mark.parametrize("text", [
    "Take the next step in your career.",
    "Next, meet the team.",
    "We are hiring for the NEXT quarter.",
    "Maintain Next.jsTools and mynextjs.",
])
def test_next_is_not_a_framework(text):
    assert "Next.js" not in extractor.extract_skills(text)


@pytest.mark.parametrize("name", ["Next.js", "nextjs", "NEXT.JS", "NextJS"])
def test_nextjs_spelling_and_punctuation(name):
    assert "Next.js" in extractor.extract_skills(f"Experience with {name}.")


def _page(job_id, refreshed="2026-12-01", cursor=None):
    return io.BytesIO(json.dumps({
        "sample": {"refreshed_at": refreshed, "country": "US", "size": 2},
        "jobs": [{"id": job_id, "description_text": "Next step"}],
        "next_cursor": cursor,
    }).encode())


@patch("audit_nextjs.urlopen")
def test_alias_audit_requires_one_complete_snapshot(fetch):
    fetch.side_effect = [_page(1, cursor="a+b"), _page(2)]
    assert sample_descriptions() == ("2026-12-01", ["Next step", "Next step"])
    assert fetch.call_args.args[0].endswith("cursor=a%2Bb")
    fetch.side_effect = [_page(1, cursor="more"), _page(2, "2026-12-02")]
    with pytest.raises(ValueError, match="Sample changed"):
        sample_descriptions()
    fetch.side_effect = [_page(1)]
    with pytest.raises(ValueError, match="Incomplete"):
        sample_descriptions()
