from __future__ import annotations

import math
from typing import Any

import numpy as np
import pandas as pd


def _safe_float(value: Any, default: float = 0.0) -> float:
    try:
        if pd.isna(value):
            return default
        return float(value)
    except Exception:
        return default



def compute_indicators(daily_df: pd.DataFrame) -> pd.DataFrame:
    df = daily_df.copy()
    if df.empty:
        return df

    df["Return"] = df["Close"].pct_change()
    for window in (5, 10, 20, 60):
        df[f"MA{window}"] = df["Close"].rolling(window).mean()

    delta = df["Close"].diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
    avg_loss = loss.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    df["RSI14"] = 100 - (100 / (1 + rs))

    ema12 = df["Close"].ewm(span=12, adjust=False).mean()
    ema26 = df["Close"].ewm(span=26, adjust=False).mean()
    df["MACD"] = ema12 - ema26
    df["MACDSignal"] = df["MACD"].ewm(span=9, adjust=False).mean()
    df["MACDHist"] = df["MACD"] - df["MACDSignal"]
    df["VolumeMA20"] = df["Volume"].rolling(20).mean()
    return df



def describe_volatility(volatility_annualized: float) -> str:
    if volatility_annualized <= 0.18:
        return "波动相对温和，短线节奏偏稳。"
    if volatility_annualized <= 0.35:
        return "波动处于中等水平，趋势与回撤会交替出现。"
    return "波动偏高，短线放大和回撤风险都更明显。"



def classify_rsi(rsi: float) -> str:
    if math.isnan(rsi):
        return "RSI 数据不足，短线热度判断有限。"
    if rsi >= 70:
        return "RSI 进入偏高区，说明短线情绪较热，追高风险上升。"
    if rsi >= 55:
        return "RSI 位于强弱分界线之上，多头动能略占优。"
    if rsi >= 40:
        return "RSI 处于中性区间，市场更像震荡整理。"
    return "RSI 偏弱，说明短线承压，反弹持续性仍需观察。"



def classify_macd(macd_hist: float) -> str:
    if math.isnan(macd_hist):
        return "MACD 数据不足，趋势拐点信号有限。"
    if macd_hist > 0:
        return "MACD 柱体位于零轴上方，短线趋势动能仍偏正。"
    return "MACD 柱体位于零轴下方，说明短线趋势动能偏弱。"



def classify_ma(close_price: float, ma20: float, ma60: float) -> str:
    if math.isnan(ma20) or math.isnan(ma60):
        return "均线样本不足，长短趋势关系暂不完整。"
    if close_price > ma20 > ma60:
        return "价格位于20日与60日均线之上，整体仍偏多头结构。"
    if close_price > ma20 and ma20 <= ma60:
        return "价格站上20日均线，但中期均线仍在修复阶段。"
    if close_price < ma20 < ma60:
        return "价格位于关键均线下方，当前更偏弱势整理。"
    return "价格与均线交错，说明趋势尚未形成单边共识。"



def build_metrics(price_df: pd.DataFrame, indicators_df: pd.DataFrame, meta: dict[str, Any], period_label: str) -> dict[str, Any]:
    last_row = price_df.iloc[-1]
    first_row = price_df.iloc[0]
    current_price = _safe_float(last_row["Close"])
    interval_return = (current_price / _safe_float(first_row["Close"], 1.0) - 1) if len(price_df) > 1 else 0.0
    high_price = _safe_float(price_df["High"].max())
    low_price = _safe_float(price_df["Low"].min())
    avg_volume = _safe_float(price_df["Volume"].mean())
    latest = indicators_df.iloc[-1] if not indicators_df.empty else last_row

    returns = indicators_df.get("Return") if "Return" in indicators_df else pd.Series(dtype=float)
    volatility = _safe_float(returns.std(), 0.0) * math.sqrt(252) if not returns.empty else 0.0
    volume_ratio = 0.0
    if "VolumeMA20" in indicators_df.columns:
        vol_ma20 = _safe_float(latest.get("VolumeMA20"), 0.0)
        if vol_ma20 > 0:
            volume_ratio = _safe_float(latest.get("Volume"), 0.0) / vol_ma20

    rolling_window = indicators_df.tail(20) if len(indicators_df) >= 20 else indicators_df
    support = _safe_float(rolling_window["Low"].min(), low_price) if not rolling_window.empty else low_price
    resistance = _safe_float(rolling_window["High"].max(), high_price) if not rolling_window.empty else high_price

    close_price = _safe_float(latest.get("Close"), current_price)
    ma20 = _safe_float(latest.get("MA20"), float("nan"))
    ma60 = _safe_float(latest.get("MA60"), float("nan"))
    rsi = _safe_float(latest.get("RSI14"), float("nan"))
    macd_hist = _safe_float(latest.get("MACDHist"), float("nan"))

    conclusion = summarize_conclusion(close_price, ma20, ma60, rsi, macd_hist, interval_return)

    return {
        "period_label": period_label,
        "current_price": current_price,
        "interval_return_pct": interval_return * 100,
        "high_price": high_price,
        "low_price": low_price,
        "avg_volume": avg_volume,
        "market_cap": meta.get("market_cap"),
        "volatility_annualized": volatility,
        "volatility_text": describe_volatility(volatility),
        "volume_ratio": volume_ratio,
        "support": support,
        "resistance": resistance,
        "close_price": close_price,
        "ma20": ma20,
        "ma60": ma60,
        "rsi14": rsi,
        "macd_hist": macd_hist,
        "conclusion": conclusion,
        "price_change": current_price - _safe_float(first_row["Close"], current_price),
        "price_change_pct": interval_return * 100,
    }



