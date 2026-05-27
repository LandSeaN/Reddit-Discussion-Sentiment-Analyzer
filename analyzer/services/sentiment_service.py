import nltk
from nltk.sentiment import SentimentIntensityAnalyzer


class SentimentServiceError(Exception):
    """Custom exception for sentiment analysis errors."""
    pass


def ensure_vader_lexicon():

    try:
        nltk.data.find("sentiment/vader_lexicon.zip")
    except LookupError:
        nltk.download("vader_lexicon")


def get_sentiment_analyzer():
    try:
        ensure_vader_lexicon()
        return SentimentIntensityAnalyzer()
    except Exception as error:
        raise SentimentServiceError(f"Could not initialize VADER: {error}")


def classify_sentiment(compound_score):

    if compound_score >= 0.05:
        return "Positive"

    if compound_score <= -0.05:
        return "Negative"

    return "Neutral"


def calculate_confidence(scores):

    positive = scores.get("pos", 0)
    negative = scores.get("neg", 0)
    neutral = scores.get("neu", 0)

    confidence = max(positive, negative, neutral)

    return round(confidence * 100, 2)


def analyze_sentiment(text):

    if not text or not isinstance(text, str):
        return {
            "sentiment": "Neutral",
            "confidence": 0,
            "compound": 0,
            "scores": {
                "neg": 0,
                "neu": 1,
                "pos": 0,
                "compound": 0,
            },
        }

    try:
        analyzer = get_sentiment_analyzer()
        scores = analyzer.polarity_scores(text)

        compound = scores.get("compound", 0)
        sentiment = classify_sentiment(compound)
        confidence = calculate_confidence(scores)

        return {
            "sentiment": sentiment,
            "confidence": confidence,
            "compound": compound,
            "scores": scores,
        }

    except Exception as error:
        raise SentimentServiceError(f"Sentiment analysis failed: {error}")


def analyze_comment_batch(comments):

    analyzed_comments = []

    for comment in comments:
        body = comment.get("body", "")

        try:
            sentiment_result = analyze_sentiment(body)

            analyzed_comment = {
                **comment,
                "sentiment": sentiment_result["sentiment"],
                "confidence": sentiment_result["confidence"],
                "compound": sentiment_result["compound"],
                "scores": sentiment_result["scores"],
            }

            analyzed_comments.append(analyzed_comment)

        except SentimentServiceError:
            analyzed_comments.append(
                {
                    **comment,
                    "sentiment": "Neutral",
                    "confidence": 0,
                    "compound": 0,
                    "scores": {
                        "neg": 0,
                        "neu": 1,
                        "pos": 0,
                        "compound": 0,
                    },
                }
            )

    return analyzed_comments


def calculate_sentiment_statistics(comments):

    total = len(comments)

    positive_count = sum(1 for comment in comments if comment.get("sentiment") == "Positive")
    negative_count = sum(1 for comment in comments if comment.get("sentiment") == "Negative")
    neutral_count = sum(1 for comment in comments if comment.get("sentiment") == "Neutral")

    if total == 0:
        return {
            "total": 0,
            "positive_count": 0,
            "negative_count": 0,
            "neutral_count": 0,
            "positive_percentage": 0,
            "negative_percentage": 0,
            "neutral_percentage": 0,
            "overall_sentiment": "Neutral",
        }

    positive_percentage = round((positive_count / total) * 100, 2)
    negative_percentage = round((negative_count / total) * 100, 2)
    neutral_percentage = round((neutral_count / total) * 100, 2)

    sentiment_counts = {
        "Positive": positive_count,
        "Negative": negative_count,
        "Neutral": neutral_count,
    }

    overall_sentiment = max(sentiment_counts, key=sentiment_counts.get)

    return {
        "total": total,
        "positive_count": positive_count,
        "negative_count": negative_count,
        "neutral_count": neutral_count,
        "positive_percentage": positive_percentage,
        "negative_percentage": negative_percentage,
        "neutral_percentage": neutral_percentage,
        "overall_sentiment": overall_sentiment,
    }