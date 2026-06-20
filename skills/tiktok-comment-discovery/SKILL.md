---
name: tiktok-comment-discovery
description: Use when the user asks to find TikTok signal, audience questions, creator-thread signal, or public reply opportunities for an offer, product, or ICP.
---

# TikTok Signal Discovery

Convert an offer into ranked TikTok comment threads that reveal real audience
intent, pain, and engagement opportunities.

The objective is `goodput`: credible, target-adjacent engagement opportunities
per run. Do not optimize for raw visibility, broad chatter, or creator reach
alone.

## Use This Skill To Produce

- A compact summary of the offer, ICP, and likely audience language
- A seed strategy across creators, videos, and fallback keyword search
- Reusable seed-pack memory so winning and losing creator clusters persist for
  each offer plus ICP
- One or more bounded Apify runs using TikTok comments collection
- Ranked comments with signal strength, fit, audience context, and a reply
  angle
- A track split across base direct-demand retrieval and additive
  visibility-leverage retrieval
- An outcome split across `direct_buyer`, `visibility_leverage`, or `discard`
- A surface split across `buyer_authored`, `competitor_audience`,
  `creator_audience`, `community_audience`, or `partner_audience`

## Inputs

- Prefer an offer URL. If absent, use a short offer description.
- Optional: ICP, seed creators, seed videos, excluded creator types, time
  window, spend cap, or whether to include replies.

## Brand-Building Frame

- Treat this skill as a recurring brand-building and audience-learning system,
  not a one-shot buyer export.
- Visibility-only threads only count when they are credible visibility-leverage engagement opportunities, not passive chatter.
- Dedupe exact comments and repeated rows, not creators forever.
- Repeated appearances from the same creator cluster can be good if the
  audience keeps exposing fresh intent.
- Classify kept hits into repeat status:
- `net_new`
- `known_good_repeat`
- `new_voice_in_known_cluster`
- `already_engaged_surface`
- Penalize repetition only when it is the same praise spam, parasocial chatter,
  or low-substance noise.

## Rules

- Before building queries, inspect skill-local memory under `memory/domains/`,
  `memory/urls/`, `memory/icps/`, `memory/seed_packs/`, and
  `memory/comments/` when an ICP is present.
- Review `memory/lessons.md` first for global rules learned across prior runs.
- Treat `memory/domains/` as reusable domain tuning and `memory/urls/` as
  offer- or page-specific tuning.
- Treat `memory/icps/` as the highest-signal note for an exact `offer + buyer
  lens` pairing.
- Treat `memory/seed_packs/` as the source of truth for curated winning seeds,
  losing seeds, and search-refresh rules for an exact offer plus ICP pairing.
- Treat `memory/comments/` as the public engagement log so the skill does not
  repeat the same angle in the same cluster.
- Separate `strategy` from `surface_family`.
- Strategy answers `why this is worth engaging commercially`.
- Surface family answers `whose authored surface or audience produced the
  signal`.
- Use `buyer_authored` for direct operator or buyer surfaces and the other
  surface families for competitor, creator, community, or partner audiences.
- Reuse stable tuning from memory unless fresh live results contradict it.
- Treat this as industry search and engagement. `direct_buyer` is one lane,
  not the whole system.
- Never let competitor, influencer, partner, or adjacent-offer surface
  tracking replace direct pain, topic, symptom, or recommendation retrieval.
- A full run should usually keep one base direct-demand track such as
  `direct_buyer + buyer_authored`, then add one or more visibility-leverage
  tracks such as `visibility_leverage + creator_audience` or
  `visibility_leverage + competitor_audience`.
- The top-level question is not `is this a relevant creator`. The top-level
  question is `is this comment predictive that this person or audience would
  care about what we sell`.
- On TikTok, the creator post is often the visibility surface and the comments
  are often the intent layer. Default to comment-first analysis for
  `direct_buyer`, but let the root post qualify on its own for
  `visibility_leverage` when the surface is strong.
- Prefer profile-led or video-led comment collection over open keyword search.
- Use hashtag-led or query-led video search to refresh seeds, or as a final
  surface when the goal is `visibility_leverage` and the root post itself is
  good enough to engage.
