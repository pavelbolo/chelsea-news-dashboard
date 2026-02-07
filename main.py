#!/usr/bin/env python3
"""Chelsea FC Daily News Dashboard - Main orchestrator.

Fetches Chelsea FC news from the past 24h, categorizes articles,
renders an HTML dashboard, and emails it via SendGrid.
"""

import os
import sys
import logging
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from jinja2 import Environment, FileSystemLoader

from news_fetcher import fetch_chelsea_news
from categorizer import categorize_articles, get_top_articles
from email_sender import send_dashboard_email

# Load environment variables
load_dotenv(Path(__file__).parent / ".env")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger(__name__)

CATEGORY_ICONS = {
    "Transfers": "\U0001F4B0",       # money bag
    "Match Results": "\u26BD",       # soccer ball
    "Injuries": "\U0001FA79",        # bandage
    "Rumors": "\U0001F4AC",          # speech balloon
    "Manager Updates": "\U0001F4CB", # clipboard
    "Club News": "\U0001F3DF\uFE0F", # stadium
}


def format_published_at(iso_str: str) -> str:
    """Convert ISO 8601 timestamp to a readable format."""
    try:
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        return dt.strftime("%b %d, %H:%M UTC")
    except (ValueError, AttributeError):
        return iso_str


def build_dashboard_html(
    categorized: dict[str, list[dict]],
    top_articles: list[dict],
    total_articles: int,
) -> str:
    """Render the Jinja2 HTML dashboard template."""
    template_dir = Path(__file__).parent / "templates"
    env = Environment(loader=FileSystemLoader(str(template_dir)), autoescape=True)
    template = env.get_template("dashboard.html")

    # Add formatted timestamps
    for articles in categorized.values():
        for article in articles:
            article["published_at_formatted"] = format_published_at(article["published_at"])
    for article in top_articles:
        article["published_at_formatted"] = format_published_at(article["published_at"])

    max_count = max((len(arts) for arts in categorized.values()), default=1)

    today = datetime.now(timezone.utc).strftime("%A, %B %d, %Y")

    return template.render(
        date=today,
        total_articles=total_articles,
        categorized=categorized,
        top_articles=top_articles,
        category_icons=CATEGORY_ICONS,
        max_count=max_count,
    )


def main():
    # Validate required env vars
    newsapi_key = os.getenv("NEWSAPI_KEY")
    sendgrid_key = os.getenv("SENDGRID_API_KEY")
    from_email = os.getenv("SENDGRID_FROM_EMAIL")
    to_email = os.getenv("TO_EMAIL", "pavelbolo@gmail.com")

    missing = []
    if not newsapi_key or newsapi_key == "your_newsapi_key_here":
        missing.append("NEWSAPI_KEY")
    if not sendgrid_key or sendgrid_key == "your_sendgrid_api_key_here":
        missing.append("SENDGRID_API_KEY")
    if not from_email or from_email == "your_verified_sender@example.com":
        missing.append("SENDGRID_FROM_EMAIL")

    if missing:
        log.error("Missing environment variables: %s", ", ".join(missing))
        log.error("Please set them in the .env file. See .env.example.")
        sys.exit(1)

    # 1. Fetch news
    log.info("Fetching Chelsea FC news from the past 24 hours...")
    articles = fetch_chelsea_news(newsapi_key)
    log.info("Found %d articles.", len(articles))

    if not articles:
        log.info("No articles found. Sending empty dashboard email.")

    # 2. Categorize
    categorized = categorize_articles(articles)
    top_articles = get_top_articles(articles, n=5)

    log.info("Categories: %s", {k: len(v) for k, v in categorized.items()})
    log.info("Top %d articles selected.", len(top_articles))

    # 3. Render HTML
    html = build_dashboard_html(categorized, top_articles, len(articles))

    # 4. Send email
    today = datetime.now(timezone.utc).strftime("%b %d, %Y")
    subject = f"Chelsea FC Daily News - {today}"

    log.info("Sending dashboard email to %s...", to_email)
    send_dashboard_email(sendgrid_key, from_email, to_email, subject, html)
    log.info("Email sent successfully!")


if __name__ == "__main__":
    main()
