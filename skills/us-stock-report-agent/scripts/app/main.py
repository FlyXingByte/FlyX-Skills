from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
import sys

from .data_fetcher import SkillError, fetch_stock_data
from .forecast import generate_forecast
from .indicators import build_indicator_commentary, build_metrics, build_period_summary, compute_indicators
from .news_fetcher import fetch_news
from .report_generator import build_markdown_summary, generate_report


ROOT_DIR = Path(__file__).resolve().parent.parent.parent
DEFAULT_OUTPUT_DIR = ROOT_DIR / "reports"



def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="生成美股中文交互式 HTML 分析报告",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("query", help="股票代码或公司名，例如 AAPL / Tesla")
    parser.add_argument("--period", default="最近1个月", help="分析区间，支持 当天、本周、最近5个交易日、最近1个月、最近3个月、最近6个月、最近1年")
    parser.add_argument("--start", help="自定义开始日期，格式 YYYY-MM-DD")
    parser.add_argument("--end", help="自定义结束日期，格式 YYYY-MM-DD")
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR), help="报告输出目录")
    parser.add_argument("--news-limit", type=int, default=8, help="最多抓取的新闻条数")
    forecast_group = parser.add_mutually_exclusive_group()
    forecast_group.add_argument("--forecast", dest="forecast", action="store_true", help="启用未来 3 到 5 个交易日情景预测")
    forecast_group.add_argument("--no-forecast", dest="forecast", action="store_false", help="关闭预测")
    parser.set_defaults(forecast=True)
    return parser.parse_args()



def choose_horizon(period_label: str) -> int:
    if period_label in {"当天", "本周", "最近5个交易日"}:
        return 3
    return 5



def build_context(args: argparse.Namespace) -> dict:
    fetch_result = fetch_stock_data(args.query, period=args.period, start=args.start, end=args.end)
    indicators_df = compute_indicators(fetch_result.daily_df)
    metrics = build_metrics(fetch_result.price_df, indicators_df, fetch_result.meta, fetch_result.period_label)
    commentary = build_indicator_commentary(metrics)
    period_summary = build_period_summary(metrics)
    news_items = fetch_news(fetch_result.symbol, fetch_result.company_name, max_items=args.news_limit)

    if args.forecast:
        forecast = generate_forecast(
            metrics=metrics,
            indicators_df=indicators_df,
            news_items=news_items,
            horizon_days=choose_horizon(fetch_result.period_label),
        )
    else:
        forecast = {
            "available": False,
            "title": "预测已关闭",
            "summary": "本次按你的要求关闭了未来 3 到 5 个交易日预测，仅保留数据与图表分析。",
            "scenarios": [],
            "drivers": [],
            "confidence": "--",
        }

    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    context = {
        "meta": {**fetch_result.meta, "symbol": fetch_result.symbol, "company_name": fetch_result.company_name},
        "period_label": fetch_result.period_label,
        "generated_at": generated_at,
        "price_df": fetch_result.price_df,
        "daily_df": fetch_result.daily_df,
        "indicators_df": indicators_df,
        "metrics": metrics,
        "commentary": commentary,
        "period_summary": period_summary,
        "news": news_items,
        "forecast": forecast,
    }
    return context



def main() -> int:
    args = parse_args()
    try:
        context = build_context(args)
        paths = generate_report(context, args.output_dir)
        markdown_summary = build_markdown_summary(context, Path(paths["output_dir"]))
        print(markdown_summary)
        print("\n输出文件：")
        print(f"- HTML 报告：{paths['html']}")
        print(f"- Markdown 摘要：{paths['markdown']}")
        print(f"- CSV 数据：{paths['csv']}")
        print(f"- JSON 数据：{paths['json']}")
        return 0
    except SkillError as exc:
        print(f"[提示] {exc}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("\n已取消。")
        return 130
    except Exception as exc:
        print(f"[错误] 报告生成失败：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
