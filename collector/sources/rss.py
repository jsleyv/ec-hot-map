
"""Small RSS/Atom reader. Only reads explicitly configured public feeds."""
from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html import unescape
from typing import Any
from urllib.parse import urlparse

import feedparser
import requests

USER_AGENT = "ECHotMapCollector/1.0 (+public-interest project; respectful feed reader)"


def clean_text(value: Any) -> str:
    text = unescape(re.sub(r"<[^>]+>", " ", str(value or "")))
    return re.sub(r"\s+", " ", text).strip()


def parse_time(entry: Any) -> str | None:
    for key in ("published", "updated", "created"):
        value = entry.get(key)
        if value:
            try:
                dt = parsedate_to_datetime(value)
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                return dt.astimezone(timezone.utc).isoformat()
            except (TypeError, ValueError, OverflowError):
                pass

    for key in ("published_parsed", "updated_parsed"):
        value = entry.get(key)
        if value:
            try:
                dt = datetime(*value[:6], tzinfo=timezone.utc)
                return dt.isoformat()
            except (TypeError, ValueError):
                pass

    return None


def stable_id(source_id: str, url: str, title: str) -> str:
    raw = f"{source_id}|{url}|{title}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:20]


def read_feed(source: dict[str, Any], timeout: int = 20) -> list[dict[str, Any]]:
    url = source.get("url", "")
    parsed = urlparse(url)

    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError(
            f"Source {source.get('source_id')} must use a valid HTTPS URL"
        )

    response = requests.get(
        url,
        timeout=timeout,
        headers={"User-Agent": USER_AGENT}
    )
    response.raise_for_status()

    feed = feedparser.parse(response.content)

    if feed.bozo and not feed.entries:
        raise ValueError(f"Could not parse feed: {source.get('name')}")

    records = []
    keywords = [k.lower() for k in source.get("keywords", [])]
    excludes = [k.lower() for k in source.get("exclude_keywords", [])]

    for entry in feed.entries:
        title = clean_text(entry.get("title"))
        summary = clean_text(
            entry.get("summary") or entry.get("description")
        )
        content = f"{title} {summary}".strip()
        lower = content.lower()

        if not content or (
            keywords and not any(k in lower for k in keywords)
        ):
            continue

        if any(k in lower for k in excludes):
            continue

        link = str(entry.get("link") or "").strip()

        if not link.startswith("https://"):
            continue

        records.append({
            "id": stable_id(source["source_id"], link, title),
            "city_id": source.get("_city_id"),
            "title": title[:240],
            "description": summary[:1000] or title[:1000],
            "source": source.get("name", source["source_id"]),
            "source_url": link,
            "source_type": source.get("trust", "unverified"),
            "category": source.get("default_category", "other"),
            "event_time": None,
            "reported_time": parse_time(entry),
            "lat": None,
            "lng": None,
            "location_text": None,
            "approximate_time": True,
            "needs_review": True
        })

    return records
