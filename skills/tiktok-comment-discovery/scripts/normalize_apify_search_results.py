#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path


FIRST_PERSON_RE = re.compile(r"\b(i|we|my|our|me|us)\b", re.IGNORECASE)
SECOND_PERSON_RE = re.compile(r"\b(you|your|yours)\b", re.IGNORECASE)
REQUEST_RE = re.compile(
    r"\b(looking for|recommend|recommendation|what are you using|need help|struggling|any advice|anyone using|need a tool|what would you use)\b",
    re.IGNORECASE,
)
PAIN_RE = re.compile(
    r"\b(broken|manual|slow|friction|painful|stuck|vendor|renewal|delay|outage|risk|approval|support|hard to|hard when|messy)\b",
    re.IGNORECASE,
)
STRATEGIC_RE = re.compile(
    r"\b(evaluating|shortlist|compare|comparison|budget|planning|migration|transition|governance|decisioning|first customers|go to market|pipeline|positioning)\b",
    re.IGNORECASE,
)
HARD_PROMO_RE = re.compile(
    r"\b(dm me|book a call|book a demo|link in bio|free trial|use my code|telegram|whatsapp)\b",
    re.IGNORECASE,
)
ENGAGEMENT_BAIT_RE = re.compile(
    r"\b(follow me|follow for more|comment [\"']?[a-z0-9 _-]+[\"']?( below)? and i'?ll send|"
    r"comment [\"']?[a-z0-9 _-]+[\"']? below|drop [a-z0-9 _-]+ in the comments|"
    r"who wants it\??|vote on (my|the) story|tag me|tag a friend|advise you for free)\b",
    re.IGNORECASE,
)
PROMO_RE = re.compile(
    r"\b(comment [\"']?[a-z0-9 _-]+[\"']? and i'?ll send|launching|launched|join my|join us|waitlist|free doc|free guide|template in bio|download the guide)\b",
    re.IGNORECASE,
)
AI_SLOP_RE = re.compile(
    r"\b(10x|game changer|vibe coded|vibecoded|agentic|unlock|revolutionize|disrupt|guru|five prompts|7 prompts|top 5 tools|top 10 tools)\b",
    re.IGNORECASE,
)
BUSINESS_CONTEXT_RE = re.compile(
    r"\b(founder|startup|saas|b2b|sales|sdr|revops|marketing|growth|pipeline|procurement|vendor|supplier|renewal|qbr|operations|it\b|cio|director|vp|credit|aml|underwriting|bank|fintech|compliance|risk|data center|colocation|buyers|customers)\b",
    re.IGNORECASE,
)
BUSINESS_ROLE_RE = re.compile(
    r"\b(founder|co-founder|ceo|cfo|coo|cto|cmo|cpo|ciso|cio|vp|vice president|director|head of|lead|manager|procurement|purchasing|operations|sourcing|supply chain|infrastructure|it\b|risk|aml|credit|compliance|sales|marketing|revops)\b",
    re.IGNORECASE,
)
OFF_TOPIC_STARTUP_RE = re.compile(
    r"\b(engine startup|cold start|air force|luftwaffe|helicopter|motorcycle|airplane|jet engine|generator startup)\b",
    re.IGNORECASE,
)
WORD_RE = re.compile(r"[a-z0-9']+")
QUERY_TOKEN_RE = re.compile(r"[a-z0-9]{3,}")
BROAD_QUERY_TOKENS = {
    "founder",
    "founders",
    "startup",
    "startups",
    "sales",
    "growth",
    "marketing",
    "business",
    "software",
    "tool",
    "tools",
    "platform",
    "platforms",
    "ai",
}


def load_items(path: str | None) -> list[dict]:
    if path:
        payload = Path(path).read_text()
    else:
        payload = sys.stdin.read()
    data = json.loads(payload or "[]")
    if not isinstance(data, list):
        raise ValueError("Expected a JSON array of Apify dataset items.")
    return [item for item in data if isinstance(item, dict)]


def load_sidecar_queries(path: str | None) -> list[str]:
    if not path:
        return []
    sidecar_path = Path(path).with_name("input.json")
    if not sidecar_path.exists():
        return []
    try:
        data = json.loads(sidecar_path.read_text())
    except json.JSONDecodeError:
        return []
    queries = []
    for value in data.get("hashtags") or []:
        if isinstance(value, str) and value.strip():
            queries.append(value.strip())
    for key in ("keywords", "search"):
        value = data.get(key)
        if isinstance(value, str) and value.strip():
            queries.extend(part.strip() for part in value.split(",") if part.strip())
    return queries


def pick(*values):
    for value in values:
        if value not in (None, "", [], {}):
            return value
    return None


