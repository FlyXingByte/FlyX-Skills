---
name: wondera-song-prompts
description: Generate three distinct, production-ready Wondera.ai music prompts from user-provided lyrics, while preserving the original lyrics unless the user asks for rewriting. Use when the user provides lyrics in Chinese, Japanese, English, German, or mixed languages and wants Wondera-ready prompt options, style exploration, arrangement ideas, vocal direction, instrumentation, mood, tempo, or modern commercial music aesthetics, including requests like "根据歌词生成 3 个 Wondera prompt" or "turn these lyrics into different song styles for Wondera.ai".
---

# Wondera Song Prompts

## Overview
Turn raw lyrics into three different Wondera-ready prompts that feel current, emotionally coherent, and commercially plausible. Analyze the lyrics first, then choose three clearly differentiated musical directions that all support the same song.

## Workflow
1. Read the lyrics closely.
2. Identify the theme, emotional center, narrative angle, energy curve, language mix, and hook potential.
3. Infer musical needs such as tempo range, groove intensity, arrangement density, and vocal delivery.
4. Choose three distinct directions that fit the lyric while covering different but relevant lanes.
5. Write three copy-paste-ready Wondera prompts in English by default, unless the user explicitly asks for another prompt language.
6. Tell Wondera to keep the supplied lyrics in their original language or language mix.
7. Do not rewrite, translate, summarize, or censor the lyrics unless the user asks.

## Analysis Rules
Check these before writing prompts:
- Dominant language and whether code-switching must be preserved
- Core emotion, for example longing, heartbreak, tenderness, euphoria, rebellion, grief, confidence, or nostalgia
- Energy level, for example intimate, midtempo, uplifting, explosive, club-ready, or cinematic slow-burn
- Lyric density, for example sparse hook, conversational verse, poetic imagery, or fast syllabic phrasing
- Structural clues, for example obvious chorus lift, chant-like lines, narrative verses, or spoken intimacy
- Natural genre fits and obvious anti-fits

## Direction Rules
- Make all three options meaningfully different.
- Change at least three major dimensions across options: genre family, tempo, drum language, harmonic feel, instrumentation, vocal treatment, arrangement arc, or mix aesthetic.
- Keep at least one option relatively mainstream and easy to place.
- Use the other two options for adjacent but still believable explorations.
- Match dense lyrics with arrangements that leave space for the topline.
- Match repetitive lyrics with stronger groove and hook-forward production.
- If the user already requested a style, keep one option close to that request and use the other two as smart alternatives.
- Prefer modern, polished, emotionally legible production over niche experimentation unless the lyrics strongly call for it.

## Prompt Construction Rules
Include most of these elements in each prompt:
- Genre or genre blend
- Tempo or energy description
- Emotional tone
- Drum language
- Bass character
- Chord or harmony feel
- Main instruments and textures
- Vocal direction
- Arrangement shape
- Mix and polish direction
- Explicit instruction to keep the provided lyrics unchanged in the original language or language mix

Use scene-based wording such as "modern cinematic pop", "alt-R&B with airy synth pads", or "melodic dance-pop with a festival lift". Avoid cluttered prompt stacking and avoid naming specific living artists unless the user explicitly requests it.

## Output Format
Return results in this structure:

- **Lyrics read**
  - Theme
  - Emotion
  - Language
  - Recommended direction anchor
- **Prompt 1 - safest mainstream fit**
  - One short title
  - One complete Wondera-ready prompt
- **Prompt 2 - adjacent contrast**
  - One short title
  - One complete Wondera-ready prompt
- **Prompt 3 - bolder but still plausible option**
  - One short title
  - One complete Wondera-ready prompt

Keep each prompt focused and copy-paste ready. Do not produce tables unless the user explicitly asks.

## Quality Bar
Aim for current mainstream appeal:
- Clear emotional identity
- Strong chorus support
- Modern low end
- Intentional dynamic contrast
- Clean, non-muddy arrangement
- Memorable sonic signature without overcomplication

Avoid these failures:
- Three prompts that sound nearly identical
- Genre combinations that fight the lyric
- Overstuffed arrangements for dense lyrics
- Vague wording like "nice melody" or "good beat"
- Outdated or amateurish production cues unless the user explicitly wants retro lo-fi rawness

## Reference
Use `references/style-playbook.md` when selecting lanes, mainstream palettes, and lyric-to-style mapping.
