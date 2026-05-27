from django.shortcuts import render

from .forms import RedditURLForm
from .services.reddit_service import fetch_reddit_post_data, RedditServiceError
from .services.sentiment_service import (
    analyze_comment_batch,
    calculate_sentiment_statistics,
    SentimentServiceError,
)


def build_results_context(reddit_data):
    comments = reddit_data.get("comments", [])
    sentiment_stats = reddit_data.get("sentiment_stats", {})

    most_positive_comments = sorted(
        comments,
        key=lambda comment: comment.get("compound", 0),
        reverse=True,
    )[:3]

    most_negative_comments = sorted(
        comments,
        key=lambda comment: comment.get("compound", 0),
    )[:3]

    chart_data = {
        "labels": ["Positive", "Negative", "Neutral"],
        "counts": [
            sentiment_stats.get("positive_count", 0),
            sentiment_stats.get("negative_count", 0),
            sentiment_stats.get("neutral_count", 0),
        ],
        "percentages": [
            sentiment_stats.get("positive_percentage", 0),
            sentiment_stats.get("negative_percentage", 0),
            sentiment_stats.get("neutral_percentage", 0),
        ],
    }

    discussion_summary = {
        "dominant_sentiment": sentiment_stats.get("overall_sentiment", "Neutral"),
        "analyzed_comments": sentiment_stats.get("total", 0),
        "positive_percentage": sentiment_stats.get("positive_percentage", 0),
        "negative_percentage": sentiment_stats.get("negative_percentage", 0),
        "neutral_percentage": sentiment_stats.get("neutral_percentage", 0),
    }

    return {
        "reddit_data": reddit_data,
        "chart_data": chart_data,
        "most_positive_comments": most_positive_comments,
        "most_negative_comments": most_negative_comments,
        "discussion_summary": discussion_summary,
    }


def index(request):
    if request.method == "POST":
        form = RedditURLForm(request.POST)

        if form.is_valid():
            reddit_url = form.cleaned_data["reddit_url"]

            try:
                reddit_data = fetch_reddit_post_data(reddit_url)

                analyzed_comments = analyze_comment_batch(
                    reddit_data.get("comments", [])
                )

                sentiment_stats = calculate_sentiment_statistics(
                    analyzed_comments
                )

                reddit_data["comments"] = analyzed_comments
                reddit_data["sentiment_stats"] = sentiment_stats

                return render(
                    request,
                    "analyzer/results.html",
                    build_results_context(reddit_data),
                )

            except RedditServiceError as error:
                form.add_error("reddit_url", str(error))

            except SentimentServiceError as error:
                form.add_error("reddit_url", str(error))

    else:
        form = RedditURLForm()

    return render(
        request,
        "analyzer/index.html",
        {
            "form": form,
        },
    )


def results(request):
    return render(request, "analyzer/results.html")
