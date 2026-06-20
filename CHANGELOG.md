# Changelog

## 0.1.4 - 2026-06-20

- Hardened the post-level visibility gate to discard engagement-bait and hard
  self-promotional TikTok videos such as follow-farms and comment-farms.
- Added a self-check that proves a real visibility surface stays in while bait
  gets dropped.

## 0.1.3 - 2026-06-20

- Added a post-level TikTok search and hashtag normalizer so
  `visibility_leverage` runs can keep strong videos without forcing a comments
  pass first.
- Updated the skill, README, and actor notes to treat hashtag-led and
  query-led videos as valid final surfaces for audience-leverage work.

## 0.1.2 - 2026-06-20

- Fixed the `engage_now` gate so videos below the minimum external
  substantive-comment threshold no longer slip through as false positives.
- Added a tiny threshold-gate self-check for the TikTok normalizer.

## 0.1.1 - 2026-06-20

- Renamed the user-facing plugin surface to TikTok Signal Finder.
- Tightened the published contract to `raw surfaces -> engage_now -> discard`.
- Kept TikTok specific retrieval honest: creator-led and video-led first,
  query-led search only for seed discovery.

## 0.1.0 - 2026-06-17

Initial release.

- Added a standalone `tiktok-comment-discovery` skill under
  `skills/tiktok-comment-discovery/`.
- Set the v1 retrieval path to Apify-backed TikTok comment discovery using
  creator-led and video-led collection.
- Added a normalizer script so TikTok comment datasets can be grouped into
  videos plus comments before scoring.
- Added TikTok-specific filtering rules for creator self-comments, praise
  spam, parasocial chatter, and generic hype.
- Added skill-local memory scaffolding for global lessons plus domain-, URL-,
  and ICP-specific tuning.
