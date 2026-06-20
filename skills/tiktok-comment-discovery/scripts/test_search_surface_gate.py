#!/usr/bin/env python3
from __future__ import annotations

from normalize_apify_search_results import normalize


def main() -> None:
    good = {
        "video_id": "1",
        "text": "How we got our first 10 customers as an AI SDR startup without hiring an SDR team",
        "webVideoUrl": "https://www.tiktok.com/@founder/video/1",
        "commentCount": 12,
        "diggCount": 240,
        "playCount": 12000,
        "shareCount": 8,
        "input": "ai sdr",
        "authorMeta": {
            "name": "founderops",
            "nickName": "Founder Ops",
            "signature": "B2B SaaS founder building pipeline",
            "fans": 12000,
        },
    }
    bad = {
        "video_id": "2",
        "text": "Sikorsky helicopter engine startup in the rain #startup #aviation",
        "webVideoUrl": "https://www.tiktok.com/@planes/video/2",
        "commentCount": 99,
        "diggCount": 5000,
        "playCount": 900000,
        "shareCount": 30,
        "input": "startup",
        "authorMeta": {
            "name": "planeclips",
            "nickName": "Plane Clips",
            "signature": "aviation videos",
            "fans": 50000,
        },
    }
    result = normalize([good, bad], sidecar_queries=[])
    videos = {video["id"]: video for video in result["videos"]}
    assert videos["1"]["analysis"]["actionType"] == "engage_now"
    assert videos["2"]["analysis"]["actionType"] == "discard"


if __name__ == "__main__":
    main()
