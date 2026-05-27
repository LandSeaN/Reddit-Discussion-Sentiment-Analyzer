import re
from urllib.parse import urlparse, urlunparse

import requests
from requests.exceptions import Timeout, ConnectionError, RequestException


class RedditServiceError(Exception):
    """Custom exception for Reddit extraction errors."""
    pass


REDDIT_ALLOWED_DOMAINS = {
    "reddit.com",
    "www.reddit.com",
    "old.reddit.com",
}

REQUEST_HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; DiscussionSentimentAnalyzer/1.0)"
}

REQUEST_TIMEOUT = 10


def validate_reddit_post_url(url):
    """
    Accepts only Reddit post URLs.

    Valid:
    https://www.reddit.com/r/subreddit/comments/post_id/title/

    Invalid:
    https://www.reddit.com/r/subreddit/
    """

    parsed_url = urlparse(url)

    if parsed_url.netloc not in REDDIT_ALLOWED_DOMAINS:
        raise RedditServiceError("Only reddit.com post URLs are allowed.")

    pattern = r"^/r/[^/]+/comments/[^/]+"

    if not re.match(pattern, parsed_url.path):
        raise RedditServiceError(
            "Invalid URL. Please enter a Reddit post URL, not a subreddit URL."
        )

    return True


def convert_to_json_url(url):
    """
    Converts a normal Reddit post URL into its public JSON endpoint.

    Example:
    https://www.reddit.com/r/Python/comments/abc123/title/

    Becomes:
    https://www.reddit.com/r/Python/comments/abc123/title/.json
    """

    validate_reddit_post_url(url)

    parsed_url = urlparse(url)

    path = parsed_url.path.rstrip("/")

    if not path.endswith(".json"):
        path = f"{path}/.json"

    json_url = urlunparse(
        (
            "https",
            "www.reddit.com",
            path,
            "",
            "",
            "",
        )
    )

    return json_url


def fetch_reddit_json(json_url):
    """
    Fetches Reddit JSON using requests.
    Handles timeouts, rate limits, HTTP errors, and invalid JSON.
    """

    try:
        response = requests.get(
            json_url,
            headers=REQUEST_HEADERS,
            timeout=REQUEST_TIMEOUT,
        )

        if response.status_code == 429:
            raise RedditServiceError(
                "Reddit rate limit reached. Try again later."
            )

        if response.status_code == 404:
            raise RedditServiceError("Reddit post was not found.")

        if response.status_code == 403:
            raise RedditServiceError(
                "This Reddit post is private, restricted, or unavailable."
            )

        response.raise_for_status()

        try:
            return response.json()
        except ValueError:
            raise RedditServiceError("Reddit returned invalid JSON data.")

    except Timeout:
        raise RedditServiceError("Request to Reddit timed out.")

    except ConnectionError:
        raise RedditServiceError("Could not connect to Reddit.")

    except RequestException as error:
        raise RedditServiceError(f"Reddit request failed: {error}")


def clean_text(text):
    """
    Removes unusable Reddit text.
    """

    if not text:
        return None

    text = text.strip()

    if text.lower() in ["[deleted]", "[removed]"]:
        return None

    return text


def extract_post_data(data):
    """
    Extracts only text-based Reddit post metadata.
    Media fields are intentionally ignored.
    """

    try:
        post_listing = data[0]
        post_children = post_listing["data"]["children"]

        if not post_children:
            raise RedditServiceError("No post data found.")

        post = post_children[0]["data"]

        title = clean_text(post.get("title", "")) or "Untitled"
        body = clean_text(post.get("selftext", "")) or ""

        is_media_post = bool(
            post.get("is_video")
            or post.get("post_hint") in ["image", "hosted:video", "rich:video", "link"]
            or post.get("is_gallery")
        )

        return {
            "post_id": post.get("id", ""),
            "title": title,
            "body": body,
            "author": post.get("author") or "Unknown",
            "subreddit": post.get("subreddit") or "Unknown",
            "score": post.get("score", 0),
            "total_comments": post.get("num_comments", 0),
            "permalink": f"https://www.reddit.com{post.get('permalink', '')}",

            # Text-only project scope
            "is_media_post": is_media_post,
            "media_notice": (
                "This post contains media or an external link. "
                "Media content was ignored. Analysis is based only on title, body text, and comments."
                if is_media_post
                else ""
            ),
        }

    except (IndexError, KeyError, TypeError):
        raise RedditServiceError("Could not extract post data from Reddit JSON.")

def is_bot_or_reverse_image_comment(author, body):
    """
    Filters automated bot comments, especially reverse image search bot comments.
    """

    author = (author or "").lower()
    body = (body or "").lower()

    bot_indicators = [
        "i am a bot",
        "this action was performed automatically",
        "reverse image search",
        "google lens",
        "saucenao",
        "iqdb",
        "tineye",
        "yandex",
        "bing images",
        "contact the moderators",
    ]

    if "bot" in author:
        return True

    return any(indicator in body for indicator in bot_indicators)

def extract_top_level_comments(data, limit=50):
    """
    Extracts top-level comments only from the second Reddit JSON listing.
    Ignores deleted, removed, empty, and MoreComments objects.
    """

    comments = []

    try:
        comment_listing = data[1]
        comment_children = comment_listing["data"]["children"]

        for child in comment_children:
            if len(comments) >= limit:
                break

            if child.get("kind") != "t1":
                continue

            comment = child.get("data", {})
            body = clean_text(comment.get("body", ""))

            author = comment.get("author") or "Unknown"

            if is_bot_or_reverse_image_comment(author, body):
                continue

            if not body:
                continue

            comments.append(
                {
                    "id": comment.get("id", ""),
                    "author": author,
                    "body": body,
                    "score": comment.get("score", 0),
                    "created_utc": comment.get("created_utc"),
                }
            )
        return comments

    except (IndexError, KeyError, TypeError):
        raise RedditServiceError("Could not extract comments from Reddit JSON.")


def fetch_reddit_post_data(url, comment_limit=50):
    """
    Main public function used by Django views.

    Flow:
    1. Validate Reddit post URL
    2. Convert URL to .json endpoint
    3. Fetch JSON
    4. Extract post data
    5. Extract top-level comments
    6. Return structured result
    """

    json_url = convert_to_json_url(url)
    data = fetch_reddit_json(json_url)

    if not isinstance(data, list) or len(data) < 2:
        raise RedditServiceError("Unexpected Reddit JSON structure.")

    post_data = extract_post_data(data)
    comments = extract_top_level_comments(data, limit=comment_limit)

    return {
        "source_url": url,
        "json_url": json_url,
        **post_data,
        "fetched_comments": len(comments),
        "comments": comments,
    }