"""Categorize Chelsea FC news articles by topic."""

import re

# Category definitions: name -> list of keyword patterns
CATEGORIES = {
    "Transfers": [
        r"\btransfer\b", r"\bsign(?:ing|ed|s)?\b", r"\bdeal\b", r"\bloan\b",
        r"\bbid\b", r"\boffer\b", r"\btarget\b", r"\bswoop\b", r"\brelease clause\b",
        r"\bfree agent\b", r"\bcontract\b", r"\brenewal\b", r"\bextension\b",
        r"\bdepart(?:ure|s|ing)?\b", r"\brecruit\b", r"\bacquisition\b",
    ],
    "Match Results": [
        r"\bwin\b", r"\blos[est]\b", r"\bdraw\b", r"\bdefeat(?:ed)?\b",
        r"\bvictory\b", r"\bscore(?:d|s|line)?\b", r"\bgoal\b", r"\bhat[- ]trick\b",
        r"\bhighlight\b", r"\bpremier league\b", r"\bchampions league\b",
        r"\bfa cup\b", r"\bcarabao\b", r"\bfixture\b", r"\bclean sheet\b",
        r"\bpenalt(?:y|ies)\b", r"\bmatchday\b", r"\blineup\b", r"\bline-up\b",
    ],
    "Injuries": [
        r"\binjur(?:y|ed|ies)\b", r"\bfit(?:ness)?\b", r"\bsideline[d]?\b",
        r"\brecovery\b", r"\brehab\b", r"\bhamstring\b", r"\bknee\b",
        r"\bankle\b", r"\bmuscle\b", r"\bsetback\b", r"\bscan\b",
        r"\boperation\b", r"\bsurgery\b", r"\bout for\b",
    ],
    "Rumors": [
        r"\brumou?r\b", r"\breport(?:ed)?ly\b", r"\balleged\b",
        r"\blinked\b", r"\binterest(?:ed)?\b", r"\beye(?:ing|s)?\b",
        r"\bset to\b", r"\bclose to\b", r"\bpoised\b", r"\bcould\b",
        r"\bmay\b", r"\bmight\b", r"\bspeculat\b", r"\bwilling\b",
    ],
    "Manager Updates": [
        r"\bmanager\b", r"\bcoach\b", r"\btactic(?:s|al)?\b",
        r"\bformation\b", r"\bsack(?:ed|ing)?\b", r"\bappoint\b",
        r"\bpress conference\b", r"\bpost[- ]match\b", r"\bpre[- ]match\b",
        r"\bteam selection\b", r"\brotation\b", r"\bstrategy\b",
    ],
    "Club News": [
        r"\bstadium\b", r"\bstamford bridge\b", r"\bowner\b",
        r"\bboard\b", r"\bfinancial\b", r"\brevenue\b", r"\bsponsorship\b",
        r"\bacademy\b", r"\byouth\b", r"\bfan\b", r"\bsupporter\b",
        r"\bkit\b", r"\bjersey\b", r"\bcharity\b", r"\bcommunity\b",
        r"\btraining\b", r"\bcobham\b",
    ],
}


def categorize_article(article: dict) -> str:
    """Return the best-matching category for an article.

    Scores each category by counting keyword matches in the title and description.
    Falls back to 'Club News' if no strong match is found.
    """
    text = f"{article.get('title', '')} {article.get('description', '')}".lower()

    scores: dict[str, int] = {}
    for category, patterns in CATEGORIES.items():
        score = 0
        for pattern in patterns:
            if re.search(pattern, text, re.IGNORECASE):
                score += 1
        scores[category] = score

    best_category = max(scores, key=scores.get)
    if scores[best_category] == 0:
        return "Club News"

    return best_category


def categorize_articles(articles: list[dict]) -> dict[str, list[dict]]:
    """Categorize a list of articles into groups.

    Returns a dict mapping category name -> list of articles.
    """
    categorized: dict[str, list[dict]] = {cat: [] for cat in CATEGORIES}

    for article in articles:
        category = categorize_article(article)
        article["category"] = category
        categorized[category].append(article)

    # Remove empty categories
    return {cat: arts for cat, arts in categorized.items() if arts}


def get_top_articles(articles: list[dict], n: int = 5) -> list[dict]:
    """Return the top N articles (already sorted by popularity from NewsAPI)."""
    return articles[:n]