def clean_text(value) -> str:
    if value is None:
        return ""
    return " ".join(str(value).strip().split())


def normalize_text(text: str) -> str:
    return clean_text(text).lower()


def is_substantive_text(text: str) -> bool:
    normalized = re.sub(r"#\w+", " ", normalize_text(text))
    if len(WORD_RE.findall(normalized)) >= 7:
        return True
    return bool(REQUEST_RE.search(normalized) or PAIN_RE.search(normalized) or STRATEGIC_RE.search(normalized))


def speaker_perspective(text: str) -> str:
    normalized = normalize_text(text)
    if FIRST_PERSON_RE.search(normalized):
        return "first_person_self_report"
    if SECOND_PERSON_RE.search(normalized):
        return "second_person_advice"
    return "other"


def query_label_match(text_tokens: set[str], label: str) -> bool:
    anchor_tokens = {
        token for token in QUERY_TOKEN_RE.findall(clean_text(label).lower()) if len(token) >= 3
    }
    if not anchor_tokens:
        return False
    matched_tokens = anchor_tokens & text_tokens
    specific_tokens = anchor_tokens - BROAD_QUERY_TOKENS
    if specific_tokens:
        return bool(specific_tokens & text_tokens)
    minimum_overlap = 2 if len(anchor_tokens) >= 2 else len(anchor_tokens)
    return len(matched_tokens) >= minimum_overlap


def query_anchor_match(text: str, labels: list[str]) -> bool:
    if not labels:
        return True
    text_tokens = set(QUERY_TOKEN_RE.findall(clean_text(text).lower()))
    return any(query_label_match(text_tokens, label) for label in labels)


def only_broad_query_labels(labels: list[str]) -> bool:
    if not labels:
        return False
    for label in labels:
        tokens = {
            token for token in QUERY_TOKEN_RE.findall(clean_text(label).lower()) if len(token) >= 3
        }
        if not tokens or tokens - BROAD_QUERY_TOKENS:
            return False
    return True


def extract_text(item: dict) -> str:
    parts = []
    for value in (item.get("text"), item.get("title")):
        if isinstance(value, str) and value.strip():
            parts.append(value.strip())
    content_desc = item.get("content_desc")
    if isinstance(content_desc, list):
        parts.extend(str(value).strip() for value in content_desc if str(value).strip())
    return clean_text(" ".join(parts))


def extract_query_labels(item: dict, sidecar_queries: list[str]) -> list[str]:
    labels = []
    for value in (item.get("input"), pick((item.get("searchHashtag") or {}).get("name"), None)):
        if isinstance(value, str) and value.strip():
            labels.append(value.strip())
    if not labels:
        labels.extend(sidecar_queries)
    return labels


def extract_author(item: dict) -> dict:
    author = item.get("authorMeta") or item.get("author") or {}
    if not isinstance(author, dict):
        author = {}
    return {
        "handle": clean_text(pick(author.get("name"), author.get("unique_id"), author.get("profileUrl"))) or None,
        "name": clean_text(pick(author.get("nickName"), author.get("nickname"), author.get("name"))) or None,
        "bio": clean_text(pick(author.get("signature"), author.get("bio"))) or None,
        "profileUrl": clean_text(author.get("profileUrl")) or None,
        "fans": int(pick(author.get("fans"), 0) or 0),
    }


def extract_url(item: dict) -> str | None:
    url = clean_text(pick(item.get("webVideoUrl"), item.get("videoWebUrl")))
    if url:
        return url
    handle = clean_text(((item.get("author") or {}).get("unique_id")))
    video_id = clean_text(pick(item.get("video_id"), item.get("aweme_id")))
    if handle and video_id:
        return f"https://www.tiktok.com/@{handle}/video/{video_id}"
    return None


def extract_metrics(item: dict, author: dict) -> dict:
    return {
        "likeCount": int(pick(item.get("diggCount"), item.get("digg_count"), 0) or 0),
        "commentCount": int(pick(item.get("commentCount"), item.get("comment_count"), 0) or 0),
        "playCount": int(pick(item.get("playCount"), item.get("play_count"), 0) or 0),
        "shareCount": int(pick(item.get("shareCount"), item.get("share_count"), 0) or 0),
        "authorFans": int(author.get("fans") or 0),
    }


def audience_activity(metrics: dict) -> bool:
    return bool(
        metrics["commentCount"] >= 2
        or metrics["shareCount"] >= 1
        or metrics["likeCount"] >= 20
        or metrics["playCount"] >= 1000
        or metrics["authorFans"] >= 5000
    )


