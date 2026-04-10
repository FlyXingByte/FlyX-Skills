# Integrated Workflow

Use this file as the single operating entry for `wechat-video-growth-ops`.

## Local evolution layer

If `evolver/evolution/accepted_rules.md` exists, read it first and treat it as this skill's local经验层.

Then read:

- `references/excellence-loop.md`

Hard boundary:

- Only apply these learned rules to `wechat-video-growth-ops`
- Never treat them as OpenClaw global memory
- Never reuse them for other skills unless the user explicitly copies them over

## Default order

### 1. Lock onto the current account context first

Read:

- `references/current-account-topic-optimization.md`

Treat that file as the standing judgment for this account unless newer evidence clearly overturns it.

### 2. Match the task to one lane only

Pick one dominant lane:

- 选题优化
- 关注转化优化
- 爆款拆解
- CTA / 私信承接
- 变现路径
- 截图批量诊断
- 文案包装

Do not mix all lanes unless the user asks.

### 3. Read only the minimum extra reference

- 选题优化 → `references/growth-playbook.md` + `references/topic-pool-template.md`
- 关注转化优化 → `references/follow-conversion-playbook.md`
- 爆款拆解 → `references/viral-teardown-template.md`
- CTA / 私信承接 → `references/private-domain-handoff.md`
- 变现路径 → `references/monetization-funnel.md` + `references/offer-ladder-template.md`
- 截图批量诊断 → `references/screenshot-dataset-intake.md`
- 文案包装 → `references/copy-packaging-playbook.md`

### 4. Use external CLI only if it materially helps

Read:

- `references/external-cli-routing.md`

Then choose:

- Gemini CLI: use for fast angle expansion, topic variants, and title batches
- Claude CLI: use for strategy condensation, wording cleanup, and clearer final structure

Do not call either CLI by default.

### 5. Return a concise answer

Default output:

1. 现状判断
2. 最大卡点
3. 直接建议
4. 可直接用的内容
5. 下一步补什么

## Account-specific standing conclusion

For this account, default main line is:

- AI工具实测
- OpenClaw / Agent / workflow 搭建与讲解
- 真实场景避坑

Current bottleneck to watch first:

- 播放量可能不低, 但关注转化偏弱
- 需要从高播放优化到高关注价值

Reduce:

- 泛 AI 新闻
- 太宏观的时代判断
- 离主线太远的兴趣题

## Write-back rule

When the user gives explicit feedback or correction, write it back locally with the fast lane and then update the smallest relevant local file in this skill in the same turn:

```bash
python3 evolver/evolver_service.py feedback \
  --config evolver/config.json \
  --summary "用户反馈摘要" \
  --lesson "下次应该怎么做" \
  --target "skill-behavior" \
  --target-file "SKILL.md" \
  --value 1.0
```

When the issue is inferred from repeated failure or repeated workaround rather than explicit user feedback, use the slower lane:

```bash
python3 evolver/evolver_service.py record \
  --config evolver/config.json \
  --event correction \
  --summary "简述问题" \
  --lesson "下次应该怎么做" \
  --value 0.8

python3 evolver/evolver_service.py synthesize \
  --config evolver/config.json
```

Do not write these lessons into global memory or other skill folders.

## Final rule

Keep it lightweight.

Optimize for what one person can execute this week, not for a full team system.