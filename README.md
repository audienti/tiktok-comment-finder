# TikTok Signal Finder

TikTok Signal Finder is a Codex and Claude Code plugin for turning an offer
into real TikTok videos and comment threads worth engaging now for buyer
signal or audience visibility.

It is built for comment-first signal discovery. On TikTok, the creator post is
often the supply surface and the comments are the demand surface. This plugin
is meant to work from that reality instead of pretending keyword-led post
search is the whole motion.

The optimization target is `goodput`, not raw visibility. A run only counts as
successful when it surfaces credible, target-adjacent engagement opportunities.
Visibility-only chatter does not count as success.

## What the plugin provides

- A `tiktok-comment-discovery` skill under
  `skills/tiktok-comment-discovery/`
- Comment-first query and seeding guidance under `references/`
- A TikTok-specific engagement rubric and comment-mode guide
- Skill-local memory for domain notes, URL notes, ICP notes, strategy-specific
  seed-pack notes, run-ledger notes, and comment logs
- Seed-pack memory for curated winning and losing creator clusters per offer
  plus ICP
- A helper script to resolve and scaffold memory note paths
- A helper script to normalize Apify TikTok comment datasets into grouped video
  plus comment shapes
- Codex marketplace metadata at `.codex-plugin/plugin.json`
- Claude Code marketplace metadata at `.claude-plugin/plugin.json`

## Best for

- finding comment-level buyer signal in creator audiences
- finding recommendation asks, tool confusion, and first-person pain on TikTok
- seeding brand-building around the right creator clusters
- separating creator reach from commenter intent
- learning the exact language audiences use when they need help

## What it does

The plugin adds a research skill that:

- reads an offer URL or short offer summary
- turns the offer into comment-level signal primitives
- prefers profile-led and video-led comment collection over open keyword search
- treats query-led search as seed discovery only
- uses Apify-backed TikTok comments scraping as the primary source of signal
- ranks comments by buying prediction, audience relevance, and engagement value
- drops creator self-comments by default
- keeps surfaced hits focused on direct questions and first-person pain
- suppresses thin threads with fewer than three external substantive comments
- filters praise spam, parasocial chatter, and generic hype
- classifies kept comments into `direct_buyer`, `visibility_leverage`, or `discard`
- keeps only the `engage_now` set and discards the rest
- drafts thread-aware public reply angles when the comment is worth engaging

## Retrieval contract

- The returned queue is `raw surfaces -> engage_now -> discard`.
- There is no watch bucket or maybe-later bucket in the published contract.
- On TikTok, query-led search is seed discovery only. The real motion is
  creator-led or video-led retrieval plus comment scoring.

## Runtime requirements

This plugin ships a skill. It does not bundle its own MCP server or app
connector.

It works inside Codex by using the tools already available in the current run.

### Required

- Codex plugin support with skill loading enabled
- `python3` for the bundled helper scripts
- an authenticated local `apify` CLI session or an Apify tool surface in the
  current run

### What happens without them

- without Apify tooling, the plugin can still build the offer summary, seed
  strategy, ranking framework, and likely creator hypotheses
- without live TikTok scraping, it should say that live discovery is blocked
  instead of pretending the run happened

## How it works

1. Read skill-local memory notes for domain, URL, ICP, and comment-log tuning.
2. Reuse the curated `seed_packs/` note before inventing fresh search terms.
3. Break the offer into comment-level signal patterns such as recommendation
   asks, workflow friction, tool confusion, and first-person need.
4. Build seed creator, seed video, and fallback query hypotheses.
5. Run `clockworks/tiktok-comments-scraper` in profile-led or video-led mode.
6. Normalize the dataset into grouped videos plus comment rows with thread
   viability, self-comment exclusion, and default keep or suppress decisions.
7. Rank comments, penalize praise spam and low-substance chatter, and split the
   kept set into commercial outcomes plus action types.
8. Use query-led TikTok video search only as a fallback to find new seeds when
   strong creator seeds are missing.
9. Draft casual, thread-aware replies or follow-up angles when asked.

## Usage

Example prompts:

- Find TikTok signal for `https://audienti.com/exo` and show the best videos and comments.
- Turn this offer into TikTok seed profiles, findings, and reply angles.
- Find real TikTok comments where this ICP is asking for help with the problem.
- Run TikTok comment-first industry search and engagement for this offer and tell me what I should write.

## Repository layout

```text
.codex-plugin/plugin.json
.claude-plugin/plugin.json
skills/tiktok-comment-discovery/SKILL.md
skills/tiktok-comment-discovery/assets/finding-template.md
skills/tiktok-comment-discovery/references/apify-tiktok-actors.md
skills/tiktok-comment-discovery/references/comment-modes.md
skills/tiktok-comment-discovery/references/comment-signal-framework.md
skills/tiktok-comment-discovery/references/tiktok-engagement-rubric.md
skills/tiktok-comment-discovery/scripts/normalize_apify_comment_results.py
skills/tiktok-comment-discovery/scripts/resolve_memory.py
skills/tiktok-comment-discovery/memory/README.md
skills/tiktok-comment-discovery/memory/lessons.md
skills/tiktok-comment-discovery/memory/domains/
skills/tiktok-comment-discovery/memory/icps/
skills/tiktok-comment-discovery/memory/run_ledgers/
skills/tiktok-comment-discovery/memory/seed_packs/
skills/tiktok-comment-discovery/memory/urls/
skills/tiktok-comment-discovery/memory/comments/
skills/tiktok-comment-discovery/memory/templates/
```

## Validation

```bash
python3 /Users/williamflanagan/.codex/skills/.system/plugin-creator/scripts/validate_plugin.py .
python3 /Users/williamflanagan/.codex/skills/.system/skill-creator/scripts/quick_validate.py skills/tiktok-comment-discovery
skills/tiktok-comment-discovery/scripts/resolve_memory.py --url https://example.com --icp "AI startup founders" --strategy "visibility_leverage"
python3 skills/tiktok-comment-discovery/scripts/normalize_apify_comment_results.py --input sample.json
```

The memory resolver command is a read-only smoke test when run without
`--scaffold`.

## Marketplace source

Marketplace entries can reference this repository:

```text
https://github.com/audienti/tiktok-comment-finder.git
```

## License

Copyright (c) 2026 OMALab, Inc. All rights reserved.

This plugin is not open source. Wholesale copying, redistribution, resale, or
publication of substantial portions requires prior written permission. Fair
use, short quotations, references, summaries, links, and commentary are not
limited. Attribution to OMALab, Inc. and a link to this repository are
requested when quoting or referencing the work.