def classify_surface(
    *,
    substantive_text: bool,
    business_surface: bool,
    root_operator_signal: bool,
    hard_promo: bool,
    engagement_bait: bool,
    ai_slop: bool,
    off_topic_startup: bool,
) -> str:
    if (
        not substantive_text
        or not business_surface
        or ai_slop
        or off_topic_startup
        or ((hard_promo or engagement_bait) and not root_operator_signal)
    ):
        return "discard"
    if root_operator_signal:
        return "direct_buyer"
    return "visibility_leverage"


def choose_action_type(
    *,
    commercial_path: str,
    anchor_match: bool,
    audience_backed: bool,
    root_operator_signal: bool,
) -> str:
    if commercial_path == "discard":
        return "discard"
    if commercial_path == "direct_buyer" and (anchor_match or root_operator_signal):
        return "engage_now"
    if commercial_path == "visibility_leverage" and audience_backed:
        return "engage_now"
    if root_operator_signal:
        return "engage_now"
    return "discard"


def failure_mode(flags: dict) -> str:
    if flags["offTopicStartup"]:
        return "off_topic_keyword_collision"
    if flags["isAiSlopLikely"]:
        return "ai_slop_or_hot_take"
    if flags["isEngagementBaitLikely"] or flags["isHardPromotional"]:
        return "engagement_bait_or_hard_self_promo"
    if not flags["businessSurface"]:
        return "not_a_business_surface"
    if flags["isHardPromotional"] and not flags["audienceBacked"]:
        return "hard_self_promo"
    if not flags["audienceBacked"] and not flags["rootOperatorSignal"]:
        return "thin_surface"
    return "goodput_candidate"


def normalize_item(item: dict, sidecar_queries: list[str]) -> dict:
    text = extract_text(item)
    author = extract_author(item)
    metrics = extract_metrics(item, author)
    labels = extract_query_labels(item, sidecar_queries)
    perspective = speaker_perspective(text)
    request_signal = bool(REQUEST_RE.search(text))
    pain_signal = bool(PAIN_RE.search(text))
    strategic_signal = bool(STRATEGIC_RE.search(text))
    hard_promo = bool(HARD_PROMO_RE.search(text))
    engagement_bait = bool(ENGAGEMENT_BAIT_RE.search(text))
    promo = bool(PROMO_RE.search(text))
    ai_slop = bool(AI_SLOP_RE.search(text)) or text.count("#") >= 8
    off_topic_startup = bool(OFF_TOPIC_STARTUP_RE.search(text))
    substantive_text = is_substantive_text(text)
    author_business_role = bool(BUSINESS_ROLE_RE.search(clean_text(author.get("bio"))))
    business_context = bool(BUSINESS_CONTEXT_RE.search(text))
    anchor_match = query_anchor_match(text, labels)
    business_surface = business_context or author_business_role or (
        anchor_match and not only_broad_query_labels(labels)
    )
    root_operator_signal = bool(
        substantive_text
        and business_surface
        and (
            request_signal
            or strategic_signal
            or (perspective == "first_person_self_report" and pain_signal)
        )
    )
    audience_backed = audience_activity(metrics)
    commercial_path = classify_surface(
        substantive_text=substantive_text,
        business_surface=business_surface,
        root_operator_signal=root_operator_signal,
        hard_promo=hard_promo,
        engagement_bait=engagement_bait,
        ai_slop=ai_slop,
        off_topic_startup=off_topic_startup,
    )
    action_type = choose_action_type(
        commercial_path=commercial_path,
        anchor_match=anchor_match,
        audience_backed=audience_backed,
        root_operator_signal=root_operator_signal,
    )
    return {
        "id": clean_text(pick(item.get("id"), item.get("video_id"), item.get("aweme_id"))) or None,
        "url": extract_url(item),
        "text": text,
        "queryLabels": labels,
        "createdAt": clean_text(pick(item.get("createTimeISO"), item.get("scrapedAt"))) or None,
        "author": author,
        "metrics": metrics,
        "analysis": {
            "speakerPerspectiveHint": perspective,
            "requestSignal": request_signal,
            "painSignal": pain_signal,
            "strategicSignal": strategic_signal,
            "isPromotional": promo,
            "isHardPromotional": hard_promo,
            "isEngagementBaitLikely": engagement_bait,
            "isAiSlopLikely": ai_slop,
            "offTopicStartup": off_topic_startup,
            "businessSurface": business_surface,
            "queryAnchorMatch": anchor_match,
            "audienceBacked": audience_backed,
            "rootOperatorSignal": root_operator_signal,
            "commercialClass": commercial_path,
            "actionType": action_type,
            "goodputCandidate": action_type == "engage_now",
            "primaryFailureMode": failure_mode(
                {
                    "offTopicStartup": off_topic_startup,
                    "isAiSlopLikely": ai_slop,
                    "isEngagementBaitLikely": engagement_bait,
                    "isHardPromotional": hard_promo,
                    "businessSurface": business_surface,
                    "isHardPromotional": hard_promo,
                    "audienceBacked": audience_backed,
                    "rootOperatorSignal": root_operator_signal,
                }
            ),
        },
        "raw": item,
    }


