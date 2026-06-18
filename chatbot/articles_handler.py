# chatbot/articles_handler.py

import json
import random
import re
from typing import List, Dict, Set

# Stores the last article shown per user
last_article_cache = {}

# Stores article keys already shown to each user.
# This helps the chatbot avoid repeating the same article when the user asks
# for another/new/different article.
shown_article_history = {}


GENERIC_ARTICLE_REQUEST_WORDS = {
    "a", "an", "the", "article", "articles", "another", "new", "different",
    "next", "one", "suggest", "recommend", "give", "show", "me", "can",
    "you", "please", "read", "more", "want", "to", "i", "would", "like"
}


def _article_key(article: Dict) -> str:
    """Create a stable key for an article so duplicates can be avoided."""
    if not article:
        return ""

    article_id = article.get("ArticleId") or article.get("id")
    if article_id:
        return f"id:{article_id}"

    title = str(article.get("title", "")).strip().lower()
    author = str(article.get("author", "")).strip().lower()
    category = str(article.get("category", "")).strip().lower()

    return f"{title}|{author}|{category}"


def _get_all_articles() -> List[Dict]:
    """Return featured + popular articles in one list."""
    articles_data = load_articles()

    if not articles_data:
        return []

    all_articles = []

    featured = articles_data.get("featured", {})
    if featured:
        all_articles.append(featured)

    all_articles.extend(articles_data.get("popular", []))

    unique_articles = []
    seen_keys = set()

    for article in all_articles:
        key = _article_key(article)
        if key and key not in seen_keys:
            seen_keys.add(key)
            unique_articles.append(article)

    return unique_articles


def _remember_article(user_id: int, article: Dict):
    """Save last article and remember that it was already shown."""
    if not article:
        return

    last_article_cache[user_id] = article

    if user_id not in shown_article_history:
        shown_article_history[user_id] = set()

    key = _article_key(article)
    if key:
        shown_article_history[user_id].add(key)


def _meaningful_article_query(query: str) -> str:
    """
    Remove generic words from article requests.
    Example:
    'can you suggest another article?' -> ''
    'another nutrition article' -> 'nutrition'
    """
    words = re.findall(r"\b[a-zA-Z0-9]+\b", (query or "").lower())
    useful_words = [
        word for word in words
        if word not in GENERIC_ARTICLE_REQUEST_WORDS and len(word) > 2
    ]
    return " ".join(useful_words)



def load_articles():
    """Load articles from JSON with UTF-8 encoding"""
    try:
        # ✅ FIX: Add encoding='utf-8' to handle special characters
        with open('assets/articles.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print("Error: articles.json not found in assets folder")
        return {}
    except UnicodeDecodeError as e:
        print(f"Error loading articles (encoding issue): {e}")
        return {}
    except Exception as e:
        print(f"Error loading articles: {e}")
        return {}


def search_articles(query: str) -> List[Dict]:
    """Search articles by keyword"""
    articles_data = load_articles()

    if not articles_data:
        return []

    query = query.lower()
    results = []

    # Search in featured article
    featured = articles_data.get("featured", {})
    if any(keyword in featured.get("title", "").lower() or
           keyword in featured.get("body", "").lower()
           for keyword in query.split()):
        results.append(featured)

    # Search in popular articles
    for article in articles_data.get("popular", []):
        if any(keyword in article.get("title", "").lower() or
               keyword in article.get("body", "").lower()
               for keyword in query.split()):
            results.append(article)

    return results


def get_random_article(exclude_keys: Set[str] = None) -> Dict:
    """Get a random article, optionally avoiding excluded article keys."""
    all_articles = _get_all_articles()

    if not all_articles:
        return {}

    exclude_keys = exclude_keys or set()
    candidates = [
        article for article in all_articles
        if _article_key(article) not in exclude_keys
    ]

    if not candidates:
        candidates = all_articles

    return random.choice(candidates)


def get_next_article(user_id: int, query: str = "") -> Dict:
    """
    Get a new article for the user without repeating the last/article history
    whenever possible.
    """
    seen_keys = shown_article_history.get(user_id, set()).copy()
    last_key = _article_key(last_article_cache.get(user_id, {}))

    meaningful_query = _meaningful_article_query(query)

    if meaningful_query:
        candidate_articles = search_articles(meaningful_query)
    else:
        candidate_articles = _get_all_articles()

    if not candidate_articles:
        candidate_articles = _get_all_articles()

    fresh_candidates = [
        article for article in candidate_articles
        if _article_key(article) not in seen_keys
    ]

    if fresh_candidates:
        return random.choice(fresh_candidates)

    not_last_candidates = [
        article for article in candidate_articles
        if _article_key(article) != last_key
    ]

    if not_last_candidates:
        return random.choice(not_last_candidates)

    all_articles = _get_all_articles()
    not_last_any = [
        article for article in all_articles
        if _article_key(article) != last_key
    ]

    if not_last_any:
        return random.choice(not_last_any)

    return candidate_articles[0] if candidate_articles else {}


def format_article(article: Dict, user_id: int, full: bool = False) -> str:
    """Format article for display"""
    if not article:
        return "No articles available at the moment."

    # Save last article for "read more" and avoid repeating it later
    _remember_article(user_id, article)

    title = article.get("title", "Untitled")
    category = article.get("category", "")
    author = article.get("author", "")

    response = f"[b]{title}[/b]\n"
    response += f"{category}\n"
    response += f"{author}\n\n"

    body = article.get("body", "")

    if full:
        response += body
    else:
        preview = body[:300] + "..." if len(body) > 300 else body
        response += preview
        response += "\n\nWant to read more? Just ask!"

    return response


def get_full_article(user_id: int) -> str:
    """Return full content of last shown article"""
    article = last_article_cache.get(user_id)

    if not article:
        return "No article to continue. Ask me for an article first."

    return format_article(article, user_id=user_id, full=True)