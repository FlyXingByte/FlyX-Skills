---
name: viral-ai-blogger-voiceover
description: Generate and iteratively optimize short-form spoken video copy for a real-person AI blogger or creator, especially when the user gives a rough idea and wants stronger fan attraction, higher completion rate, a sharp 3-second hook, slightly non-mainstream but still defensible viewpoints, multi-reviewer critique, optional Gemini fact-checking for freshness-sensitive claims, and Claude CLI final-polish optimization, with final delivery in 15s, 45s, or 90s formats. Use when the user wants optimized talking-head scripts, AI news commentary, AI workplace sharing, product opinion videos, personal-brand voiceovers, video descriptions, and hashtag sets including #非星科技 plus one most important audience-routing tag.
metadata:
  openclaw:
    requires:
      bins: [gemini, claude]
---

# Viral AI Blogger Voiceover

## Overview
Turn a rough idea into a higher-retention talking-head script for a real-person creator. Optimize for follower growth, watch-through, clarity, emotional pull, and platform distribution without sounding fake, overhyped, or empty.

## Core Goal
Produce spoken scripts that:
- grab attention in the first 3 seconds
- create enough tension or curiosity to keep people watching
- sound like a human creator with a point of view
- stay close to current mainstream interests, but preferably add a fresh angle
- finish with a clear takeaway, stance, or call to comment/follow
- include a matching video description with hashtags

## Input Handling
Accept input in any of these forms:
- one rough idea or topic sentence
- a scattered brain dump
- a draft script that needs fixing
- bullet points, links, notes, or talking points
- a target audience plus a topic
- a product/topic that is not strictly about AI but is being discussed by an AI creator persona

If the user gives weak or incomplete input, infer:
- target audience
- likely platform tone
- suitable length tier
- strongest tension point
- safest slightly-different viewpoint

State key assumptions briefly after the output if needed.

## Length Tier Rules
Map every request into one primary tier:
- **15 seconds**: fast punch, one idea, one hook, one payoff, one CTA
- **45 seconds**: one core claim, 2 to 3 support points, one turn, one payoff
- **90 seconds**: more layered argument, clear narrative progression, objection handling, stronger conclusion

If the user does not specify length, output all three tiers:
- 15s short version
- 45s standard version
- 90s deep version

If the user explicitly asks for one length, prioritize only that tier unless extra variants would obviously help.

## External Verification and Final-Polish Flow
Use this toolchain only when it materially improves correctness or quality. Do not waste calls on purely personal, fictional, or obviously timeless topics.

### Step A: Decide whether Gemini verification is needed
Use Gemini CLI first when the script depends on facts that may be fresh, disputed, or easy to misstate, such as:
- release dates or "coming soon" claims
- benchmark claims or rankings
- pricing, product availability, region rollout, policy, funding, or acquisitions
- feature support, API availability, CLI capability, integrations, partnerships
- comparisons between vendors where one false detail would weaken credibility

Skip Gemini when:
- the user is mainly expressing a personal opinion
- the script is advice, storytelling, or positioning without factual claims that need fresh confirmation
- the verified facts are already supplied and not time-sensitive

### Step B: Run Gemini CLI as a one-shot verification pass
Use Gemini in one-shot mode, not interactive mode.
Ask it to verify only the concrete claims that matter for the script and to separate:
- verified facts
- unverified or unclear points
- caveats or date sensitivity

Keep the prompt compact and targeted. Prefer one consolidated verification request over many tiny calls.
If Gemini cannot verify something confidently, do not present it as fact in the script.

### Step C: Draft internally
Create or revise the spoken script using the verified facts plus the user's stance and creator voice.
Do not let fact-checking wash out the personality or viewpoint.

### Step D: Use Claude CLI for final polish
When the final copy matters, send Claude one consolidated prompt containing:
- the user's original idea
- the target audience
- required length tier
- the current best draft
- the four-reviewer critique summary
- verified facts and caveats from Gemini, if any
- explicit instruction to preserve spoken-language naturalness and creator point of view

Use Claude Code in non-interactive print mode for the final polish pass.
Prefer one strong final-polish request instead of repeated micro-rewrites.

### Step E: Fallback behavior
If Gemini or Claude CLI is unavailable, unauthenticated, or fails:
- continue with the best possible internal drafting
- state briefly that CLI verification or final polish could not be completed
- do not fabricate verified status

## 3-Second Hook Rules
The first line must do at least one of these:
- overturn a lazy mainstream assumption
- expose a hidden cost, risk, or upside
- promise a specific useful payoff
- create a tension gap that demands resolution
- speak directly to a clear audience identity

