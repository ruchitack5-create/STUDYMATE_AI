
from urllib.parse import quote_plus


def generate_youtube_recommendations(
    branch,
    subject,
    topics
):
    """
    Generate topic-wise YouTube learning search links.

    These are YouTube search links, not verified individual videos.
    """

    recommendations = []

    for topic in topics:

        search_query = (
            f"{branch} {subject} {topic} "
            "tutorial for engineering students"
        )

        youtube_url = (
            "https://www.youtube.com/results?search_query="
            + quote_plus(search_query)
        )

        recommendations.append({
            "branch": branch,
            "subject": subject,
            "topic": topic,
            "platform": "YouTube",
            "search_query": search_query,
            "url": youtube_url
        })

    return recommendations


def recommend_for_all_subjects(topic_analysis, branch):
    """Generate YouTube links for all analyzed topics."""

    all_recommendations = []

    for item in topic_analysis:

        if item["branch"] not in [branch, "COMMON"]:
            continue

        result = generate_youtube_recommendations(
            branch=branch,
            subject=item["subject"],
            topics=[item["topic"]]
        )

        all_recommendations.extend(result)

    return all_recommendations
