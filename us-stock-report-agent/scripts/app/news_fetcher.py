from __future__ import annotations

from datetime import datetime
import re
from typing import Any
from urllib.parse import quote

import requests
import yfinance as yf


SEARCH_URL = "https://query1.finance.yahoo.com/v1/finance/search"
TRANSLATE_URL = "https://translate.googleapis.com/translate_a/single"
CATEGORY_KEYWORDS = {
    "财报与指引": ["earnings", "revenue", "guidance", "profit", "forecast", "quarter"],
    "产品与业务": ["launch", "product", "ai", "chip", "model", "service", "vehicle"],
    "评级与观点": ["upgrade", "downgrade", "target", "analyst", "rating"],
    "政策与风险": ["lawsuit", "probe", "regulation", "tariff", "ban", "investigation"],
    "交易与市场情绪": ["surge", "fall", "rally", "selloff", "volatility", "market cap"],
}
POSITIVE_WORDS = ["beat", "strong", "record", "growth", "upgrade", "partnership", "expands", "surge"]
NEGATIVE_WORDS = ["miss", "cut", "delay", "probe", "lawsuit", "warning", "downgrade", "decline", "fall"]
TRANSLATION_CACHE: dict[str, str] = {}



def _format_ts(ts: Any) -> str:
    try:
        return datetime.fromtimestamp(int(ts)).strftime("%Y-%m-%d %H:%M")
    except Exception:
        return "时间未知"



def _needs_translation(text: str) -> bool:
    if not text:
        return False
    return bool(re.search(r"[A-Za-z]", text))



def _translate_to_zh(text: str, timeout: int = 8) -> str:
    stripped = (text or "").strip()
    if not stripped or not _needs_translation(stripped):
        return stripped
    if stripped in TRANSLATION_CACHE:
        return TRANSLATION_CACHE[stripped]

    params = f"client=gtx&sl=auto&tl=zh-CN&dt=t&q={quote(stripped)}"
    url = f"{TRANSLATE_URL}?{params}"
    try:
        response = requests.get(url, timeout=timeout, headers={"User-Agent": "Mozilla/5.0"})
        response.raise_for_status()
        payload = response.json()
        translated = "".join(part[0] for part in payload[0] if part and part[0]).strip()
        if translated:
            TRANSLATION_CACHE[stripped] = translated
            return translated
    except Exception:
        pass
    return stripped



def _classify_category(text: str) -> str:
    lower = text.lower()
    for label, keywords in CATEGORY_KEYWORDS.items():
        if any(word in lower for word in keywords):
            return label
    return "综合动态"



def _sentiment(text: str) -> str:
    lower = text.lower()
    pos = sum(1 for word in POSITIVE_WORDS if word in lower)
    neg = sum(1 for word in NEGATIVE_WORDS if word in lower)
    if pos > neg:
        return "偏正面"
    if neg > pos:
        return "偏负面"
    return "中性"



def _impact_summary(title: str, summary: str, category: str, sentiment: str) -> str:
    title_lower = title.lower()
    if category == "财报与指引":
        return f"这条消息更像财报或经营指引相关变量，对短线预期差和估值波动影响更直接，当前情绪判断为{sentiment}。"
    if category == "评级与观点":
        return f"这条消息属于分析师或市场观点变化，通常会影响短线交易情绪，当前情绪判断为{sentiment}。"
    if category == "政策与风险":
        return f"这条消息涉及监管或风险事件，容易放大波动，当前情绪判断为{sentiment}。"
    if "ai" in title_lower or category == "产品与业务":
        return f"这条消息更偏业务进展或产品催化，可能改变市场对增长节奏的预期，当前情绪判断为{sentiment}。"
    return f"这条消息属于近期市场动态，可能对短期资金关注度形成边际影响，当前情绪判断为{sentiment}。"



def _normalize_news_items(raw_items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    normalized: list[dict[str, Any]] = []
    for item in raw_items:
        content = item.get("content") or {}
        raw_title = item.get("title") or content.get("title") or "无标题"
        raw_summary = item.get("summary") or content.get("summary") or ""
        provider = item.get("publisher") or content.get("provider", {}).get("displayName") or "Yahoo Finance"
        published = item.get("providerPublishTime") or content.get("pubDate") or item.get("published_at")
        click = item.get("link") or content.get("canonicalUrl", {}).get("url") or item.get("url") or ""
        text = f"{raw_title} {raw_summary}"
        category = _classify_category(text)
        sentiment = _sentiment(text)
        title = _translate_to_zh(raw_title)
        summary = _translate_to_zh(raw_summary)
        normalized.append(
            {
                "title": title,
                "summary": summary,
                "publisher": provider,
                "published_at": _format_ts(published),
                "link": click,
                "category": category,
                "sentiment": sentiment,
                "impact": _impact_summary(raw_title, raw_summary, category, sentiment),
                "original_title": raw_title,
                "original_summary": raw_summary,
            }
        )
    return normalized



def _fetch_from_yfinance(symbol: str) -> list[dict[str, Any]]:
    try:
        ticker = yf.Ticker(symbol)
        raw_items = getattr(ticker, "news", []) or []
        return _normalize_news_items(raw_items)
    except Exception:
        return []



def _fetch_from_search(query: str, max_items: int, timeout: int = 12) -> list[dict[str, Any]]:
    params = {
        "q": query,
        "quotesCount": 0,
        "newsCount": max_items,
        "enableFuzzyQuery": True,
    }
    try:
        response = requests.get(SEARCH_URL, params=params, timeout=timeout)
        response.raise_for_status()
        payload = response.json()
        return _normalize_news_items(payload.get("news", []))
    except Exception:
        return []



def fetch_news(symbol: str, company_name: str, max_items: int = 8) -> list[dict[str, Any]]:
    items = _fetch_from_yfinance(symbol)
    if not items:
        items = _fetch_from_search(company_name or symbol, max_items=max_items)
    if not items:
        return [
            {
                "title": "近期新闻抓取不足",
                "summary": "行情数据已生成，但公开新闻元数据不足，事件驱动区将以数据面解释为主。",
                "publisher": "系统提示",
                "published_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "link": "",
                "category": "综合动态",
                "sentiment": "中性",
                "impact": "当前没有稳定抓到足够的公开新闻元数据，因此事件驱动判断需要降低权重。",
            }
        ]
    return items[:max_items]