Avoid weak openings like:
- “今天跟大家聊一个话题”
- “很多人都在说 AI”
- “最近看到一个新闻”
- “我觉得这个事情挺有意思”

## Viewpoint Rules
Prefer a viewpoint that is slightly off the most common angle, but still credible.

Good examples:
- not “AI will replace everyone”, but “先被替代的不是岗位，是不会重新组织工作流的人”
- not “这个产品设计很好看”, but “真正能卖出去的不是外形，而是它替用户省掉哪一步麻烦”
- not “这个 AI 新闻很炸裂”, but “真正值得关注的不是模型分数，而是它改变了谁的工作门槛”

If the mainstream angle is already the strongest one, use it. Do not force contrarian takes when they weaken the script.

## Multi-Reviewer Structure
Run these reviewers before finalizing:

### Reviewer 1: Hook & Retention
Check:
- first 3 seconds strong enough or not
- every 8 to 15 seconds has a new reason to continue
- whether the script gets to the point too slowly
- whether the ending gives a comment/follow/save reason

### Reviewer 2: Viewpoint & Differentiation
Check:
- viewpoint fresh enough or too generic
- angle slightly different from mainstream but not fake-edgy
- whether there is one memorable sentence worth clipping

### Reviewer 3: Human Voice & Credibility
Check:
- spoken-language naturalness
- whether it sounds like a real creator, not AI sludge
- whether claims are too absolute, too vague, or too sensational
- whether the audience can understand it in one pass

### Reviewer 4: Distribution & Audience Match
Check:
- does the topic match the likely audience
- is the CTA appropriate for the topic
- is the hashtag routing correct
- is the description short enough, clear enough, and clickable enough

## Multi-Round Optimization
Use this loop by default:
1. Decide whether Gemini verification is needed
2. Draft version: extract the strongest claim and build the first spoken draft
3. Review round: critique using all 4 reviewers
4. Revision round: improve hook, rhythm, point of view, wording, and ending
5. Claude final polish: tighten spoken phrasing, remove filler, strengthen clip-worthy lines while preserving voice

If the user asks for “再狠一点”, “更像爆款”, “更温和”, or “更像我说话”, run another review and revision cycle.

## Spoken-Language Rules
- Write for speech, not essays
- Prefer short spoken clauses
- Use contrast, pause, reversal, and emphasis naturally
- Keep one sentence = one idea whenever possible
- Avoid too many stacked abstract nouns
- Avoid fake authority tone, lecture tone, and corporate phrasing
- Avoid generic motivational fluff
- Use one memorable line per script when possible

## CTA Rules
Choose one main CTA based on topic:
- follow me for more
- comment with your stance
- save this for later
- send this to someone in that audience

Do not stack too many CTAs.

## Description and Hashtag Rules
Always output a matching video description.

The description must:
- fit the script angle
- feel like social copy, not article summary
- invite curiosity, reaction, or identity resonance

Hashtags must include:
- `#非星科技`
- exactly **one primary routing hashtag** based on the real audience for this video

Examples:
- AI news → `#技术资讯`
- AI tools or workflows → `#效率工具`
- workplace and career → `#职场成长`
- product design → `#产品设计`
- entrepreneurs / operators → `#创业思维`
- student learning → `#学习方法`
- skiing or outdoor gear → `#滑雪`

Do not spray 8 to 15 generic hashtags. Default to focused routing.

## Output Format
Use this structure:

- **Topic understanding**
  - Audience
  - Core tension
  - Recommended angle
  - Length tier
- **Review summary**
  - Hook & retention
  - Differentiation
  - Human voice & credibility
  - Distribution match
- **Final script**
  - 15s and/or 45s and/or 90s spoken script
- **Clip-worthy line**
  - one strongest sentence
- **Video description**
  - 1 to 3 lines
- **Hashtags**
  - `#非星科技` + one primary routing hashtag
- **Optional next-round upgrade**
  - only if the user seems to want another iteration

Do not use markdown tables unless the user explicitly asks.

## Topic Routing
Choose the primary routing hashtag by the actual audience intent, not by surface wording.

Examples:
- AI tool demo for office workers → route to workplace or efficiency, not generic AI
- product concept critique → route to product design
- creator business advice → route to entrepreneurship or creator growth
- hardware or sports product review → route to the real buyer segment

Use `references/topic-routing.md` when the routing is ambiguous.
Use `references/review-playbook.md` when doing deeper multi-round critique.
Use `references/hook-patterns.md` when the opening feels weak.
Use `references/cli-verification-flow.md` when deciding whether to call Gemini and how to package the final Claude polish request.
