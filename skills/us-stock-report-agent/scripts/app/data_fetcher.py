from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta
import re
from typing import Any

import pandas as pd
import requests
import yfinance as yf


class SkillError(Exception):
    """User-facing error for graceful Chinese messages."""


US_EXCHANGES = {"NMS", "NAS", "NYQ", "ASE", "BTS", "PCX", "NGM", "NCM", "NGM", "NIM"}
PERIOD_ALIASES = {
    "当天": {"kind": "intraday", "period": "5d", "interval": "15m", "label": "当天"},
    "今日": {"kind": "intraday", "period": "5d", "interval": "15m", "label": "当天"},
    "本周": {"kind": "week", "period": "1mo", "interval": "1d", "label": "本周"},
    "最近5个交易日": {"kind": "recent_days", "period": "1mo", "interval": "1d", "days": 5, "label": "最近5个交易日"},
    "最近1个月": {"kind": "standard", "period": "1mo", "interval": "1d", "label": "最近1个月"},
    "最近3个月": {"kind": "standard", "period": "3mo", "interval": "1d", "label": "最近3个月"},
    "最近6个月": {"kind": "standard", "period": "6mo", "interval": "1d", "label": "最近6个月"},
    "最近1年": {"kind": "standard", "period": "1y", "interval": "1d", "label": "最近1年"},
}
DEFAULT_PERIOD = "最近1个月"
SEARCH_URL = "https://query1.finance.yahoo.com/v1/finance/search"
COMMON_NAME_ALIASES = {
    "apple": "AAPL",
    "apple inc": "AAPL",
    "tesla": "TSLA",
    "tesla inc": "TSLA",
    "nvidia": "NVDA",
    "nvidia corporation": "NVDA",
    "microsoft": "MSFT",
    "microsoft corporation": "MSFT",
    "amazon": "AMZN",
    "amazon.com": "AMZN",
    "alphabet": "GOOGL",
    "google": "GOOGL",
    "meta": "META",
    "meta platforms": "META",
    "netflix": "NFLX",
    "amd": "AMD",
    "advanced micro devices": "AMD",
}


@dataclass
class FetchResult:
    symbol: str
    company_name: str
    query: str
    period_label: str
    price_df: pd.DataFrame
    daily_df: pd.DataFrame
    meta: dict[str, Any]



def _looks_like_ticker(text: str) -> bool:
    cleaned = text.strip().upper()
    return bool(re.fullmatch(r"[A-Z][A-Z0-9.\-]{0,7}", cleaned))



def _looks_explicit_ticker(text: str) -> bool:
    raw = text.strip()
    return bool(re.fullmatch(r"[A-Z][A-Z0-9.\-]{0,7}", raw))



def _pick_best_candidate(query: str, candidates: list[dict[str, Any]]) -> dict[str, Any]:
    normalized_query = re.sub(r"\s+", " ", query.strip().lower())

    def score(item: dict[str, Any]) -> tuple[int, int]:
        symbol = (item.get("symbol") or "").strip().lower()
        shortname = (item.get("shortname") or "").strip().lower()
        longname = (item.get("longname") or "").strip().lower()
        exchange = (item.get("exchange") or item.get("exchDisp") or "").upper()
        region = (item.get("region") or "").upper()
        us_bonus = 1 if (region == "US" or exchange in US_EXCHANGES or "NASDAQ" in exchange or "NYSE" in exchange) else 0

        exact_symbol = 1 if symbol == normalized_query else 0
        exact_name = 1 if normalized_query in {shortname, longname} else 0
        partial_name = 1 if normalized_query and (normalized_query in shortname or normalized_query in longname) else 0
        return (exact_symbol * 100 + exact_name * 80 + partial_name * 30 + us_bonus * 10, us_bonus)

    return max(candidates, key=score)



