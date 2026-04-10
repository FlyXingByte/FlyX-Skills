from __future__ import annotations

import math
from typing import Any

import pandas as pd


POSITIVE_NEWS = ["beat", "strong", "upgrade", "partnership", "growth", "record", "surge", "expands", "launch"]
NEGATIVE_NEWS = ["miss", "cut", "downgrade", "lawsuit", "probe", "delay", "warning", "decline", "fall"]



def _news_score(news_items: list[dict[str, Any]]) -> int:
    score = 0
    for item in news_items[:6]:
        text = f"{item.get('title', '')} {item.get('summary', '')}".lower()
        if any(token in text for token in POSITIVE_NEWS):
            score += 1
        if any(token in text for token in NEGATIVE_NEWS):
            score -= 1
    return score



def _score_bias(metrics: dict[str, Any], indicators_df: pd.DataFrame, news_items: list[dict[str, Any]]) -> tuple[int, list[str]]:
    latest = indicators_df.iloc[-1] if not indicators_df.empty else pd.Series(dtype=float)
    score = 0
    reasons: list[str] = []

    ma20 = float(latest.get("MA20", metrics.get("ma20", 0)) or 0)
    ma60 = float(latest.get("MA60", metrics.get("ma60", 0)) or 0)
    close_price = float(latest.get("Close", metrics["current_price"]))
    rsi = float(latest.get("RSI14", metrics.get("rsi14", 50)) or 50)
    macd_hist = float(latest.get("MACDHist", metrics.get("macd_hist", 0)) or 0)
    volume_ratio = float(metrics.get("volume_ratio", 1.0) or 1.0)

    if close_price > ma20 > 0:
        score += 1
        reasons.append("价格仍站上20日均线")
    if ma20 > ma60 > 0:
        score += 1
        reasons.append("20日均线位于60日均线上方")
    if 52 <= rsi <= 68:
        score += 1
        reasons.append("RSI 位于偏强但未极热区间")
    elif rsi >= 72:
        score -= 1
        reasons.append("RSI 偏高，短线过热风险增加")
    elif rsi <= 40:
        score -= 1
        reasons.append("RSI 偏弱，反弹持续性待确认")

    if macd_hist > 0:
        score += 1
        reasons.append("MACD 动能仍偏正")
    elif macd_hist < 0:
        score -= 1
        reasons.append("MACD 动能偏弱")

    if volume_ratio >= 1.15:
        score += 1
        reasons.append("成交量高于近20日均值")
    elif volume_ratio <= 0.85:
        score -= 1
        reasons.append("成交量偏弱，跟随资金有限")

    news_score = _news_score(news_items)
    if news_score > 0:
        score += 1
        reasons.append("近期新闻情绪偏正")
    elif news_score < 0:
        score -= 1
        reasons.append("近期新闻情绪偏负")

    return score, reasons



def _scenario_label(score: int) -> tuple[str, str]:
    if score >= 4:
        return "震荡偏强", "中等"
    if score >= 2:
        return "偏强震荡", "中等偏低"
    if score <= -3:
        return "震荡偏弱", "中等"
    if score <= -1:
        return "偏弱整理", "中等偏低"
    return "中性震荡", "偏低"



def _clamp(value: float, lower: float, upper: float) -> float:
    return max(lower, min(upper, value))



def generate_forecast(metrics: dict[str, Any], indicators_df: pd.DataFrame, news_items: list[dict[str, Any]], horizon_days: int = 5) -> dict[str, Any]:
    if indicators_df.empty or len(indicators_df) < 25:
        return {
            "available": False,
            "title": "短期情景观察信号不足",
            "summary": "当前可用历史样本不足，无法形成相对稳妥的 3 到 5 个交易日情景观察。",
            "scenarios": [],
            "drivers": ["历史数据不足"],
            "confidence": "低",
            "disclaimer": "样本不足时，不应对短期方向做强判断。",
        }

    score, reasons = _score_bias(metrics, indicators_df, news_items)
    bias, confidence = _scenario_label(score)

    last_close = float(metrics["current_price"])
    support = float(metrics.get("support", last_close * 0.97))
    resistance = float(metrics.get("resistance", last_close * 1.03))
    annualized_vol = float(metrics.get("volatility_annualized", 0.25) or 0.25)
    sigma = last_close * annualized_vol * math.sqrt(horizon_days / 252)
    sigma = max(sigma, last_close * 0.012)

    drift = _clamp(score * 0.0032, -0.016, 0.016)
    baseline_low = last_close * (1 + drift) - sigma * 0.72
    baseline_high = last_close * (1 + drift) + sigma * 0.72
    optimistic_low = max(last_close, resistance * 0.995)
    optimistic_high = resistance + sigma * 1.1
    risk_high = min(last_close, support * 1.005)
    risk_low = max(0.01, support - sigma * 1.1)

    scenarios = [
        {
            "name": "基准情景",
            "probability": "50% 左右",
            "description": f"若没有新的强催化，未来 {horizon_days} 个交易日更可能围绕 {baseline_low:.2f} ~ {baseline_high:.2f} 区间波动，整体偏向 {bias}。",
            "trigger": "趋势、均线和量能维持现状，市场继续按当前节奏交易。",
        },
        {
            "name": "乐观情景",
            "probability": "20%~30%",
            "description": f"若价格在放量配合下重新站稳 {resistance:.2f} 附近，短线才有机会进一步抬升到 {optimistic_low:.2f} ~ {optimistic_high:.2f}。",
            "trigger": "量能改善，且新闻或板块情绪继续偏正。",
        },
        {
            "name": "风险情景",
            "probability": "20% 左右",
            "description": f"若跌破 {support:.2f} 一带支撑，价格可能继续回踩 {risk_low:.2f} ~ {risk_high:.2f}。",
            "trigger": "财报、指引、宏观消息或板块回撤导致情绪转弱。",
        },
    ]

    return {
        "available": True,
        "title": f"未来 {horizon_days} 个交易日情景观察",
        "summary": f"结合趋势、均线、RSI、MACD、成交量与新闻因素，短期更接近“{bias}”节奏，但这个判断只适合作为观察框架。",
        "scenarios": scenarios,
        "drivers": reasons,
        "confidence": confidence,
        "horizon_days": horizon_days,
        "disclaimer": "以下内容仅是基于近期数据的概率化情景推演，不能理解为价格承诺、交易信号或投资建议。",
    }
