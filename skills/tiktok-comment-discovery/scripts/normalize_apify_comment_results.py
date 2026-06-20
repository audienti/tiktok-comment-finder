#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path


VIDEO_ID_RE = re.compile(r"/video/(\d+)")
CREATOR_RE = re.compile(r"tiktok\.com/@([^/]+)/video/")
ALNUM_RE = re.compile(r"[a-z0-9]")
WORD_RE = re.compile(r"[a-z0-9']+")
FIRST_PERSON_RE = re.compile(
    r"\b(i|i'm|im|i’ve|i've|me|my|mine|myself|we|we're|were|weve|we've|our|ours|us)\b"
)
SECOND_PERSON_RE = re.compile(r"\b(you|your|yours|u)\b")
QUESTION_STARTS = (
    "how ",
    "what ",
    "why ",
    "where ",
    "when ",
    "which ",
    "who ",
    "does ",
    "do ",
    "did ",
    "is ",
    "are ",
    "can ",
    "could ",
    "should ",
    "would ",
    "anyone ",
    "worth ",
    "will ",
)
PROBLEM_PATTERNS = (
    "need",
    "looking for",
    "struggling",
    "stuck",
    "can't",
    "cannot",
    "hard",
    "problem",
    "issue",
    "pain",
    "confused",
    "overwhelmed",
    "trying to",
    "don't know",
    "do not know",
    "not sure",
    "unclear",
    "waste time",
    "friction",
    "difficult",
)
RECOMMENDATION_PATTERNS = (
    "recommend",
    "recommendation",
    "what do you use",
    "what are you using",
    "which tool",
    "any tool",
    "tool for",
    "anyone know",
    "advice",
    "help",
    "worth it",
    "how do you",
    "how to",
)
SELF_PROMO_PATTERNS = (
    "dm me",
    "check my",
    "link in bio",
    "follow me",
    "follow for more",
    "contact us",
    "book a call",
    "telegram",
    "whatsapp",
    "http://",
    "https://",
    "www.",
)
LOW_SIGNAL_PATTERNS = (
    "love this",
    "great insights",
    "great post",
    "so true",
    "well said",
    "nice",
    "niceee",
    "wow",
    "lets go",
    "let's go",
    "so educative",
    "beautiful insights",
    "thanks for your insights",
    "i enjoyed listening",
    "great take",
    "amazing",
    "fire",
)


def load_items(path: str | None) -> list[dict]:
    if path:
        payload = Path(path).read_text()
    else:
        payload = sys.stdin.read()
    data = json.loads(payload or "[]")
    if not isinstance(data, list):
        raise ValueError("Expected a JSON array of Apify dataset items.")
    return [item for item in data if isinstance(item, dict)]


def pick(*values):
    for value in values:
        if value not in (None, "", [], {}):
            return value
    return None


def normalize_text(text: str) -> str:
    return " ".join((text or "").strip().lower().split())


def contains_any(text: str, patterns: tuple[str, ...]) -> bool:
    return any(pattern in text for pattern in patterns)


def word_count(text: str) -> int:
    return len(WORD_RE.findall(text))


def is_emoji_only(text: str) -> bool:
    compact = re.sub(r"\s+", "", text or "")
    return bool(compact) and not ALNUM_RE.search(compact)


def detect_direct_question(text: str, normalized_text: str) -> bool:
    return "?" in text or normalized_text.startswith(QUESTION_STARTS)


def speaker_perspective(
    is_direct_question: bool,
    has_first_person: bool,
    normalized_text: str,
) -> str:
    if is_direct_question:
        return "direct_question"
    if has_first_person:
        return "first_person_self_report"
    if SECOND_PERSON_RE.search(normalized_text):
        return "second_person_advice"
    if word_count(normalized_text) <= 6:
        return "generic_reaction"
    return "other"