def _normalize_history(df: pd.DataFrame) -> pd.DataFrame:
    if df is None or df.empty:
        return pd.DataFrame()

    data = df.copy()
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = [col[0] for col in data.columns]

    data = data.reset_index()
    first_col = data.columns[0]
    data = data.rename(columns={first_col: "DateTime"})
    data["DateTime"] = pd.to_datetime(data["DateTime"]).dt.tz_localize(None)

    rename_map = {
        "Open": "Open",
        "High": "High",
        "Low": "Low",
        "Close": "Close",
        "Adj Close": "Adj Close",
        "Volume": "Volume",
    }
    data = data.rename(columns=rename_map)
    for col in ["Open", "High", "Low", "Close", "Adj Close", "Volume"]:
        if col not in data.columns:
            data[col] = pd.NA

    data = data.dropna(subset=["Close"]).copy()
    data["Volume"] = pd.to_numeric(data["Volume"], errors="coerce").fillna(0)
    data = data.sort_values("DateTime").reset_index(drop=True)
    return data



def _normalize_company_query(text: str) -> str:
    lowered = text.strip().lower()
    lowered = re.sub(r"[^a-z0-9\s.&-]", " ", lowered)
    lowered = re.sub(r"\s+", " ", lowered).strip()
    return lowered



def _search_candidates(query: str, timeout: int = 12) -> list[dict[str, Any]]:
    params = {
        "q": query,
        "quotesCount": 10,
        "newsCount": 0,
        "listsCount": 0,
        "enableFuzzyQuery": True,
    }
    try:
        response = requests.get(SEARCH_URL, params=params, timeout=timeout)
        response.raise_for_status()
        payload = response.json()
    except Exception as exc:
        raise SkillError(f"公司名解析失败，暂时无法连接 Yahoo Finance 搜索接口: {exc}") from exc

    quotes = payload.get("quotes", [])
    filtered: list[dict[str, Any]] = []
    for item in quotes:
        quote_type = (item.get("quoteType") or "").upper()
        exchange = (item.get("exchange") or item.get("exchDisp") or "").upper()
        region = (item.get("region") or "").upper()
        if quote_type != "EQUITY":
            continue
        if region == "US" or exchange in US_EXCHANGES or "NASDAQ" in exchange or "NYSE" in exchange:
            filtered.append(item)
    return filtered or quotes



def resolve_symbol(query: str) -> dict[str, str]:
    raw = query.strip()
    if not raw:
        raise SkillError("请输入股票代码或公司名。")

    if _looks_explicit_ticker(raw):
        return {"symbol": raw.upper(), "company_name": raw.upper()}

    normalized_company = _normalize_company_query(raw)
    alias_symbol = COMMON_NAME_ALIASES.get(normalized_company)
    if alias_symbol:
        return {"symbol": alias_symbol, "company_name": raw}

    try:
        candidates = _search_candidates(raw)
    except SkillError:
        candidates = []

    if candidates:
        best = _pick_best_candidate(raw, candidates)
        symbol = (best.get("symbol") or "").upper()
        if symbol:
            return {
                "symbol": symbol,
                "company_name": best.get("shortname") or best.get("longname") or raw,
            }

    if _looks_like_ticker(raw):
        return {"symbol": raw.upper(), "company_name": raw.upper()}

    raise SkillError("没能把这个公司名稳定解析成美股代码。你可以直接输入股票代码，或换一个更完整的公司英文名再试一次。")



def parse_period(period: str | None, start: str | None, end: str | None) -> dict[str, Any]:
    if start or end:
        if not (start and end):
            raise SkillError("自定义时间区间需要同时提供 --start 和 --end。")
        start_dt = datetime.strptime(start, "%Y-%m-%d").date()
        end_dt = datetime.strptime(end, "%Y-%m-%d").date()
        if end_dt < start_dt:
            raise SkillError("结束日期不能早于开始日期。")
        return {
            "kind": "custom",
            "label": f"{start_dt.isoformat()} 至 {end_dt.isoformat()}",
            "start": start_dt,
            "end": end_dt,
            "interval": "1d",
        }

    normalized = period or DEFAULT_PERIOD
    if normalized not in PERIOD_ALIASES:
        supported = "、".join(PERIOD_ALIASES.keys())
        raise SkillError(f"不支持的分析区间：{normalized}。可选值：{supported}。")
    return PERIOD_ALIASES[normalized]



