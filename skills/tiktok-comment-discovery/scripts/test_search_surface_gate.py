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
    bait = {
        "video_id": "3",
        "text": "Follow me for free AI tips daily. Comment BUILD and I'll send the guide.",
        "webVideoUrl": "https://www.tiktok.com/@bait/video/3",
        "commentCount": 120,
        "diggCount": 9000,
        "playCount": 250000,
        "shareCount": 400,
        "input": "ai startup",
        "authorMeta": {
            "name": "baitbuilder",
            "nickName": "Bait Builder",
            "signature": "AI startup ideas every day",
            "fans": 180000,
        },
    }
    result = normalize([good, bad, bait], sidecar_queries=[])
    videos = {video["id"]: video for video in result["videos"]}
    assert videos["1"]["analysis"]["actionType"] == "engage_now"
    assert videos["2"]["analysis"]["actionType"] == "discard"
    assert videos["3"]["analysis"]["actionType"] == "discard"


if __name__ == "__main__":
    main()