def summarize_conclusion(close_price: float, ma20: float, ma60: float, rsi: float, macd_hist: float, interval_return: float) -> str:
    if not math.isnan(ma20) and not math.isnan(ma60):
        if close_price > ma20 > ma60 and macd_hist > 0:
            return "短期震荡偏强，趋势仍占优。"
        if close_price < ma20 < ma60 and macd_hist < 0:
            return "短线承压，回撤风险仍需警惕。"
    if rsi >= 70:
        return "价格仍偏强，但短线热度较高，追高风险增加。"
    if interval_return > 0.08:
        return "区间涨幅较大，当前更像强势上涨后的整理阶段。"
    if interval_return < -0.08:
        return "区间表现偏弱，市场仍在消化前期压力。"
    return "走势以震荡整理为主，方向需要新的催化确认。"



def build_indicator_commentary(metrics: dict[str, Any]) -> dict[str, str]:
    return {
        "ma": classify_ma(metrics["close_price"], metrics["ma20"], metrics["ma60"]),
        "rsi": classify_rsi(metrics["rsi14"]),
        "macd": classify_macd(metrics["macd_hist"]),
        "support_resistance": (
            f"近阶段支撑大致在 {metrics['support']:.2f}，压力大致在 {metrics['resistance']:.2f}，"
            "可用来观察是否继续突破或回踩。"
        ),
        "volatility": metrics["volatility_text"],
        "volume": classify_volume(metrics["volume_ratio"]),
    }



def classify_volume(volume_ratio: float) -> str:
    if volume_ratio >= 1.5:
        return "近期成交量明显放大，说明资金关注度上升。"
    if volume_ratio >= 1.05:
        return "成交量略高于20日均值，说明市场参与度有小幅改善。"
    if volume_ratio <= 0.8:
        return "成交量偏弱，说明追价意愿有限，趋势延续性要打折扣。"
    return "成交量基本维持常态，资金活跃度没有显著异动。"



def build_period_summary(metrics: dict[str, Any]) -> dict[str, str]:
    today_view = (
        f"当天层面看，价格最新位于 {metrics['current_price']:.2f}，"
        f"区间内振幅主要落在 {metrics['low_price']:.2f} 至 {metrics['high_price']:.2f}。"
    )
    week_view = (
        "本周维度更适合结合成交量和关键均线看强弱，"
        f"当前结论偏向：{metrics['conclusion']}"
    )
    chosen_view = (
        f"在“{metrics['period_label']}”这个区间里，累计涨跌幅为 {metrics['interval_return_pct']:.2f}%，"
        f"平均成交量约 {metrics['avg_volume']:.0f}。"
    )
    style = infer_style(metrics)
    return {
        "today": today_view,
        "week": week_view,
        "chosen": chosen_view,
        "style": style,
    }



def infer_style(metrics: dict[str, Any]) -> str:
    if metrics["current_price"] > metrics.get("ma20", 0) and metrics["macd_hist"] > 0:
        return "目前更像上涨延续中的震荡消化。"
    if metrics["current_price"] < metrics.get("ma20", 0) and metrics["macd_hist"] < 0:
        return "目前更像高位回落后的修复或弱势整理。"
    return "目前更像区间震荡，等待新的方向选择。"