def comment_type(
    is_self_promo: bool,
    is_direct_question: bool,
    has_recommendation_intent: bool,
    has_problem_signal: bool,
    is_low_signal: bool,
) -> str:
    if is_self_promo:
        return "self_promo"
    if is_direct_question:
        return "question"
    if has_recommendation_intent:
        return "recommendation_ask"
    if has_problem_signal:
        return "pain_or_problem"
    if is_low_signal:
        return "generic_reaction"
    return "discussion"


def extract_video_url(item: dict) -> str | None:
    return pick(
        item.get("videoWebUrl"),
        item.get("submittedVideoUrl"),
        item.get("input"),
    )


def extract_video_id(url: str | None) -> str | None:
    if not url:
        return None
    match = VIDEO_ID_RE.search(url)
    return match.group(1) if match else None


def extract_creator_handle(url: str | None) -> str | None:
    if not url:
        return None
    match = CREATOR_RE.search(url)
    return match.group(1) if match else None


def normalize_comment(item: dict) -> dict:
    video_url = extract_video_url(item)
    creator_handle = extract_creator_handle(video_url)
    commenter_handle = item.get("uniqueId")
    text = str(item.get("text") or "").strip()
    normalized_text = normalize_text(text)
    is_direct_question = detect_direct_question(text, normalized_text)
    has_first_person = bool(FIRST_PERSON_RE.search(normalized_text))
    has_problem_signal = contains_any(normalized_text, PROBLEM_PATTERNS)
    has_recommendation_intent = contains_any(normalized_text, RECOMMENDATION_PATTERNS)
    emoji_only = is_emoji_only(text)
    is_self_promo = contains_any(normalized_text, SELF_PROMO_PATTERNS)
    low_signal_phrase = contains_any(normalized_text, LOW_SIGNAL_PATTERNS)
    is_low_signal = emoji_only or (
        low_signal_phrase and not is_direct_question and not has_problem_signal
    )
    is_substantive = bool(
        is_direct_question
        or has_problem_signal
        or has_recommendation_intent
        or word_count(normalized_text) >= 8
    )
    is_creator_self_comment = bool(
        creator_handle
        and commenter_handle
        and creator_handle.lower() == commenter_handle.lower()
    )
    is_first_person_pain = has_first_person and (
        has_problem_signal or has_recommendation_intent or is_direct_question
    )

    exclusion_reasons = []
    if is_creator_self_comment:
        exclusion_reasons.append("creator_self_comment")
    if is_self_promo:
        exclusion_reasons.append("self_promotional")
    if emoji_only:
        exclusion_reasons.append("emoji_only")
    if is_low_signal and not emoji_only:
        exclusion_reasons.append("generic_low_signal")
    if not is_substantive:
        exclusion_reasons.append("not_substantive")
    if not (is_direct_question or is_first_person_pain):
        exclusion_reasons.append("not_direct_question_or_first_person_pain")

    signal_flags = []
    if is_direct_question:
        signal_flags.append("direct_question")
    if has_first_person:
        signal_flags.append("first_person")
    if has_problem_signal:
        signal_flags.append("problem_signal")
    if has_recommendation_intent:
        signal_flags.append("recommendation_intent")
    if is_substantive:
        signal_flags.append("substantive")

    keep_by_default = not exclusion_reasons

    return {
        "id": str(pick(item.get("cid"), item.get("id"), video_url, item.get("text", "")[:80])),
        "videoUrl": video_url,
        "videoId": extract_video_id(video_url),
        "creatorHandle": creator_handle,
        "text": text,
        "createdAt": pick(item.get("createTimeISO"), item.get("createTime")),
        "likeCount": item.get("diggCount"),
        "likedByAuthor": bool(item.get("likedByAuthor")),
        "pinnedByAuthor": bool(item.get("pinnedByAuthor")),
        "parentCommentId": item.get("repliesToId"),
        "replyCount": item.get("replyCommentTotal"),
        "isReply": item.get("repliesToId") not in (None, ""),
        "commenterId": str(item.get("uid")) if item.get("uid") is not None else None,
        "commenterHandle": commenter_handle,
        "avatarThumbnail": item.get("avatarThumbnail"),
        "sourceInput": item.get("input"),
        "analysis": {
            "speakerPerspective": speaker_perspective(
                is_direct_question=is_direct_question,
                has_first_person=has_first_person,
                normalized_text=normalized_text,
            ),
            "commentType": comment_type(
                is_self_promo=is_self_promo,
                is_direct_question=is_direct_question,
                has_recommendation_intent=has_recommendation_intent,
                has_problem_signal=has_problem_signal,
                is_low_signal=is_low_signal,
            ),
            "wordCount": word_count(normalized_text),
            "isCreatorSelfComment": is_creator_self_comment,
            "isExternalComment": not is_creator_self_comment,
            "isDirectQuestion": is_direct_question,
            "hasFirstPerson": has_first_person,
            "hasProblemSignal": has_problem_signal,
            "hasRecommendationIntent": has_recommendation_intent,
            "isEmojiOnly": emoji_only,
            "isLowSignal": is_low_signal,
            "isSelfPromotional": is_self_promo,
            "isSubstantive": is_substantive,
            "isFirstPersonPain": is_first_person_pain,
            "keepByDefault": keep_by_default,
            "isGoodputCandidate": keep_by_default,
            "signalFlags": signal_flags,
            "exclusionReasons": exclusion_reasons,
        },
    }


