"""Fetch Chelsea FC news from NewsAPI.org for the past 24 hours."""

import requests
from datetime import datetime, timedelta, timezone


def fetch_chelsea_news(api_key: str) -> list[dict]:
    """Fetch Chelsea FC news articles from the past 24 hours.

    NewsAPI free tier doesn't support date-range filtering reliably,
    so we fetch the latest articles sorted by publishedAt and filter
    client-side to only include articles from the past 24 hours.

    Returns a list of article dicts with keys:
        title, description, source, url, published_at, url_to_image
    """
    now = datetime.now(timezone.utc)
    # NewsAPI free tier has indexing delays, so we use a 28h window
    # to ensure we don't miss articles near the boundary
    cutoff = now - timedelta(hours=28)

    url = "https://newsapi.org/v2/everything"
    params = {
        "q": "Chelsea AND (football OR FC OR Premier League OR transfer OR match OR player OR manager OR goal)",
        "language": "en",
        "sortBy": "publishedAt",
        "pageSize": 100,
        "apiKey": api_key,
    }

    resp = requests.get(url, params=params, timeout=30)
    resp.raise_for_status()
    data = resp.json()

    if data.get("status") != "ok":
        raise RuntimeError(f"NewsAPI error: {data.get('message', 'Unknown error')}")

    articles = []
    for article in data.get("articles", []):
        # Parse published date and filter to past 24h
        published_str = article.get("publishedAt", "")
        try:
            published_dt = datetime.fromisoformat(published_str.replace("Z", "+00:00"))
        except (ValueError, AttributeError):
            continue

        if published_dt < cutoff:
            continue

        # Skip removed/empty articles
        title = article.get("title") or ""
        if not title or title == "[Removed]":
            continue

        articles.append({
            "title": title,
            "description": article.get("description") or "",
            "source": article.get("source", {}).get("name", "Unknown"),
            "url": article.get("url", ""),
            "published_at": published_str,
            "url_to_image": article.get("urlToImage", ""),
        })

    return articles
