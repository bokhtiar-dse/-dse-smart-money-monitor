"""DSE symbol and Bangladesh market news discovery via Google News RSS.

This is an aggregator, not an official exchange disclosure API. Always open
the source article and verify material disclosures on DSE/BSEC/company pages.
"""
from __future__ import annotations

from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import re
import xml.etree.ElementTree as ET

import pandas as pd
import requests
from urllib.parse import urlparse

RSS_URL = "https://news.google.com/rss/search"
TIMEOUT = 12
POSITIVE = {
    "profit", "profits", "growth", "increase", "increased", "record", "surge",
    "approval", "approved", "expansion", "dividend", "bonus", "award",
    "strong", "upgrade", "partnership", "investment", "revenue up"
}
NEGATIVE = {
    "loss", "losses", "decline", "declined", "fall", "fell", "drop", "dropped",
    "fraud", "penalty", "fine", "default", "suspend", "suspended", "downgrade",
    "investigation", "scam", "weak", "debt", "warning", "lower"
}
CATEGORY_TERMS = {
    "Disclosure / PSI": ("price sensitive", "psi", "disclosure", "dse announcement", "bsec"),
    "Dividend": ("dividend", "cash dividend", "stock dividend", "bonus"),
    "AGM / EGM": ("agm", "egm", "annual general meeting", "extraordinary general"),
    "Financial Results": ("eps", "quarterly", "annual report", "financial result", "revenue", "profit"),
    "Regulatory": ("bsec", "regulator", "penalty", "investigation", "compliance"),
    "Sector / Market": ("market", "sector", "bank", "pharma", "cement", "textile", "energy")
}


def _sentiment(text: str) -> str:
    words = set(re.findall(r"[a-z]+", text.lower()))
    positive = sum(1 for term in POSITIVE if term in text.lower())
    negative = sum(1 for term in NEGATIVE if term in text.lower())
    if positive > negative:
        return "Positive"
    if negative > positive:
        return "Negative"
    return "Neutral"


def _category(text: str) -> str:
    lower = text.lower()
    for category, terms in CATEGORY_TERMS.items():
        if any(term in lower for term in terms):
            return category
    return "General"


def _parse_date(value: str) -> str:
    try:
        parsed = parsedate_to_datetime(value)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    except Exception:
        return "Date unavailable"


def _fetch_feed(query: str, limit: int) -> list[dict]:
    response = requests.get(
        RSS_URL,
        params={"q": query, "hl": "en-BD", "gl": "BD", "ceid": "BD:en"},
        headers={"User-Agent": "Mozilla/5.0 DSE-Smart-Money-Monitor/1.0"},
        timeout=TIMEOUT,
    )
    response.raise_for_status()
    root = ET.fromstring(response.content)
    items = []
    for item in root.findall("./channel/item")[:limit]:
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        source_node = item.find("source")
        source = (source_node.text or "").strip() if source_node is not None else "Google News source"
        publisher_url = source_node.attrib.get("url", "") if source_node is not None else ""
        published = _parse_date(item.findtext("pubDate") or "")
        if not title or not link:
            continue
        combined = title + " " + source
        items.append({
            "Title": title,
            "URL": link,
            "Source": source,
            "Published": published,
            "Category": _category(combined),
            "Sentiment": _sentiment(combined),
            "Source Type": ("Official / Regulator" if any(domain in (urlparse(publisher_url).netloc + " " + urlparse(link).netloc).lower() for domain in ("dse.com.bd", "dsebd.org", "sec.gov.bd", "bsec.gov.bd")) else "Media / Aggregator"),
        })
    return items


def get_symbol_news(symbol: str, limit: int = 30) -> pd.DataFrame:
    symbol = re.sub(r"[^A-Z0-9&._-]", "", str(symbol).upper().strip())
    if not symbol:
        return pd.DataFrame(columns=["Title", "URL", "Source", "Published", "Category", "Sentiment", "Source Type", "Potential Price Relevance"])

    queries = [
        f'"{symbol}" DSE Bangladesh share OR stock',
        f'"{symbol}" site:dse.com.bd OR site:sec.gov.bd Bangladesh',
        "Bangladesh stock market DSE BSEC company disclosure dividend AGM EPS",
    ]
    collected = []
    errors = []
    for query in queries:
        try:
            collected.extend(_fetch_feed(query, max(5, limit // len(queries) + 2)))
        except requests.RequestException as exc:
            errors.append(str(exc))
        except ET.ParseError as exc:
            errors.append(str(exc))

    if not collected and errors:
        raise RuntimeError("News RSS requests failed: " + "; ".join(errors)[:180])

    frame = pd.DataFrame(collected)
    if frame.empty:
        return pd.DataFrame(columns=["Title", "URL", "Source", "Published", "Category", "Sentiment"])
    frame = frame.drop_duplicates(subset=["URL"]).reset_index(drop=True)
    # Prioritise exact-symbol headlines, then official-domain source labels.
    symbol_mask = frame["Title"].str.contains(re.escape(symbol), case=False, na=False)
    official_mask = frame["Source Type"].eq("Official / Regulator")
    frame["_priority"] = symbol_mask.astype(int) * 2 + official_mask.astype(int)
    frame = frame.sort_values(["_priority", "Published"], ascending=[False, False])
    frame["Potential Price Relevance"] = frame["Sentiment"].map({"Positive": "Potentially supportive — verify the disclosure", "Negative": "Potentially adverse — verify the disclosure", "Neutral": "No directional inference"})
    return frame.drop(columns="_priority").head(int(limit)).reset_index(drop=True)