def comment_signature(comment: dict) -> str:
    return "::".join(
        [
            str(comment.get("videoUrl") or ""),
            str(comment.get("commenterHandle") or "").lower(),
            normalize_text(str(comment.get("text") or "")),
            str(bool(comment.get("isReply"))).lower(),
        ]
    )


def ratio(numerator: int, denominator: int) -> float | None:
    if denominator <= 0:
        return None
    return round(numerator / denominator, 4)


def classify_video_outcome(
    *,
    kept_comment_count: int,
    external_substantive_comment_count: int,
) -> str:
    if kept_comment_count > 0:
        return "direct_buyer"
    if external_substantive_comment_count > 0:
        return "visibility_leverage"
    return "discard"


def choose_video_action(
    *,
    commercial_path: str,
    kept_comment_count: int,
    external_substantive_comment_count: int,
    min_external_substantive_comments: int,
) -> str:
    if (
        commercial_path == "discard"
        or kept_comment_count == 0
        or external_substantive_comment_count < min_external_substantive_comments
    ):
        return "discard"
    return "engage_now"


def build_tuning_diagnostics(summary: dict, input_counts: dict[str, int]) -> dict:
    total_items = int(summary.get("totalItems", 0))
    video_count = int(summary.get("videoCount", 0))
    goodput_thread_count = int(summary.get("goodputOpportunityCount", 0))
    external_comment_count = int(summary.get("externalCommentCount", 0))
    external_substantive_count = int(summary.get("externalSubstantiveCommentCount", 0))
    kept_comment_count = int(summary.get("keptCommentCount", 0))
    creator_self_comment_count = int(summary.get("creatorSelfCommentCount", 0))
    low_signal_comment_count = int(summary.get("lowSignalCommentCount", 0))
    self_promotional_comment_count = int(summary.get("selfPromotionalCommentCount", 0))
    direct_question_count = int(summary.get("directQuestionCount", 0))
    first_person_pain_count = int(summary.get("firstPersonPainCount", 0))
    seed_count = len(input_counts)

    actionable_signal_count = direct_question_count + first_person_pain_count
    visibility_only_comment_count = max(0, external_substantive_count - kept_comment_count)
    rates = {
        "goodputThreadRate": ratio(goodput_thread_count, video_count),
        "externalSubstantiveRate": ratio(external_substantive_count, external_comment_count),
        "goodputCommentRate": ratio(kept_comment_count, external_substantive_count),
        "lowSignalRate": ratio(low_signal_comment_count, total_items),
        "selfCommentRate": ratio(creator_self_comment_count, total_items),
        "selfPromotionalRate": ratio(self_promotional_comment_count, total_items),
        "commentsPerSeed": ratio(total_items, seed_count),
        "goodputSignalsPerSeed": ratio(actionable_signal_count, seed_count),
        "visibilityOnlyRate": ratio(visibility_only_comment_count, external_substantive_count),
    }

    if goodput_thread_count > 0:
        primary_failure_mode = "productive"
        spend_decision = "continue_with_known_good_seeds"
        next_actions = [
            "Expand from the viable creator cluster before testing new queries.",
            "Log the winning creator or video in the seed pack and keep engaging where the audience stays relevant.",
        ]
    elif total_items == 0:
        primary_failure_mode = "no_comment_volume"
        spend_decision = "pause_and_change_seed_source"
        next_actions = [
            "Do not burn more comment runs on the same seeds.",
            "Refresh the seed pack with new creator clusters before another comments pass.",
        ]
    elif creator_self_comment_count >= max(1, round(total_items * 0.4)):
        primary_failure_mode = "creator_self_comment_dominance"
        spend_decision = "retune_to_external_discussion_clusters"
        next_actions = [
            "Avoid creator-heavy threads where the author carries the discussion.",
            "Prefer creators whose audiences debate, ask questions, or compare tools in comments.",
        ]
    elif external_substantive_count < int(summary.get("minExternalSubstantiveComments", 3)):
        primary_failure_mode = "thin_discussion"
        spend_decision = "switch_to_higher-discussion-seeds"
        next_actions = [
            "Keep the topic, but swap the seed source to creators with denser comment sections.",
            "Do not lower the thread threshold until a better creator cluster has been tested.",
        ]
    elif kept_comment_count == 0 and external_substantive_count > 0:
        primary_failure_mode = "visibility_without_goodput"
        spend_decision = "change_lane_or_question_family"
        next_actions = [
            "Do not count this as success. The thread has visibility but no credible engagement opportunity.",
            "Retune toward recommendation asks, evaluation questions, or operational pain rather than broad founder discourse.",
        ]
    elif low_signal_comment_count >= max(3, round(total_items * 0.35)):
        primary_failure_mode = "low_signal_audience"
        spend_decision = "avoid_this_creator_cluster"
        next_actions = [
            "Mark this creator cluster as noisy in the seed pack.",
            "Shift toward operators or educators whose audiences ask implementation questions.",
        ]
    else:
        primary_failure_mode = "seed_mismatch"
        spend_decision = "retune_seeds_before_more_spend"
        next_actions = [
            "The topic may be right, but these seeds are not producing buying-adjacent discussion.",
            "Refresh the seed pack before another comment scrape.",
        ]

    stop_loss_triggered = goodput_thread_count == 0 and (
        seed_count >= 2 or total_items >= 20 or external_substantive_count >= 8
    )

    if stop_loss_triggered and primary_failure_mode != "productive":
        next_actions.append(
            "Stop spending on more passes from the same lane until the seed pack or lane changes."
        )

    return {
        "seedCount": seed_count,
        "goodputCommentCount": kept_comment_count,
        "goodputThreadCount": goodput_thread_count,
        "visibilityOnlyCommentCount": visibility_only_comment_count,
        "primaryFailureMode": primary_failure_mode,
        "spendDecision": spend_decision,
        "stopLossTriggered": stop_loss_triggered,
        "rates": rates,
        "nextActions": next_actions,
    }


