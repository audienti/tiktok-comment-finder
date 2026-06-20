#!/usr/bin/env python3
from normalize_apify_comment_results import normalize


def build_row(text: str, create_time_iso: str) -> dict:
    return {
        "submittedVideoUrl": "https://www.tiktok.com/@creator/video/1234567890",
        "text": text,
        "createTimeISO": create_time_iso,
        "uniqueId": "commenter",
        "uid": "1",
        "repliesToId": None,
    }


def main() -> None:
    items = [
        build_row("How do you get first customers?", "2026-06-20T12:00:00.000Z"),
        build_row(
            "I'm trying to fund a SaaS idea and not sure where to start",
            "2026-06-20T12:05:00.000Z",
        ),
    ]
    result = normalize(items)
    assert result["summary"]["engageNowCount"] == 0
    assert result["videos"][0]["actionType"] == "discard"

    relaxed = normalize(items, min_external_substantive_comments=1)
    assert relaxed["summary"]["engageNowCount"] == 1
    assert relaxed["videos"][0]["actionType"] == "engage_now"


if __name__ == "__main__":
    main()
