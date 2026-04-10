# CLI Verification and Final-Polish Flow

## Goal
Use Gemini for factual freshness checks when needed, then use Claude for final copy polishing.

## When to Call Gemini
Call Gemini only if factual accuracy materially affects the script.

Typical cases:
- upcoming model releases
- company announcements
- pricing or rollout claims
- benchmark or ranking claims
- capability comparisons between vendors
- policy or product support changes

Skip Gemini when the script is mainly:
- personal opinion
- creator commentary with no critical factual claims
- timeless advice
- product positioning without date-sensitive claims

## Gemini Prompt Pattern
Keep it one-shot and tightly scoped.

Suggested structure:
1. Brief context in one sentence
2. List the exact claims to verify
3. Ask for:
   - verified facts
   - unclear or unverified points
   - caveats or date sensitivity
4. Ask for concise output

Important:
- Do not ask Gemini to write the final influencer script unless the user explicitly wants that.
- Use Gemini mainly as a freshness and fact-check layer.

## Claude Final Polish Pattern
After drafting and reviewing, send Claude one consolidated request with:
- the user's original intent
- the target audience
- selected length tier
- desired voice, such as sharp, natural, calm, controversial-but-defensible
- the current best draft
- reviewer notes
- Gemini-verified facts and caveats, if any
- the required output structure: final script, clip-worthy line, video description, hashtags

## Claude Constraints
Ask Claude to:
- preserve spoken-language naturalness
- keep a strong 3-second hook
- avoid robotic or corporate phrasing
- keep the creator's opinion intact
- avoid exaggerating beyond the verified facts
- keep hashtags focused: `#非星科技` plus one primary routing tag

## Efficiency Rules
- Prefer one Gemini check and one Claude polish pass.
- Avoid long ping-pong loops unless the user explicitly asks for more rounds.
- If the issue is only phrasing, skip Gemini and go straight to draft plus Claude polish.
- If the issue is only factual confirmation, use Gemini and keep Claude polish light.

## Failure Handling
If Gemini or Claude fails:
- keep working with the remaining available path
- clearly separate verified facts from opinion
- do not fake external confirmation
