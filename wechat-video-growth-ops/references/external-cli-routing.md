# External CLI Routing

Use these CLIs only when they materially improve the result. Keep usage lightweight.

## Allowed helpers

### Gemini CLI

Use for fast one-shot work such as:

- 批量发散选题角度
- 批量生成标题备选
- 快速总结一批分析笔记
- 从已有结论里扩写 10 到 20 个变体

Preferred pattern:

```bash
gemini "你的提示词"
```

Rules:

- Use one-shot mode only.
- Do not use interactive mode unless login/auth is required.
- Avoid `--yolo`.
- Treat Gemini output as draft material, not final truth.

### Claude CLI

Use for stronger structured writing such as:

- 把分析整理成更清晰的选题框架
- 把标题、开头、CTA 改得更顺
- 把零散判断收敛成一个更稳定的内容策略
- 生成更自然的人话文案

Preferred pattern:

```bash
claude --permission-mode bypassPermissions --print "你的提示词"
```

Rules:

- Use `--print` mode.
- Do not use PTY for Claude CLI in this skill.
- Use concise prompts and ask for directly usable output.
- Treat Claude output as assistant material that still needs final judgment.

## Which one to pick

Use Gemini when speed and breadth matter more.

Use Claude when wording quality, structure, or strategy condensation matters more.

## Default decision rule

Do not call either CLI by default.

Call one only when the task specifically benefits from:

- more title variations
- more angle exploration
- cleaner packaging of an existing analysis
- a second opinion on positioning or conversion wording

## Final rule

After using an external CLI, absorb the useful parts and return a concise final answer in your own voice. Do not dump raw CLI output unless the user asks.