---
name: us-stock-report-agent
description: Generate Chinese, presentation-ready, interactive HTML stock analysis reports for US equities from a ticker or company name. Use when the user wants US stock price lookup, multi-period trend analysis, technical indicator commentary, recent news/event summaries, CSV or JSON exports, or a probability-based 3 to 5 trading day outlook that is explicitly not investment advice.
---

# Us Stock Report Agent

## Overview

Use this skill to turn a US stock query into a Chinese analysis package with three outputs:

1. terminal or markdown summary
2. exported data files such as CSV and JSON
3. a single-file interactive HTML report suitable for demos, screenshots, and screen recording

The implementation lives in `scripts/`. Run instructions are in `run_app.md`. Example prompts and outputs are in `references/examples.md`.

## Inputs

Support these inputs:

- ticker, for example `AAPL`, `TSLA`, `NVDA`, `MSFT`
- company name, for example `Apple`, `Tesla`, `Nvidia`, `Microsoft`
- period keywords, for example `当天`, `本周`, `最近5个交易日`, `最近1个月`, `最近3个月`, `最近6个月`, `最近1年`
- custom date range via `--start YYYY-MM-DD --end YYYY-MM-DD`
- forecast toggle via `--forecast` or `--no-forecast`
- output directory via `--output-dir`

## Workflow

Follow this order:

1. Resolve the user input to a US equity ticker.
2. Parse the requested period or custom date range.
3. Fetch price history and base company metadata.
4. Calculate technical indicators from daily data.
5. Pull recent news and create Chinese event summaries.
6. Build a restrained probability-based short-term outlook when enabled.
7. Export CSV, JSON, markdown summary, and a single-file Chinese HTML report.

## Outputs

Expect these files in the report folder:

- `report.html`, the main deliverable
- `summary.md`, quick Chinese summary
- `price_history.csv`, raw price data for the chosen range
- `report_data.json`, structured summary payload for reuse

## Data Sources

Primary sources:

- Yahoo Finance price and company data via `yfinance`
- Yahoo Finance search endpoint for company-name to ticker lookup
- Yahoo Finance related news metadata when available

See `SOURCES.md` for caveats and fallback behavior.

## Chart Rules

The HTML report must stay readable for non-experts:

- keep all chart titles, legends, axes, and tooltips in Chinese
- prioritize the main price chart and volume chart over indicator overload
- explain each important chart in plain Chinese below the figure
- keep colors restrained and presentation-friendly
- keep the output suitable for screen recording and scrolling narration

## Forecast Rules

Treat the forecast as analysis, not a promise.

- use scenario language, not certainty language
- present `基准情景`, `乐观情景`, and `风险情景`
- derive the view from trend, moving averages, RSI, MACD, volume, and recent news tone
- always include uncertainty and risk language
- never present the result as investment advice

## Failure Handling

Fail gracefully and in Chinese.

Handle at least these cases:

- company name cannot be resolved to a ticker
- ticker has no valid market data
- non-trading dates create sparse or empty windows
- news fetch fails
- indicators cannot be fully calculated
- forecast confidence is too low for a meaningful directional view
- HTML export fails

Prefer a clear user-facing explanation over a raw traceback.

## Run Commands

Typical command:

```bash
cd /mnt/f/_FlyX-Skills/us-stock-report-agent
python3 -m pip install -r requirements.txt
python3 scripts/main.py "NVDA" --period "最近3个月" --forecast
```

Custom dates:

```bash
python3 scripts/main.py "Tesla" --start 2026-01-01 --end 2026-04-01 --forecast --output-dir ./reports
```

## References

Load these files only when needed:

- `run_app.md` for installation and execution steps
- `references/examples.md` for sample calls and output expectations
- `references/error-handling.md` for user-facing fallback copy
- `SOURCES.md` for source quality and limitations

## Risk Statement

This skill produces analysis and visualization only. It does not provide investment advice, guarantees, or trading instructions.