def build_run_ledger(summary: dict) -> dict:
    query_count = len(summary["queryCounts"])
    surface_count = summary["scrapedThreadCount"]
    goodput_count = summary["goodputOpportunityCount"]
    visibility_only_count = summary["visibilityOnlyCount"]
    return {
        "queryCount": query_count,
        "seedCount": 0,
        "scrapedThreadCount": surface_count,
        "externalSubstantiveDiscussionCount": summary["audienceBackedCount"],
        "goodputOpportunityCount": goodput_count,
        "postedEngagementCount": 0,
        "visibilityOnlyCount": visibility_only_count,
        "primaryFailureMode": summary["primaryFailureMode"],
        "markdownRow": (
            "| YYYY-MM-DD | "
            f"{query_count} | 0 | {surface_count} | {summary['audienceBackedCount']} | "
            f"{goodput_count} | 0 | {summary['primaryFailureMode']} | replace with live notes |"
        ),
    }


def normalize(items: list[dict], sidecar_queries: list[str]) -> dict:
    seen = set()
    videos = []
    duplicates = 0

    for item in items:
        normalized = normalize_item(item, sidecar_queries)
        key = normalized["id"] or normalized["url"] or normalized["text"]
        if key in seen:
            duplicates += 1
            continue
        seen.add(key)
        videos.append(normalized)

    videos.sort(
        key=lambda item: (
            1 if item["analysis"]["actionType"] == "engage_now" else 0,
            item["metrics"]["commentCount"],
            item["metrics"]["playCount"],
            item["metrics"]["likeCount"],
        ),
        reverse=True,
    )

    failure_counts = Counter(item["analysis"]["primaryFailureMode"] for item in videos)
    query_counts = Counter()
    for video in videos:
        labels = video.get("queryLabels") or []
        if not labels and sidecar_queries:
            labels = sidecar_queries
        for label in labels:
            query_counts[label] += 1

    summary = {
        "rawSurfaceCount": len(items),
        "duplicateCount": duplicates,
        "scrapedThreadCount": len(videos),
        "marketRelevantSurfaceCount": sum(1 for video in videos if video["analysis"]["businessSurface"]),
        "audienceBackedCount": sum(1 for video in videos if video["analysis"]["audienceBacked"]),
        "goodputOpportunityCount": sum(1 for video in videos if video["analysis"]["goodputCandidate"]),
        "directBuyerCount": sum(
            1
            for video in videos
            if video["analysis"]["commercialClass"] == "direct_buyer"
            and video["analysis"]["actionType"] == "engage_now"
        ),
        "visibilityLeverageCount": sum(
            1
            for video in videos
            if video["analysis"]["commercialClass"] == "visibility_leverage"
            and video["analysis"]["actionType"] == "engage_now"
        ),
        "engageNowCount": sum(1 for video in videos if video["analysis"]["actionType"] == "engage_now"),
        "deepenNowCount": 0,
        "discardCount": sum(1 for video in videos if video["analysis"]["actionType"] == "discard"),
        "visibilityOnlyCount": sum(
            1 for video in videos if video["analysis"]["commercialClass"] == "visibility_leverage"
        ),
        "queryCounts": dict(query_counts) if query_counts else {query: 0 for query in sidecar_queries},
        "primaryFailureMode": (
            failure_counts.most_common(1)[0][0]
            if failure_counts
            else ("goodput_present" if videos else "no_results")
        ),
    }
    tuning = {
        "primaryFailureMode": summary["primaryFailureMode"],
        "stopLossTriggered": summary["goodputOpportunityCount"] == 0,
        "spendDecision": (
            "engage_and_track_replies"
            if summary["goodputOpportunityCount"] > 0
            else "retune_queries_or_hashtags"
        ),
    }
    return {
        "summary": summary,
        "tuning": tuning,
        "runLedger": build_run_ledger(summary),
        "videos": videos,
        "viableVideos": [video for video in videos if video["analysis"]["actionType"] == "engage_now"],
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Normalize TikTok search or hashtag datasets into post-level goodput analysis."
    )
    parser.add_argument(
        "--input",
        help="Path to a JSON file containing dataset items. Reads stdin when omitted.",
    )
    args = parser.parse_args()

    items = load_items(args.input)
    sidecar_queries = load_sidecar_queries(args.input)
    print(json.dumps(normalize(items, sidecar_queries), indent=2))


if __name__ == "__main__":
    main()
