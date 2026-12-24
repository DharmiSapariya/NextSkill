"""Compare the old bare 'next' alias with the current matcher on a daily US sample."""

import json
from dataclasses import replace
from urllib.parse import urlencode
from urllib.request import urlopen

from skills_taxonomy import TAXONOMY_REGISTRY, SkillExtractor


def sample_descriptions():
    params = {"limit": 100}
    snapshot = None
    descriptions = {}
    for _ in range(5):
        url = "https://api.thejobsapi.com/v1/demo/jobs?" + urlencode(params)
        with urlopen(url, timeout=20) as response:
            page = json.load(response)
        if snapshot is None:
            snapshot = page["sample"]
        if snapshot != page["sample"] or snapshot["country"] != "US":
            raise ValueError("Sample changed during the audit. Run it again.")
        for job in page["jobs"]:
            descriptions[job["id"]] = job.get("description_text") or ""
        if not page.get("next_cursor"):
            break
        params["cursor"] = page["next_cursor"]
    if not descriptions or len(descriptions) != snapshot["size"]:
        raise ValueError("Incomplete sample")
    return snapshot["refreshed_at"], [text for text in descriptions.values() if text.strip()]


if __name__ == "__main__":
    skill = next(s for s in TAXONOMY_REGISTRY if s.canonical_name == "Next.js")
    previous = SkillExtractor([replace(skill, aliases=skill.aliases + ("next",))])
    current = SkillExtractor([skill])
    refreshed, descriptions = sample_descriptions()
    print(f"US control, {refreshed}, {len(descriptions)} descriptions")
    for label, matcher in [("With bare 'next'", previous), ("Current taxonomy", current)]:
        count = sum("Next.js" in matcher.extract_skills(text) for text in descriptions)
        print(f"{label}: {count} postings matched Next.js")
