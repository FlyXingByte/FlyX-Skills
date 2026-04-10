from __future__ import annotations

from datetime import datetime
from html import escape
import json
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
from plotly.subplots import make_subplots


COLOR_UP = "#e05a4f"
COLOR_DOWN = "#1f9d68"
COLOR_TEXT = "#1d1d1f"
COLOR_MUTED = "#6e6e73"
COLOR_BG = "#f5f5f7"
COLOR_CARD = "#ffffff"
COLOR_BORDER = "#e5e5ea"
COLOR_ACCENT = "#0071e3"
COLOR_SOFT = "#f2f7ff"
COLOR_WARNING = "#b35c00"
COLOR_WARNING_BG = "#fff7ed"



def _format_pct(value: float) -> str:
    return f"{value:+.2f}%"



def _format_volume(value: float | int | None) -> str:
    if value is None:
        return "--"
    value = float(value)
    if value >= 1e8:
        return f"{value / 1e8:.2f} 亿"
    if value >= 1e4:
        return f"{value / 1e4:.2f} 万"
    return f"{value:.0f}"



def _format_market_cap(value: float | int | None) -> str:
    if not value:
        return "暂无"
    value = float(value)
    if value >= 1e12:
        return f"{value / 1e12:.2f} 万亿美元"
    if value >= 1e9:
        return f"{value / 1e9:.2f} 十亿美元"
    if value >= 1e8:
        return f"{value / 1e8:.2f} 亿美元"
    return f"{value:,.0f} 美元"



def _json_default(value: Any) -> Any:
    if isinstance(value, (datetime, pd.Timestamp)):
        return value.isoformat()
    if pd.isna(value):
        return None
    return value



def _to_records(df: pd.DataFrame) -> list[dict[str, Any]]:
    return [{key: _json_default(val) for key, val in row.items()} for row in df.to_dict(orient="records")]



def _is_daily_series(price_df: pd.DataFrame) -> bool:
    return all(ts.hour == 0 and ts.minute == 0 and ts.second == 0 for ts in price_df["DateTime"])



def build_price_figure(price_df: pd.DataFrame, indicators_df: pd.DataFrame, period_label: str) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=price_df["DateTime"],
            y=price_df["Close"],
            mode="lines",
            name="收盘价",
            line=dict(color=COLOR_ACCENT, width=2.8),
            hovertemplate="时间: %{x}<br>收盘价: %{y:.2f}<extra></extra>",
        )
    )

    if _is_daily_series(price_df) and not indicators_df.empty:
        merged = price_df.merge(
            indicators_df[["DateTime", "MA5", "MA10", "MA20", "MA60"]],
            on="DateTime",
            how="left",
        )
        ma_styles = {
            "MA5": "#f5a623",
            "MA10": "#7e57c2",
            "MA20": "#34a853",
            "MA60": "#d93025",
        }
        for column, color in ma_styles.items():
            if merged[column].notna().any():
                fig.add_trace(
                    go.Scatter(
                        x=merged["DateTime"],
                        y=merged[column],
                        mode="lines",
                        name=column,
                        line=dict(color=color, width=1.3),
                        hovertemplate=f"时间: %{{x}}<br>{column}: %{{y:.2f}}<extra></extra>",
                    )
                )

    fig.update_layout(
        title=f"价格走势，{period_label}",
        template="plotly_white",
        height=470,
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=36, r=18, t=54, b=32),
        paper_bgcolor=COLOR_CARD,
        plot_bgcolor=COLOR_CARD,
        xaxis=dict(title="时间", rangeslider=dict(visible=False), showgrid=True, gridcolor="#f0f1f5"),
        yaxis=dict(title="价格 (USD)", showgrid=True, gridcolor="#f0f1f5"),
    )

    if _is_daily_series(price_df):
        fig.update_xaxes(
            rangeselector=dict(
                buttons=[
                    dict(count=5, label="5日", step="day", stepmode="backward"),
                    dict(count=1, label="1月", step="month", stepmode="backward"),
                    dict(count=3, label="3月", step="month", stepmode="backward"),
                    dict(step="all", label="全部"),
                ]
            )
        )
    return fig



