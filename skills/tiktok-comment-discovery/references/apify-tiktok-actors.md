# Apify TikTok Actor Notes

Use this file to verify the live actor schemas before running TikTok comment
discovery.

These notes were grounded against live `apify` CLI checks on 2026-06-17.

## Primary Actor

### 1. Comment Collection

Actor:

```text
clockworks/tiktok-comments-scraper
```

Purpose:

- scrape comments from specific TikTok videos
- scrape comments from recent or popular videos on specific TikTok profiles
- collect replies when needed

Verify schema:

```bash
apify actors info clockworks/tiktok-comments-scraper --input
```

Key input fields observed live:

- `postURLs`
- `commentsPerPost`
- `topLevelCommentsPerPost`
- `maxRepliesPerComment`
- `profiles`
- `resultsPerPage`
- `profileScrapeSections`
- `profileSorting`
- `oldestPostDateUnified`
- `newestPostDate`
- `excludePinnedPosts`

Profile-led default:

```json
{
  "profiles": ["example_creator"],
  "resultsPerPage": 5,
  "commentsPerPost": 40,
  "profileSorting": "latest",
  "oldestPostDateUnified": "30 days",
  "excludePinnedPosts": true
}
```

Video-led default:

```json
{
  "postURLs": [
    "https://www.tiktok.com/@example/video/1234567890123456789"
  ],
  "commentsPerPost": 40,
  "maxRepliesPerComment": 2
}
```

Observed live output shape:

- `videoWebUrl`
- `submittedVideoUrl`
- `cid`
- `createTime`
- `createTimeISO`
- `text`
- `diggCount`
- `likedByAuthor`
- `pinnedByAuthor`
- `repliesToId`
- `replyCommentTotal`
- `uid`
- `uniqueId`

Notes from the live schema and output checks:

- One live run on 2026-06-17 succeeded but returned `0` comments for a
  low-comment video. That is a real edge case, not necessarily a bad actor.
- A second live run on 2026-06-17 against
  `https://www.tiktok.com/@hair4daze2/video/7643448027163774226`
  returned `5` comments and confirmed the flat comment-row output shape.
- `repliesToId=null` marks top-level comments.
- `repliesToId=<cid>` marks replies.
- `replyCommentTotal` is useful for deciding whether to deepen replies later.

Typical call flow:

```bash
apify call clockworks/tiktok-comments-scraper --input-file input.json --silent --json
apify datasets get-items <datasetId> > comments.json
python3 scripts/normalize_apify_comment_results.py --input comments.json
```

## Seed Discovery Fallback

### 2. Video Search For New Seeds

Actor:

```text
powerai/tiktok-videos-search-scraper
```

Purpose:

- discover candidate videos when strong seed creators are missing
- discover fresh creator clusters around a problem or category

Verify schema:

```bash
apify actors info powerai/tiktok-videos-search-scraper --input
```

Key input fields observed live:

- `keywords`
- `maxResults`
- `region`
- `publish_time`
- `sort_type`

Seed-search default:

```json
{
  "keywords": "first customers founder",
  "maxResults": 20,
  "publish_time": 30,
  "sort_type": 3,
  "region": "US"
}
```

Notes from the live checks:

- This actor is useful for finding creators and videos, not for finding the
  strongest signal directly.
- The returned videos are often creator content, clips, or advice. The real
  audience signal is usually in the comments.
- Use this actor only to seed the next comment scrape.

## Search Strategy Implications

- Profile-led comment collection should be the default.
- Video-led comment collection is best when a specific TikTok already looks
  promising.
- Query-led video search is a fallback for seed discovery, not the primary
  discovery layer.
- Comments matter more than captions for this motion.
- Generic praise should not outrank first-person questions or recommendation
  asks.