- When the strategy is `visibility_leverage`, prefer
  seeded named competitors, creators, consultants, communities, or partners
  before widening into query-led discovery.
- Treat query-led or hashtag-led search as seed discovery for `direct_buyer`
  lanes. For `visibility_leverage`, a strong root post can be a final surface
  even before comment deepening.
- Search for first-person pain, recommendation asks, tool questions, workflow
  friction, confusion, and aspiration gaps, not just category keywords.
- Separate `creator fit` from `commenter fit`. The creator can be low direct
  buyer fit while the commenters are highly useful.
- First-person self-report and direct questions are usually the strongest
  comment-level signals.
- Drop creator self-comments by default.
- Keep hits by default only when they are direct questions or first-person pain
  signals after low-signal and self-promo filters.
- Short comments can still be strong signal if they clearly expose intent.
- Generic praise, emoji-only reactions, congratulation spam, and parasocial
  chatter should not outrank substantive comments.
- Suppress threads with fewer than three external substantive comments or zero
  actionable comments after filtering.
- Always report the real seed shape used: profile-led, video-led, hashtag-led,
  or query-led.
- If an ICP is provided, use it as a scoring prior, not a hard gate.
- Report whether each kept hit is `net new`, `repeat from known-good cluster`,
  or `already engaged in this cluster`.
- Classify each kept comment by `speaker perspective`, `comment type`, and
  `commercial class`.
- Use this speaker-perspective guide:
- `first_person_self_report`
- `direct_question`
- `second_person_advice`
- `generic_reaction`
- `parasocial_or_social`
- Public replies in crowded creator threads can look opportunistic. Use them
  only when the comment clearly invites a useful answer.
- The returned queue is `raw surfaces -> engage_now -> discard`.
- There is no watch bucket, `deepen_now`, or maybe-later bucket in the
  published contract. If it is not worth engaging now, discard it.
- When asked for a reply, write a comment-specific reply that references the
  actual comment and gives real help. Do not generate generic example replies.
- Do not reuse the same reply angle against the same author, video, or creator
  cluster when the comment log shows it was already used recently.
- Before drafting a reply, classify the thread using
  `references/comment-modes.md`.
- Replies should sound like a practitioner, not a marketer: casual, concrete,
  and useful.
- Prefer 1-3 short paragraphs over one dense block.
- Avoid em dashes, semicolons, and colon-heavy phrasing in drafted replies.
- Prefer plainspoken wording over compressed, high-density phrasing.
- Verify the live Actor schema before running the scraper.
- Prefer the Apify tool surface when it is available in the current run.
- Otherwise use an authenticated `apify` CLI session.
- Use the result template in `assets/finding-template.md`.

## Workflow

1. Inspect memory.
   - Read `memory/lessons.md` first.
   - Resolve the base direct-demand track first.
   - Then resolve additive surface tracks one by one so buyer-authored pain
     priors and audience-surface priors stay separate.
   - If a URL is available, run
     `python3 scripts/resolve_memory.py --url "<offer_url>" --icp "<icp>" --strategy "<strategy>" --surface-family "<surface_family>" --scaffold`
     when an ICP is present, otherwise omit `--icp`.
   - Use the script output to find the matching domain note, URL note, ICP
     note, seed-pack note, and comment note.
   - Treat these notes as priors, not truth. Live results can override them.
   - Reuse the curated seed-pack before inventing new query-led seed ideas.

2. Read the offer.
   - Open the URL or inspect the provided summary.
   - Extract: ICP, promised outcome, broken alternatives, costly symptoms,
     urgency triggers, named tools, and adjacent creator or influencer
     ecosystems.

3. Translate the offer into comment-level signal primitives.
   - Build 3-6 concrete situations that would make a commenter ask for help,
     expose pain, or request recommendations.
   - Build the phrases people would write when they are stuck, shopping, or
     comparing.
   - Build adjacent question patterns, tool-ask patterns, and workflow-friction
     patterns.
   - If an ICP is given, extract the strongest observable proxies: job words,
     business clues, creator-type clues, self-description clues, and urgency
     triggers.
   - Use `references/comment-signal-framework.md`.