def build_volume_figure(price_df: pd.DataFrame) -> go.Figure:
    colors = []
    prev_close = None
    for close in price_df["Close"]:
        if prev_close is None:
            colors.append(COLOR_ACCENT)
        else:
            colors.append(COLOR_UP if close >= prev_close else COLOR_DOWN)
        prev_close = close

    fig = go.Figure(
        data=[
            go.Bar(
                x=price_df["DateTime"],
                y=price_df["Volume"],
                marker_color=colors,
                name="成交量",
                hovertemplate="时间: %{x}<br>成交量: %{y:,.0f}<extra></extra>",
            )
        ]
    )
    fig.update_layout(
        title="成交量",
        template="plotly_white",
        height=250,
        margin=dict(l=36, r=18, t=48, b=30),
        paper_bgcolor=COLOR_CARD,
        plot_bgcolor=COLOR_CARD,
        xaxis=dict(title="时间", gridcolor="#f0f1f5"),
        yaxis=dict(title="成交量", gridcolor="#f0f1f5"),
    )
    return fig



def build_technical_figure(indicators_df: pd.DataFrame) -> go.Figure:
    window = indicators_df.tail(90).copy()
    fig = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        row_heights=[0.42, 0.58],
        vertical_spacing=0.1,
        subplot_titles=("RSI", "MACD"),
    )
    fig.add_trace(
        go.Scatter(
            x=window["DateTime"],
            y=window["RSI14"],
            mode="lines",
            name="RSI14",
            line=dict(color="#7e57c2", width=2),
            hovertemplate="时间: %{x}<br>RSI: %{y:.2f}<extra></extra>",
        ),
        row=1,
        col=1,
    )
    fig.add_hline(y=70, line_dash="dash", line_color="#ef4444", row=1, col=1)
    fig.add_hline(y=30, line_dash="dash", line_color="#10b981", row=1, col=1)

    hist_colors = [COLOR_UP if v >= 0 else COLOR_DOWN for v in window["MACDHist"].fillna(0)]
    fig.add_trace(
        go.Bar(
            x=window["DateTime"],
            y=window["MACDHist"],
            name="MACD柱体",
            marker_color=hist_colors,
            hovertemplate="时间: %{x}<br>MACD柱体: %{y:.3f}<extra></extra>",
        ),
        row=2,
        col=1,
    )
    fig.add_trace(
        go.Scatter(
            x=window["DateTime"],
            y=window["MACD"],
            mode="lines",
            name="MACD",
            line=dict(color=COLOR_ACCENT, width=2),
            hovertemplate="时间: %{x}<br>MACD: %{y:.3f}<extra></extra>",
        ),
        row=2,
        col=1,
    )
    fig.add_trace(
        go.Scatter(
            x=window["DateTime"],
            y=window["MACDSignal"],
            mode="lines",
            name="信号线",
            line=dict(color="#f5a623", width=1.7),
            hovertemplate="时间: %{x}<br>信号线: %{y:.3f}<extra></extra>",
        ),
        row=2,
        col=1,
    )
    fig.update_layout(
        title="技术指标",
        template="plotly_white",
        height=420,
        margin=dict(l=36, r=18, t=52, b=30),
        paper_bgcolor=COLOR_CARD,
        plot_bgcolor=COLOR_CARD,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    fig.update_yaxes(title_text="RSI", row=1, col=1, gridcolor="#f0f1f5")
    fig.update_yaxes(title_text="MACD", row=2, col=1, gridcolor="#f0f1f5")
    fig.update_xaxes(title_text="时间", row=2, col=1, gridcolor="#f0f1f5")
    return fig



def _top_takeaways(context: dict[str, Any]) -> list[str]:
    commentary = context["commentary"]
    forecast = context["forecast"]
    points = [
        context["metrics"]["conclusion"],
        commentary["ma"],
        commentary["volume"],
    ]
    if forecast.get("available"):
        points.append(forecast["summary"])
    return points[:4]



def build_markdown_summary(context: dict[str, Any], output_dir: Path) -> str:
    meta = context["meta"]
    metrics = context["metrics"]
    forecast = context["forecast"]
    lines = [
        f"# 美股分析摘要：{meta['company_name']} ({meta['symbol']})",
        f"- 分析区间：{context['period_label']}",
        f"- 当前价格：{metrics['current_price']:.2f} {meta.get('currency', 'USD')}",
        f"- 区间涨跌幅：{_format_pct(metrics['interval_return_pct'])}",
        f"- 核心判断：{metrics['conclusion']}",
        f"- 支撑 / 压力：{metrics['support']:.2f} / {metrics['resistance']:.2f}",
        f"- 量能观察：{context['commentary']['volume']}",
    ]
    if forecast.get("available"):
        lines.append(f"- 短期情景观察：{forecast['summary']}")
        lines.append(f"- 风险说明：{forecast.get('disclaimer', '以下内容仅供观察，不构成投资建议。')}")
    else:
        lines.append(f"- 情景观察提示：{forecast['summary']}")
    lines.append(f"- 报告文件：{output_dir / 'report.html'}")
    return "\n".join(lines)



def _forecast_html_block(forecast: dict[str, Any]) -> str:
    if not forecast.get("available"):
        return f"""
        <div class="mini-card warning-card">
          <div class="mini-title">短期情景观察</div>
          <div class="mini-text">{escape(forecast['summary'])}</div>
        </div>
        """

    scenarios = "".join(
        f"""
        <div class="scenario-item">
          <div class="scenario-head">
            <span>{escape(item['name'])}</span>
            <span>{escape(item['probability'])}</span>
          </div>
          <div class="scenario-text">{escape(item['description'])}</div>
          <div class="scenario-trigger">触发条件：{escape(item['trigger'])}</div>
        </div>
        """.strip()
        for item in forecast.get("scenarios", [])
    )
    drivers = "".join(f"<li>{escape(driver)}</li>" for driver in forecast.get("drivers", []))
    return f"""
    <div class="forecast-shell">
      <div class="warning-chip">谨慎标注，仅为短期情景推演</div>
      <div class="forecast-main">{escape(forecast['summary'])}</div>
      <div class="forecast-sub">{escape(forecast.get('disclaimer', '以下内容不能理解为价格承诺或投资建议。'))}</div>
      <div class="forecast-meta">信号强度：{escape(forecast.get('confidence', '低'))} ｜ 观察窗口：未来 {forecast.get('horizon_days', 5)} 个交易日</div>
      <div class="scenario-list">{scenarios}</div>
      <div class="driver-box">
        <div class="mini-title">观察依据</div>
        <ul>{drivers}</ul>
      </div>
    </div>
    """



def generate_report(context: dict[str, Any], output_root: str | Path) -> dict[str, str]:
    meta = context["meta"]
    metrics = context["metrics"]
    price_df = context["price_df"]
    indicators_df = context["indicators_df"]
    output_root = Path(output_root)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = output_root / f"{meta['symbol']}_{timestamp}"
    output_dir.mkdir(parents=True, exist_ok=True)

    price_csv_path = output_dir / "price_history.csv"
    json_path = output_dir / "report_data.json"
    html_path = output_dir / "report.html"
    markdown_path = output_dir / "summary.md"

    price_df.to_csv(price_csv_path, index=False, encoding="utf-8-sig")

    payload = {
        "meta": meta,
        "period_label": context["period_label"],
        "generated_at": context["generated_at"],
        "metrics": metrics,
        "commentary": context["commentary"],
        "period_summary": context["period_summary"],
        "news": context["news"],
        "forecast": context["forecast"],
        "price_rows": _to_records(price_df),
    }
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, default=_json_default), encoding="utf-8")

    markdown_summary = build_markdown_summary(context, output_dir)
    markdown_path.write_text(markdown_summary, encoding="utf-8-sig")

    price_html = pio.to_html(build_price_figure(price_df, indicators_df, context["period_label"]), full_html=False, include_plotlyjs="inline", config={"displaylogo": False})
    volume_html = pio.to_html(build_volume_figure(price_df), full_html=False, include_plotlyjs=False, config={"displaylogo": False})
    tech_html = pio.to_html(build_technical_figure(indicators_df), full_html=False, include_plotlyjs=False, config={"displaylogo": False})

    change_class = "up" if metrics["price_change_pct"] >= 0 else "down"
    key_stats = [
        ("当前价格", f"{metrics['current_price']:.2f} {escape(meta.get('currency', 'USD'))}"),
        ("区间涨跌幅", _format_pct(metrics['interval_return_pct'])),
        ("区间高 / 低", f"{metrics['high_price']:.2f} / {metrics['low_price']:.2f}"),
        ("平均成交量", _format_volume(metrics['avg_volume'])),
        ("市值", _format_market_cap(metrics['market_cap'])),
        ("支撑 / 压力", f"{metrics['support']:.2f} / {metrics['resistance']:.2f}"),
    ]
    stat_cards = "".join(
        f"<div class='stat-card'><div class='stat-label'>{escape(label)}</div><div class='stat-value'>{escape(value)}</div></div>"
        for label, value in key_stats
    )

    takeaway_items = "".join(f"<li>{escape(item)}</li>" for item in _top_takeaways(context))
    news_cards = []
    for item in context["news"][:3]:
        link_html = f'<a href="{escape(item["link"])}" target="_blank">原链接</a>' if item.get("link") else ""
        news_cards.append(
            f"""
            <div class="news-card">
              <div class="news-meta"><span>{escape(item['category'])}</span><span>{escape(item['published_at'])}</span></div>
              <div class="news-title">{escape(item['title'])}</div>
              <div class="news-impact">{escape(item['impact'])}</div>
              <div class="news-foot">{escape(item['publisher'])} · {escape(item['sentiment'])} {link_html}</div>
            </div>
            """.strip()
        )

    html = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{escape(meta['company_name'])} ({escape(meta['symbol'])}) 报告</title>
  <style>
    :root {{
      --bg: {COLOR_BG};
      --card: {COLOR_CARD};
      --text: {COLOR_TEXT};
      --muted: {COLOR_MUTED};
      --border: {COLOR_BORDER};
      --accent: {COLOR_ACCENT};
      --soft: {COLOR_SOFT};
      --up: {COLOR_UP};
      --down: {COLOR_DOWN};
      --warning: {COLOR_WARNING};
      --warning-bg: {COLOR_WARNING_BG};
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: linear-gradient(180deg, #fbfbfd 0%, var(--bg) 100%);
      color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
      -webkit-font-smoothing: antialiased;
    }}
    .page {{ max-width: 1320px; margin: 0 auto; padding: 22px 18px 42px; }}
    .card {{
      background: rgba(255,255,255,0.92);
      border: 1px solid rgba(0,0,0,0.06);
      border-radius: 28px;
      box-shadow: 0 18px 40px rgba(15, 23, 42, 0.06);
      backdrop-filter: blur(14px);
    }}
    .hero {{ display: grid; grid-template-columns: 1.45fr 0.95fr; gap: 16px; }}
    .hero-main {{ padding: 26px; }}
    .hero-side {{ padding: 22px; display: grid; gap: 12px; align-content: start; }}
    .chip {{ display: inline-flex; align-items: center; gap: 8px; padding: 7px 12px; border-radius: 999px; background: var(--soft); color: var(--accent); font-size: 12px; font-weight: 700; }}
    h1 {{ margin: 12px 0 8px; font-size: 36px; letter-spacing: -0.02em; }}
    .sub {{ color: var(--muted); font-size: 14px; line-height: 1.7; }}
    .hero-price {{ display: flex; align-items: end; gap: 14px; margin-top: 20px; flex-wrap: wrap; }}
    .hero-price-main {{ font-size: 44px; font-weight: 700; letter-spacing: -0.03em; }}
    .hero-change {{ font-size: 18px; font-weight: 700; }}
    .up {{ color: var(--up); }}
    .down {{ color: var(--down); }}
    .summary-box {{ padding: 16px; border-radius: 22px; background: #fafafa; border: 1px solid var(--border); }}
    .summary-title {{ color: var(--muted); font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em; }}
    .summary-big {{ margin-top: 8px; font-size: 24px; font-weight: 700; line-height: 1.45; letter-spacing: -0.02em; }}
    .summary-text {{ margin-top: 8px; color: #3c3c43; line-height: 1.75; }}
    .takeaways {{ margin: 0; padding-left: 18px; color: #3c3c43; line-height: 1.8; }}
    .section {{ margin-top: 16px; }}
    .section-head {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; gap: 10px; }}
    .section-title {{ font-size: 24px; font-weight: 700; letter-spacing: -0.02em; }}
    .section-note {{ color: var(--muted); font-size: 13px; }}
    .stats-grid {{ display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 12px; }}
    .stat-card {{ background: rgba(255,255,255,0.9); border: 1px solid var(--border); border-radius: 22px; padding: 16px; }}
    .stat-label {{ color: var(--muted); font-size: 12px; }}
    .stat-value {{ margin-top: 8px; font-size: 23px; font-weight: 700; line-height: 1.35; letter-spacing: -0.02em; }}
    .grid-main {{ display: grid; grid-template-columns: 1.55fr 0.95fr; gap: 16px; }}
    .panel {{ padding: 18px; }}
    .mini-stack {{ display: grid; gap: 12px; }}
    .mini-card {{ padding: 16px; border-radius: 22px; background: #fafafa; border: 1px solid var(--border); }}
    .mini-title {{ color: var(--muted); font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em; }}
    .mini-text {{ margin-top: 8px; line-height: 1.75; color: #3c3c43; }}
    .warning-card {{ background: var(--warning-bg); border-color: #fed7aa; }}
    .forecast-shell {{ display: grid; gap: 12px; }}
    .warning-chip {{ display: inline-flex; align-items: center; width: fit-content; padding: 7px 12px; border-radius: 999px; background: var(--warning-bg); color: var(--warning); font-size: 12px; font-weight: 700; border: 1px solid #fed7aa; }}
    .forecast-main {{ font-size: 23px; font-weight: 700; line-height: 1.5; letter-spacing: -0.02em; }}
    .forecast-sub, .forecast-meta {{ color: var(--muted); line-height: 1.75; }}
    .scenario-list {{ display: grid; gap: 10px; }}
    .scenario-item {{ padding: 14px; border-radius: 18px; background: #fafafa; border: 1px solid var(--border); }}
    .scenario-head {{ display: flex; justify-content: space-between; gap: 10px; font-size: 13px; font-weight: 700; color: #3c3c43; }}
    .scenario-text {{ margin-top: 8px; line-height: 1.75; }}
    .scenario-trigger {{ margin-top: 8px; color: var(--muted); font-size: 13px; line-height: 1.7; }}
    .driver-box {{ padding: 14px; border-radius: 18px; background: #fafafa; border: 1px solid var(--border); }}
    .driver-box ul {{ margin: 10px 0 0; padding-left: 18px; line-height: 1.8; color: #3c3c43; }}
    .chart-note {{ margin-top: 8px; color: var(--muted); line-height: 1.75; }}
    .news-grid {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; }}
    .news-card {{ padding: 16px; border-radius: 22px; border: 1px solid var(--border); background: rgba(255,255,255,0.86); }}
    .news-meta {{ display: flex; justify-content: space-between; gap: 8px; color: var(--muted); font-size: 12px; margin-bottom: 10px; }}
    .news-title {{ font-size: 16px; font-weight: 700; line-height: 1.6; }}
    .news-impact {{ margin-top: 8px; color: #3c3c43; line-height: 1.75; }}
    .news-foot {{ margin-top: 10px; color: var(--muted); font-size: 12px; }}
    .footnote {{ margin-top: 16px; padding: 18px 20px; border-radius: 24px; border: 1px solid var(--border); background: rgba(255,255,255,0.9); color: #4f4f54; line-height: 1.8; }}
    a {{ color: var(--accent); text-decoration: none; }}
    @media (max-width: 1180px) {{
      .hero, .grid-main {{ grid-template-columns: 1fr; }}
      .stats-grid {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }}
      .news-grid {{ grid-template-columns: 1fr; }}
    }}
    @media (max-width: 760px) {{
      .stats-grid {{ grid-template-columns: 1fr 1fr; }}
      h1 {{ font-size: 30px; }}
      .hero-price-main {{ font-size: 38px; }}
      .page {{ padding: 14px; }}
    }}
    @media (max-width: 560px) {{
      .stats-grid {{ grid-template-columns: 1fr; }}
    }}
  </style>
</head>
<body>
  <div class="page">
    <section class="hero">
      <div class="card hero-main">
        <div class="chip">简洁专业看板</div>
        <h1>{escape(meta['company_name'])} ({escape(meta['symbol'])})</h1>
        <div class="sub">生成时间：{escape(context['generated_at'])} ｜ 分析区间：{escape(context['period_label'])} ｜ 市场：{escape(meta.get('exchange', 'US Market'))}</div>
        <div class="hero-price">
          <div class="hero-price-main">{metrics['current_price']:.2f} {escape(meta.get('currency', 'USD'))}</div>
          <div class="hero-change {change_class}">{metrics['price_change']:+.2f} ｜ {_format_pct(metrics['price_change_pct'])}</div>
        </div>
      </div>
      <div class="card hero-side">
        <div class="summary-box">
          <div class="summary-title">核心判断</div>
          <div class="summary-big">{escape(metrics['conclusion'])}</div>
          <div class="summary-text">{escape(context['period_summary']['style'])}</div>
        </div>
        <div class="summary-box">
          <div class="summary-title">重点观察</div>
          <ul class="takeaways">{takeaway_items}</ul>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="section-head">
        <div class="section-title">核心指标</div>
        <div class="section-note">只保留汇报最常用的关键数字</div>
      </div>
      <div class="stats-grid">{stat_cards}</div>
    </section>

    <section class="section grid-main">
      <div class="card panel">
        <div class="section-head">
          <div class="section-title">价格走势</div>
          <div class="section-note">主图优先，支持 hover、缩放、图例开关</div>
        </div>
        {price_html}
        <div class="chart-note">这张图用来先看方向，再看均线位置。若价格持续站上中短期均线，通常意味着趋势还在延续；若反复跌回均线下方，则更像震荡或回撤修复。</div>
      </div>
      <div class="mini-stack">
        <div class="card panel">
          <div class="section-head"><div class="section-title">成交量</div><div class="section-note">看资金活跃度</div></div>
          {volume_html}
          <div class="chart-note">{escape(context['commentary']['volume'])}</div>
        </div>
        <div class="card panel">
          <div class="section-head"><div class="section-title">技术摘要</div><div class="section-note">简洁人话</div></div>
          <div class="mini-stack">
            <div class="mini-card"><div class="mini-title">均线</div><div class="mini-text">{escape(context['commentary']['ma'])}</div></div>
            <div class="mini-card"><div class="mini-title">RSI</div><div class="mini-text">{escape(context['commentary']['rsi'])}</div></div>
            <div class="mini-card"><div class="mini-title">MACD</div><div class="mini-text">{escape(context['commentary']['macd'])}</div></div>
            <div class="mini-card"><div class="mini-title">支撑 / 压力</div><div class="mini-text">{escape(context['commentary']['support_resistance'])}</div></div>
          </div>
        </div>
      </div>
    </section>

    <section class="section grid-main">
      <div class="card panel">
        <div class="section-head"><div class="section-title">技术指标</div><div class="section-note">RSI 与 MACD</div></div>
        {tech_html}
      </div>
      <div class="card panel">
        <div class="section-head"><div class="section-title">短期情景观察</div><div class="section-note">谨慎使用，不可视为投资建议</div></div>
        {_forecast_html_block(context['forecast'])}
      </div>
    </section>

    <section class="section">
      <div class="section-head"><div class="section-title">近期事件</div><div class="section-note">只保留最近、最值得讲的动态</div></div>
      <div class="news-grid">{''.join(news_cards)}</div>
    </section>

    <section class="footnote">
      <strong>风险提示：</strong>本报告用于数据查询、图表可视化和研究交流，不构成投资建议。短期情景观察只是基于近期价格、成交量、技术指标和公开新闻做出的概率化推演。财报、政策、行业事件和黑天鹅都可能快速改变走势。
    </section>
  </div>
</body>
</html>
    """

    html_path.write_text(html, encoding="utf-8")
    return {
        "output_dir": str(output_dir),
        "html": str(html_path),
        "markdown": str(markdown_path),
        "csv": str(price_csv_path),
        "json": str(json_path),
    }
