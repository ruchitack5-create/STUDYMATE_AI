
def build_study_roadmap(topics, completed_topics, daily_hours, goal, exam_date):
    """Create a useful roadmap without requiring Gemini."""

    analysis = analyse_curriculum(topics, completed_topics)

    pending = [
        item for item in analysis
        if item["status"] != "Completed"
    ]

    if not pending:
        return "🎉 Congratulations! You have completed all curriculum topics."

    lines = [
        "## 🎯 Your Personalized Learning Roadmap",
        f"**Goal:** {goal}",
        f"**Available study time:** {daily_hours} hours/day",
        f"**Target date:** {exam_date}",
        "",
        "## 📍 Study Checkpoints"
    ]

    elapsed_hours = 0
    subject_groups = {}

    for item in pending:
        subject_groups.setdefault(item["subject"], []).append(item)

    for subject, subject_topics in subject_groups.items():
        lines.append(f"\n### 📚 Milestone: {subject}")

        subject_hours = sum(item["hours"] for item in subject_topics)
        elapsed_hours += subject_hours

        days_needed = math.ceil(elapsed_hours / daily_hours)
        milestone_date = min(
            date.today() + timedelta(days=max(days_needed, 1)),
            exam_date
        )

        lines.append(
            f"**Target:** Complete this subject's pending topics "
            f"by {milestone_date}."
        )

        for item in subject_topics:
            topic = item["topic"]
            difficulty = item["difficulty"]
            hours = item["hours"]

            lines.append(f"\n**☑ Checkpoint: {topic}**")
            lines.append(f"- Estimated study time: {hours} hours")
            lines.append(f"- Difficulty: {difficulty}/5")
            lines.append(
                f"- Activity: {get_activity(difficulty)}"
            )
            lines.append(
                f"- Completion test: Explain {topic} in your own "
                "words without notes and solve at least 5 "
                "relevant practice questions."
            )

            if item["prerequisites"]:
                lines.append(
                    "- Prerequisites: "
                    + ", ".join(item["prerequisites"])
                )

        lines.append(
            "\n**Milestone completion criteria:** "
            "Complete the listed topics, check your understanding, "
            "and revise any concepts you found difficult."
        )

    lines.extend([
        "\n## 🔁 Revision Milestones",
        "- Revise today's topics briefly before ending your study session.",
        "- Revisit important concepts after 2 days.",
        "- Take a short practice test at the end of each subject.",
        "- Review incorrect answers and repeat weak topics.",
        "",
        "## ⭐ Final Achievement",
        "Complete all subject milestones and attempt a mixed revision test."
    ])

    return "\n".join(lines)


def get_gemini_recommendations(
    topics,
    completed_topics,
    daily_hours,
    goal,
    exam_date
):
    """Use Gemini when configured; otherwise use the built-in roadmap."""

    fallback = build_study_roadmap(
        topics,
        completed_topics,
        daily_hours,
        goal,
        exam_date
    )

    if not GEMINI_AVAILABLE:
        return fallback

    try:
        api_key = st.secrets.get("GEMINI_API_KEY", "")

        model_name = st.secrets.get(
            "GEMINI_MODEL",
            "gemini-2.5-flash"
        )

        if not api_key:
            return fallback

        client = genai.Client(api_key=api_key)

        prompt = f"""
You are STUDYMATE AI, an adaptive academic mentor.

Create a detailed, actionable personalized study roadmap.

STUDENT GOAL:
{goal}

AVAILABLE STUDY HOURS PER DAY:
{daily_hours}

TARGET DATE:
{exam_date}

CURRICULUM:
{json.dumps(topics, indent=2)}

COMPLETED TOPICS:
{json.dumps(list(completed_topics), indent=2)}

Generate these sections:

1. STUDENT PROGRESS ANALYSIS
- Identify completed and pending topics.
- Identify weak areas based only on available information.
- Identify prerequisite dependencies.

2. TOPIC-WISE STUDY CHECKPOINTS
For every pending topic provide:
- Specific learning tasks.
- Estimated study time.
- Recommended learning activity.
- A practical task or exercise.
- A measurable completion criterion.

3. SUBJECT-WISE MILESTONES
- Create milestones for each subject.
- Give a realistic target date.
- State exactly what the student must finish.
- Respect prerequisites.

4. WEEKLY LEARNING TARGETS
- Divide the pending workload into achievable targets.
- Respect the available daily study hours.
- Do not schedule more hours than available.

5. REVISION AND SELF-ASSESSMENT
- Suggest revision intervals.
- Include practice tests and self-assessment.
- Explain how students can identify weak topics.

6. FINAL COMPLETION MILESTONE
- Suggest a final revision and assessment plan.

IMPORTANT RULES:
- Never mark unfinished topics as completed.
- Do not invent curriculum topics.
- Respect prerequisites.
- Use the supplied target date.
- Be realistic about available study hours.
- Give specific actions rather than generic motivational advice.
- Use clear headings, checklists and student-friendly language.
"""

        response = client.models.generate_content(
            model=model_name,
            contents=prompt
        )

        if response.text:
            return response.text

        return fallback

    except Exception:
        # The application remains functional even if Gemini fails.
        return fallback
