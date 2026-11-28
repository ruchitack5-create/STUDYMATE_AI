
from collections import defaultdict


def estimate_topic_hours(difficulty):
    """Estimate study time based on topic difficulty."""
    hours = {
        "Easy": 0.75,
        "Medium": 1.5,
        "Hard": 2.5
    }
    return hours.get(difficulty, 1.5)


def get_completion(topic, progress):
    """Read completion percentage for a topic."""

    if isinstance(progress, dict):
        return float(progress.get(topic, 0))

    if isinstance(progress, list):
        for item in progress:
            if item.get("topic") == topic:
                return float(item.get("completion", 0))

    return 0.0


def order_topics_by_prerequisites(topics):
    """Place available prerequisite topics before dependent topics."""

    topic_names = {item["topic"] for item in topics}
    topic_map = {item["topic"]: item for item in topics}

    visited = set()
    ordered = []

    def visit(topic_name):
        if topic_name in visited:
            return

        visited.add(topic_name)
        item = topic_map[topic_name]

        for prerequisite in item.get("prerequisites", []):
            if prerequisite in topic_names:
                visit(prerequisite)

        ordered.append(item)

    # Higher priority topics are considered first,
    # while prerequisites are still placed before them.
    sorted_topics = sorted(
        topics,
        key=lambda item: item.get("priority", 0),
        reverse=True
    )

    for item in sorted_topics:
        visit(item["topic"])

    return ordered


def generate_schedule(
    topic_analysis,
    student_profile,
    progress=None
):
    """
    Generate a personalised timetable.

    Required student profile fields:
    daily_available_hours
    study_days_per_week
    exam_days_remaining
    """

    if progress is None:
        progress = {}

    daily_hours = float(
        student_profile.get("daily_available_hours", 2)
    )

    study_days = int(
        student_profile.get("study_days_per_week", 6)
    )

    exam_days = int(
        student_profile.get("exam_days_remaining", 30)
    )

    if daily_hours <= 0:
        raise ValueError("Daily study hours must be greater than zero.")

    if not 1 <= study_days <= 7:
        raise ValueError("Study days per week must be between 1 and 7.")

    if exam_days <= 0:
        raise ValueError("Exam days remaining must be greater than zero.")

    topics = order_topics_by_prerequisites(topic_analysis)

    # Create available study days.
    study_calendar = []

    for day in range(1, exam_days + 1):
        if (day - 1) % 7 < study_days:
            study_calendar.append({
                "day": day,
                "tasks": [],
                "hours_used": 0.0
            })

    schedule = []
    day_index = 0

    for item in topics:

        topic_name = item["topic"]
        completion = max(
            0,
            min(100, get_completion(topic_name, progress))
        )

        if completion >= 100:
            continue

        total_hours = estimate_topic_hours(
            item.get("difficulty", "Medium")
        )

        remaining_hours = total_hours * (1 - completion / 100)

        while remaining_hours > 0 and day_index < len(study_calendar):

            current_day = study_calendar[day_index]

            available_hours = (
                daily_hours - current_day["hours_used"]
            )

            if available_hours <= 0:
                day_index += 1
                continue

            allocated_hours = min(
                remaining_hours,
                available_hours
            )

            task = {
                "subject": item.get("subject", "General"),
                "topic": topic_name,
                "difficulty": item.get("difficulty", "Medium"),
                "hours": round(allocated_hours, 2),
                "priority": item.get("priority", 50),
                "prerequisites": item.get("prerequisites", [])
            }

            current_day["tasks"].append(task)
            current_day["hours_used"] += allocated_hours

            remaining_hours -= allocated_hours

            if current_day["hours_used"] >= daily_hours:
                day_index += 1

    # Remove empty days.
    for day in study_calendar:
        if day["tasks"]:
            day["hours_used"] = round(day["hours_used"], 2)
            schedule.append(day)

    return {
        "total_topics": len(topics),
        "scheduled_topics": len({
            task["topic"]
            for day in schedule
            for task in day["tasks"]
        }),
        "exam_days_remaining": exam_days,
        "daily_available_hours": daily_hours,
        "study_days_per_week": study_days,
        "schedule": schedule
    }