4. Build the seed strategy.
   - Start from `memory/seed_packs/` when a matching offer plus ICP pack
     exists.
   - Build the retrieval stack in this order:
   - base direct-demand track: comment-level pain, topic, recommendation, and
     workflow-friction retrieval from likely buyer-authored or buyer-adjacent
     surfaces
   - additive visibility-leverage tracks: competitors, influencers, consultants,
     communities, partners, or adjacent offers speaking to the same audience
   - Do not drop the base direct-demand track just because a surface track
     exists.
   - Build a surface map before refreshing seeds:
   - `buyer_authored`: buyers or operators showing their own situation
   - `competitor_audience`: competitor creators or vendors with overlapping
     buyer audiences
   - `creator_audience`: educators, creators, consultants, or advisors
   - `community_audience`: niche communities or adjacent audience clusters
   - `partner_audience`: implementation, tooling, or service partners
   - If the motion is `visibility_leverage`, start from
     named surface seeds first and only then widen into query-led discovery.
   - Prefer profile-led seeds first:
   - creators who teach the workflow
   - operators who post lived examples
   - niche vendors whose audiences likely ask tool questions
   - adjacent communities or category educators
   - Use video-led seeds when the user already has specific TikTok URLs.
   - Use query-led video search only when strong seed creators are missing, or
     when the motion is explicit post-level `visibility_leverage`.

5. Choose the collection shape.
   - Profile-led defaults:
   - actor: `clockworks/tiktok-comments-scraper`
   - `profiles=[...]`
   - `resultsPerPage=3` to `10`
   - `commentsPerPost=20` to `100`
   - `profileSorting="latest"` by default
   - `oldestPostDateUnified="30 days"` or tighter when freshness matters
   - `excludePinnedPosts=true` when pinned videos are off-theme
   - Video-led defaults:
   - actor: `clockworks/tiktok-comments-scraper`
   - `postURLs=[...]`
   - `commentsPerPost=20` to `100`
   - `maxRepliesPerComment=0` to `5`
   - Hashtag-led visibility defaults:
   - actor: `clockworks/tiktok-hashtag-scraper`
   - `hashtags=[...]`
   - `resultsPerPage=5` to `30`
   - normalize with
     `python3 scripts/normalize_apify_search_results.py --input <dataset.json>`
   - Query-led discovery or visibility defaults:
   - actor: `powerai/tiktok-videos-search-scraper`
   - `keywords=<query>`
   - `maxResults=20` to `40`
   - `publish_time=30`
   - `sort_type=3`
   - `region="US"` when geography matters
   - For `direct_buyer`, shortlist the best videos and rerun comments
     collection on those videos.
   - For `visibility_leverage`, a strong query-led video can be returned
     directly after post-level normalization.

6. Run the Actor.
   - Fetch schema and confirm any field changes against
     `references/apify-tiktok-actors.md`.
   - If the Apify tool surface is available:
   - use the equivalent actor-details, actor-run, and dataset-items flow
   - keep the first pass bounded with a small spend cap when supported
   - If the Apify tool surface is not available but the `apify` CLI is
     authenticated:
   - run
     `apify actors info clockworks/tiktok-comments-scraper --input`
     to confirm the primary schema
   - save the actor input JSON to a local file
   - For comment-led runs:
   - run
     `apify call clockworks/tiktok-comments-scraper --input-file <input.json> --silent --json`
   - inspect the returned run metadata and fetch items with
     `apify datasets get-items <datasetId>`
   - save dataset items to a local JSON file
   - run
     `python3 scripts/normalize_apify_comment_results.py --input <dataset.json> --min-external-substantive-comments 3`
   - For hashtag-led or query-led post runs:
   - verify the actor schema
   - fetch items
   - run
     `python3 scripts/normalize_apify_search_results.py --input <dataset.json>`
   - If neither path exists, say that live TikTok scraping is blocked and stop
     instead of pretending the run happened.