def build_run_ledger(summary: dict, tuning: dict) -> dict:
    query_count = 0
    seed_count = tuning["seedCount"]
    scraped_thread_count = summary["videoCount"]
    external_discussion_count = summary["externalSubstantiveThreadCount"]
    goodput_thread_count = tuning["goodputThreadCount"]
    goodput_comment_count = tuning["goodputCommentCount"]
    return {
        "queryCount": query_count,
        "seedCount": seed_count,
        "scrapedThreadCount": scraped_thread_count,
        "externalSubstantiveDiscussionCount": external_discussion_count,
        "goodputOpportunityCount": goodput_thread_count,
        "goodputCommentCount": goodput_comment_count,
        "postedEngagementCount": 0,
        "primaryFailureMode": tuning["primaryFailureMode"],
        "markdownRow": (
            "| YYYY-MM-DD | "
            f"{query_count} | {seed_count} | {scraped_thread_count} | {external_discussion_count} | "
            f"{goodput_thread_count} | 0 | {tuning['primaryFailureMode']} | "
            f"goodput comments={goodput_comment_count}; replace with live notes |"
        ),
    }


def normalize(items: list[dict], min_external_substantive_comments: int = 3) -> dict:
    videos: dict[str, dict] = {}
    input_counts = Counter()

    for item in items:
        normalized = normalize_comment(item)
        video_url = normalized["videoUrl"] or "unknown"
        input_counts[str(item.get("input") or "unknown")] += 1

        video_entry = videos.setdefault(
            video_url,
            {
                "videoUrl": normalized["videoUrl"],
                "videoId": normalized["videoId"],
                "creatorHandle": normalized["creatorHandle"],
                "submittedVideoUrl": item.get("submittedVideoUrl"),
                "sourceInput": item.get("input"),
                "comments": [],
            },
        )
        video_entry["comments"].append(normalized)

    grouped_videos = []
    unique_commenters = set()
    top_level_count = 0
    reply_count = 0
    dropped_duplicate_count = 0
    viable_video_count = 0
    external_comment_count = 0
    external_substantive_count = 0
    kept_comment_count = 0
    creator_self_comment_count = 0
    low_signal_count = 0
    self_promo_count = 0
    direct_question_count = 0
    first_person_pain_count = 0
    visibility_only_comment_count = 0

    for video in videos.values():
        raw_comments = sorted(
            video["comments"],
            key=lambda comment: str(comment.get("createdAt") or ""),
        )
        comments = []
        seen_signatures = set()
        for comment in raw_comments:
            signature = comment_signature(comment)
            if signature in seen_signatures:
                dropped_duplicate_count += 1
                continue
            seen_signatures.add(signature)
            comments.append(comment)

        kept_comments = []
        for comment in comments:
            handle = comment.get("commenterHandle")
            if handle:
                unique_commenters.add(handle)
            if comment.get("isReply"):
                reply_count += 1
            else:
                top_level_count += 1
            analysis = comment.get("analysis") or {}
            if analysis.get("isExternalComment"):
                external_comment_count += 1
            if analysis.get("isCreatorSelfComment"):
                creator_self_comment_count += 1
            if analysis.get("isLowSignal"):
                low_signal_count += 1
            if analysis.get("isSelfPromotional"):
                self_promo_count += 1
            if analysis.get("isDirectQuestion"):
                direct_question_count += 1
            if analysis.get("isFirstPersonPain"):
                first_person_pain_count += 1
            is_external_substantive = bool(
                analysis.get("isExternalComment")
                and analysis.get("isSubstantive")
                and not analysis.get("isLowSignal")
                and not analysis.get("isSelfPromotional")
            )
            if is_external_substantive:
                external_substantive_count += 1
            if analysis.get("keepByDefault"):
                kept_comment_count += 1
                kept_comments.append(comment)
            elif is_external_substantive:
                visibility_only_comment_count += 1

        video_external_comment_count = sum(
            1 for comment in comments if (comment.get("analysis") or {}).get("isExternalComment")
        )
        video_external_substantive_count = sum(
            1
            for comment in comments
            if (
                (comment.get("analysis") or {}).get("isExternalComment")
                and (comment.get("analysis") or {}).get("isSubstantive")
                and not (comment.get("analysis") or {}).get("isLowSignal")
                and not (comment.get("analysis") or {}).get("isSelfPromotional")
            )
        )
        commercial_path = classify_video_outcome(
            kept_comment_count=len(kept_comments),
            external_substantive_comment_count=video_external_substantive_count,
        )
        action_type = choose_video_action(
            commercial_path=commercial_path,
            kept_comment_count=len(kept_comments),
            external_substantive_comment_count=video_external_substantive_count,
            min_external_substantive_comments=min_external_substantive_comments,
        )
        passes_thread_threshold = action_type != "discard"
        if passes_thread_threshold:
            viable_video_count += 1
        suppression_reasons = []
        if action_type == "discard" and video_external_substantive_count < min_external_substantive_comments:
            suppression_reasons.append("thin_external_substantive_thread")
        if action_type == "discard" and not kept_comments:
            suppression_reasons.append("no_direct_question_or_first_person_pain")
        grouped_videos.append(
            {
                **video,
                "commentCount": len(comments),
                "topLevelCommentCount": sum(1 for c in comments if not c.get("isReply")),
                "replyCount": sum(1 for c in comments if c.get("isReply")),
                "droppedDuplicateCount": len(raw_comments) - len(comments),
                "externalCommentCount": video_external_comment_count,
                "externalSubstantiveCommentCount": video_external_substantive_count,
                "keptCommentCount": len(kept_comments),
                "commercialClass": commercial_path,
                "actionType": action_type,
                "passesThreadThreshold": passes_thread_threshold,
                "suppressionReasons": suppression_reasons,
                "keptComments": kept_comments,
                "comments": comments,
            }
        )

    grouped_videos.sort(key=lambda video: video["commentCount"], reverse=True)

    input_count_map = dict(input_counts)

    summary = {
        "totalRawItems": len(items),
        "totalItems": sum(video["commentCount"] for video in grouped_videos),
        "droppedDuplicateCount": dropped_duplicate_count,
        "videoCount": len(grouped_videos),
        "viableVideoCount": viable_video_count,
        "externalSubstantiveThreadCount": sum(
            1 for video in grouped_videos if video["externalSubstantiveCommentCount"] > 0
        ),
        "suppressedVideoCount": sum(1 for video in grouped_videos if video["actionType"] == "discard"),
        "uniqueCommenters": len(unique_commenters),
        "externalCommentCount": external_comment_count,
        "externalSubstantiveCommentCount": external_substantive_count,
        "keptCommentCount": kept_comment_count,
        "goodputCommentCount": kept_comment_count,
        "creatorSelfCommentCount": creator_self_comment_count,
        "lowSignalCommentCount": low_signal_count,
        "selfPromotionalCommentCount": self_promo_count,
        "directQuestionCount": direct_question_count,
        "firstPersonPainCount": first_person_pain_count,
        "visibilityOnlyCommentCount": visibility_only_comment_count,
        "topLevelCommentCount": top_level_count,
        "replyCount": reply_count,
        "minExternalSubstantiveComments": min_external_substantive_comments,
        "inputCounts": input_count_map,
        "goodputOpportunityCount": sum(1 for video in grouped_videos if video["actionType"] == "engage_now"),
        "directBuyerCount": sum(
            1
            for video in grouped_videos
            if video["commercialClass"] == "direct_buyer" and video["actionType"] == "engage_now"
        ),
        "visibilityLeverageCount": sum(
            1
            for video in grouped_videos
            if video["commercialClass"] == "visibility_leverage" and video["actionType"] == "engage_now"
        ),
        "engageNowCount": sum(1 for video in grouped_videos if video["actionType"] == "engage_now"),
        "deepenNowCount": 0,
        "discardCount": sum(1 for video in grouped_videos if video["actionType"] == "discard"),
    }

    tuning = build_tuning_diagnostics(summary, input_count_map)

    return {
        "summary": summary,
        "tuning": tuning,
        "runLedger": build_run_ledger(summary, tuning),
        "videos": grouped_videos,
        "viableVideos": [video for video in grouped_videos if video["passesThreadThreshold"]],
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Group Apify TikTok comment dataset items into videos plus normalized comments."
    )
    parser.add_argument(
        "--input",
        help="Path to a JSON file containing dataset items. Reads stdin when omitted.",
    )
    parser.add_argument(
        "--min-external-substantive-comments",
        type=int,
        default=3,
        help="Minimum external substantive comments required for a thread to stay reviewable.",
    )
    args = parser.parse_args()

    items = load_items(args.input)
    print(
        json.dumps(
            normalize(items, min_external_substantive_comments=args.min_external_substantive_comments),
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