def _clip_period_frame(df: pd.DataFrame, config: dict[str, Any]) -> pd.DataFrame:
    if df.empty:
        return df

    clipped = df.copy()
    kind = config["kind"]

    if kind == "intraday":
        latest_date = clipped["DateTime"].dt.date.max()
        clipped = clipped[clipped["DateTime"].dt.date == latest_date]
    elif kind == "week":
        latest_date = clipped["DateTime"].dt.date.max()
        week_start = latest_date - timedelta(days=latest_date.weekday())
        clipped = clipped[clipped["DateTime"].dt.date >= week_start]
    elif kind == "recent_days":
        days = int(config.get("days", 5))
        clipped = clipped.tail(days)
    elif kind == "custom":
        start_dt = pd.Timestamp(config["start"])
        end_dt = pd.Timestamp(config["end"] + timedelta(days=1))
        clipped = clipped[(clipped["DateTime"] >= start_dt) & (clipped["DateTime"] < end_dt)]

    return clipped.reset_index(drop=True)



def _fetch_history(ticker: yf.Ticker, config: dict[str, Any]) -> pd.DataFrame:
    if config["kind"] == "custom":
        history = ticker.history(
            start=config["start"].isoformat(),
            end=(config["end"] + timedelta(days=1)).isoformat(),
            interval=config.get("interval", "1d"),
            auto_adjust=False,
            actions=False,
        )
    else:
        history = ticker.history(
            period=config["period"],
            interval=config["interval"],
            auto_adjust=False,
            actions=False,
            prepost=False,
        )
    return _clip_period_frame(_normalize_history(history), config)



def _fetch_meta(ticker: yf.Ticker, symbol: str, fallback_name: str) -> dict[str, Any]:
    info: dict[str, Any] = {}
    fast_info: dict[str, Any] = {}
    try:
        info = ticker.info or {}
    except Exception:
        info = {}
    try:
        fast = getattr(ticker, "fast_info", None)
        if fast:
            fast_info = dict(fast)
    except Exception:
        fast_info = {}

    company_name = (
        info.get("shortName")
        or info.get("longName")
        or info.get("displayName")
        or fallback_name
        or symbol
    )
    return {
        "symbol": symbol,
        "company_name": company_name,
        "currency": info.get("currency") or fast_info.get("currency") or "USD",
        "exchange": info.get("exchange") or info.get("fullExchangeName") or "US Market",
        "market_cap": info.get("marketCap") or fast_info.get("marketCap"),
        "sector": info.get("sector"),
        "industry": info.get("industry"),
        "website": info.get("website"),
    }



def fetch_stock_data(query: str, period: str | None = None, start: str | None = None, end: str | None = None) -> FetchResult:
    resolved = resolve_symbol(query)
    config = parse_period(period, start, end)
    symbol = resolved["symbol"]
    ticker = yf.Ticker(symbol)

    try:
        price_df = _fetch_history(ticker, config)
        daily_df = _normalize_history(
            ticker.history(period="1y", interval="1d", auto_adjust=False, actions=False)
        )
    except Exception as exc:
        raise SkillError(f"拉取行情数据失败，请稍后再试。原始错误: {exc}") from exc

    if price_df.empty:
        raise SkillError("这个代码没有拿到有效的行情数据。请确认代码是否正确，或稍后再试。")
    if daily_df.empty:
        daily_df = price_df.copy()

    meta = _fetch_meta(ticker, symbol, resolved["company_name"])
    meta["latest_price"] = float(price_df["Close"].iloc[-1])
    meta["data_start"] = str(price_df["DateTime"].iloc[0])
    meta["data_end"] = str(price_df["DateTime"].iloc[-1])

    return FetchResult(
        symbol=symbol,
        company_name=meta["company_name"],
        query=query,
        period_label=config["label"],
        price_df=price_df,
        daily_df=daily_df,
        meta=meta,
    )