7. Rank and filter.
   - Start with hard exclusions:
   - creator self-comments
   - generic congratulations or praise with no problem signal
   - emoji-only or one-word reactions
   - creator-fan chatter unrelated to the offer
   - inside jokes or purely social comments
   - creator self-replies unless the reply adds useful context
   - self-promotional comments
   - threads with fewer than three external substantive comments
   - Then classify each surviving comment on:
   - `comment type`
   - `speaker perspective`
   - `commercial class`
   - `repeat status`
   - Then score each surviving comment on:
   - offer relevance
   - comment-level ICP fit
   - commenter-level buyer likelihood
   - first-person specificity
   - recommendation or evaluation intent
   - workflow pain
   - urgency
   - creator-audience relevance
   - engagement opportunity
   - buying prediction
   - visibility value
   - Use explicit evidence only: the comment text, creator context, commenter
     handle or profile clues, tool mentions, and question structure.
   - Up-rank:
   - direct questions
   - first-person self-report
   - recommendation asks
   - comments that reveal a failed workflow or missing capability
   - comments whose wording sounds like a real buying or implementation problem
   - Down-rank:
   - praise
   - status celebration with no need signal
   - generic inspiration comments
   - parasocial reactions
   - comment patterns that are obviously copied or spammy

8. Present the findings.
   - Use the structure in `assets/finding-template.md`.
   - State whether the run was profile-led, video-led, or query-led.
   - Show the seed creators or seed videos used.
   - Show whether those seeds came from a curated seed pack or from a fresh
     query-led refresh pass.
   - Report the outcome split clearly so direct-buyer and visibility-leverage do
     not get blended together.
   - Report the track split clearly so direct pain/topic opportunities stay
     separate from competitor, influencer, and audience-surface opportunities.
   - Report the surface split clearly so buyer-authored, competitor, creator,
     community, and partner motions do not get blended together.
   - Call out how many threads were suppressed for being thin, noisy, or
     self-comment heavy.
   - Include the creator context, commenter context, comment text, why it is
     predictive, the surface family, the repeat status, the action type,
     and a suggested reply or follow-up angle.
   - If the user asks for a reply, provide a concrete draft for the
     highest-priority comments.
   - Note the `comment mode` used for each drafted reply when it affects tone
     or structure.

9. Update memory.
   - Update `memory/lessons.md` when a lesson should apply across domains and
     future offers.
   - Update the domain note when the learning is reusable across the company or
     category.
   - Update the URL note when the learning depends on a specific page, wedge,
     ICP, or offer framing.
   - Update the ICP note when the learning depends on a specific buyer lens.
   - Update the seed-pack note when a creator, query family, or surface family
     should be kept, avoided, or only used for refresh discovery.
   - Update the comment note when a reply is drafted, posted, edited, ignored,
     or gets a meaningful response.
   - Record what worked, what drifted, which creators or creator clusters were
     productive, and which comment patterns were useful versus repetitive noise.

10. Iterate only after reviewing pass 1.
    - Expand from known-good creators and creator clusters before inventing a
      fully new query set.
    - Use query-led search only when you need to refresh the seed map.
    - Deepen replies only after the comment-level pattern is proven.

## Deliverable Format

- `Offer summary`: ICP, outcome, predictive conditions, triggers
- `Seed strategy`: profile-led, video-led, or query-led plan
- `Seed pack`: resolved seed-pack path plus curated keeps, avoids, and refresh
  rules
- `Run config`: the actor input actually used
- `Track split`: counts for `direct_demand` and `visibility_leverage`
- `Outcome split`: counts for `direct_buyer`, `visibility_leverage`, and `discard`
- `Surface split`: counts for `buyer_authored`, `competitor_audience`,
  `creator_audience`, `community_audience`, and `partner_audience`
- `Goodput`: counts and rates for goodput comments, goodput threads, and
  visibility-only comments that did not become credible engagement
  opportunities
- `Findings`: ranked list from `assets/finding-template.md`, including
  `comment type`, `speaker perspective`, `commercial class`, `surface family`,
  `repeat status`, `action type`, `comment fit`, `commenter fit`, `buyer confidence`, and any
  exclusion or noise flags
- `Suppressed threads`: threads dropped for low volume, self-comment dominance,
  or lack of direct-question or first-person pain signal
- `Action`: for each kept hit, include `action type` and, when
  requested, a concrete draft reply or follow-up angle
- `Comment tracking`: the resolved comment note path and any entries that
  should be added or updated
- `Memory updates`: note files created or updated, and the main tuning captured
- `Next moves`: best creators to reuse as seeds, best query-led seed
  expansions, or follow-up on threads where we already posted
