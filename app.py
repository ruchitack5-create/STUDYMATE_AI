
import streamlit as st
import pandas as pd
import json
import math
from datetime import date, timedelta

# Optional Gemini integration
try:
    from google import genai
    GEMINI_AVAILABLE = True
except ImportError:
    genai = None
    GEMINI_AVAILABLE = False


# PAGE CONFIGURATION - MUST BE BEFORE OTHER STREAMLIT UI
st.set_page_config(
    page_title="STUDYMATE AI",
    page_icon="📚",
    layout="wide"
)


# --------------------------------------------------
# BUILT-IN CURRICULUM
# General starter topics, not an official syllabus.
# --------------------------------------------------

SAMPLE_CURRICULUM = [
    # OOPS WITH JAVA
    {"subject": "OOPS with Java", "topic": "Java Fundamentals", "difficulty": 2, "hours": 2, "prerequisites": []},
    {"subject": "OOPS with Java", "topic": "Classes and Objects", "difficulty": 2, "hours": 2, "prerequisites": ["Java Fundamentals"]},
    {"subject": "OOPS with Java", "topic": "Constructors and Methods", "difficulty": 3, "hours": 2, "prerequisites": ["Classes and Objects"]},
    {"subject": "OOPS with Java", "topic": "Inheritance", "difficulty": 3, "hours": 3, "prerequisites": ["Classes and Objects"]},
    {"subject": "OOPS with Java", "topic": "Polymorphism", "difficulty": 4, "hours": 3, "prerequisites": ["Inheritance"]},
    {"subject": "OOPS with Java", "topic": "Abstraction and Encapsulation", "difficulty": 3, "hours": 2, "prerequisites": ["Classes and Objects"]},
    {"subject": "OOPS with Java", "topic": "Exception Handling", "difficulty": 3, "hours": 2, "prerequisites": ["Java Fundamentals"]},

    # FDS
    {"subject": "FDS", "topic": "Introduction to Data Structures", "difficulty": 1, "hours": 1, "prerequisites": []},
    {"subject": "FDS", "topic": "Arrays", "difficulty": 2, "hours": 2, "prerequisites": ["Introduction to Data Structures"]},
    {"subject": "FDS", "topic": "Stacks", "difficulty": 3, "hours": 2, "prerequisites": ["Arrays"]},
    {"subject": "FDS", "topic": "Queues", "difficulty": 3, "hours": 2, "prerequisites": ["Arrays"]},
    {"subject": "FDS", "topic": "Linked Lists", "difficulty": 3, "hours": 3, "prerequisites": ["Introduction to Data Structures"]},
    {"subject": "FDS", "topic": "Trees Basics", "difficulty": 4, "hours": 3, "prerequisites": ["Linked Lists"]},

    # DSA
    {"subject": "DSA", "topic": "Algorithm Analysis", "difficulty": 3, "hours": 2, "prerequisites": []},
    {"subject": "DSA", "topic": "Searching Algorithms", "difficulty": 2, "hours": 2, "prerequisites": ["Algorithm Analysis"]},
    {"subject": "DSA", "topic": "Sorting Algorithms", "difficulty": 3, "hours": 3, "prerequisites": ["Algorithm Analysis"]},
    {"subject": "DSA", "topic": "Recursion", "difficulty": 3, "hours": 2, "prerequisites": ["Algorithm Analysis"]},
    {"subject": "DSA", "topic": "Graph Algorithms", "difficulty": 4, "hours": 4, "prerequisites": ["Trees Basics"]},
    {"subject": "DSA", "topic": "Dynamic Programming", "difficulty": 5, "hours": 4, "prerequisites": ["Recursion"]},

    # EMBEDDED SYSTEMS
    {"subject": "Embedded Systems", "topic": "Embedded Systems Fundamentals", "difficulty": 2, "hours": 2, "prerequisites": []},
    {"subject": "Embedded Systems", "topic": "Microcontroller Architecture", "difficulty": 3, "hours": 3, "prerequisites": ["Embedded Systems Fundamentals"]},
    {"subject": "Embedded Systems", "topic": "8051 Architecture", "difficulty": 3, "hours": 3, "prerequisites": ["Microcontroller Architecture"]},
    {"subject": "Embedded Systems", "topic": "Embedded C Programming", "difficulty": 3, "hours": 3, "prerequisites": ["Embedded Systems Fundamentals"]},
    {"subject": "Embedded Systems", "topic": "Sensors and Interfacing", "difficulty": 4, "hours": 3, "prerequisites": ["Microcontroller Architecture"]},
    {"subject": "Embedded Systems", "topic": "Serial Communication Protocols", "difficulty": 4, "hours": 3, "prerequisites": ["Microcontroller Architecture"]},

    # DDCO
    {"subject": "DDCO", "topic": "Number Systems and Conversions", "difficulty": 2, "hours": 2, "prerequisites": []},
    {"subject": "DDCO", "topic": "Boolean Algebra", "difficulty": 3, "hours": 2, "prerequisites": ["Number Systems and Conversions"]},
    {"subject": "DDCO", "topic": "Logic Gates", "difficulty": 2, "hours": 2, "prerequisites": ["Boolean Algebra"]},
    {"subject": "DDCO", "topic": "Combinational Circuits", "difficulty": 3, "hours": 3, "prerequisites": ["Logic Gates"]},
    {"subject": "DDCO", "topic": "Sequential Circuits", "difficulty": 4, "hours": 3, "prerequisites": ["Combinational Circuits"]},
    {"subject": "DDCO", "topic": "Computer Organization Basics", "difficulty": 3, "hours": 3, "prerequisites": ["Number Systems and Conversions"]},

    # MATHEMATICS
    {"subject": "MATHEMATICS", "topic": "Matrices", "difficulty": 3, "hours": 3, "prerequisites": []},
    {"subject": "MATHEMATICS", "topic": "Differential Calculus", "difficulty": 3, "hours": 3, "prerequisites": []},
    {"subject": "MATHEMATICS", "topic": "Integral Calculus", "difficulty": 4, "hours": 3, "prerequisites": ["Differential Calculus"]},
    {"subject": "MATHEMATICS", "topic": "Differential Equations", "difficulty": 4, "hours": 3, "prerequisites": ["Differential Calculus"]},
    {"subject": "MATHEMATICS", "topic": "Probability", "difficulty": 3, "hours": 2, "prerequisites": []},
    {"subject": "MATHEMATICS", "topic": "Statistics", "difficulty": 3, "hours": 2, "prerequisites": ["Probability"]},

    # PAI
    {"subject": "PAI", "topic": "Introduction to Artificial Intelligence", "difficulty": 2, "hours": 2, "prerequisites": []},
    {"subject": "PAI", "topic": "Intelligent Agents", "difficulty": 3, "hours": 2, "prerequisites": ["Introduction to Artificial Intelligence"]},
    {"subject": "PAI", "topic": "Problem Solving and Search", "difficulty": 3, "hours": 3, "prerequisites": ["Intelligent Agents"]},
    {"subject": "PAI", "topic": "Knowledge Representation", "difficulty": 4, "hours": 3, "prerequisites": ["Introduction to Artificial Intelligence"]},
    {"subject": "PAI", "topic": "Reasoning Under Uncertainty", "difficulty": 4, "hours": 3, "prerequisites": ["Knowledge Representation"]},
    {"subject": "PAI", "topic": "Machine Learning Fundamentals", "difficulty": 4, "hours": 4, "prerequisites": ["Introduction to Artificial Intelligence"]},
]


# --------------------------------------------------
# STYLING
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background: linear-gradient(
        135deg, #101326, #191638, #101326
    );
    color: #f4f1ff;
}
h1, h2, h3 {
    color: #d8c8ff !important;
}
div.stButton > button,
div.stDownloadButton > button {
    background: linear-gradient(90deg, #7047eb, #9b68ff);
    color: white;
    border: 0;
    border-radius: 10px;
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# CURRICULUM FUNCTIONS
# --------------------------------------------------

def load_curriculum(uploaded_file):
    if uploaded_file is None:
        return [dict(item) for item in SAMPLE_CURRICULUM]

    try:
        if uploaded_file.name.lower().endswith(".json"):
            data = json.load(uploaded_file)
        else:
            data = pd.read_csv(uploaded_file).to_dict(
                orient="records"
            )

        if isinstance(data, dict):
            data = data.get("topics", [])

        cleaned = []

        for row in data:
            prerequisites = row.get("prerequisites", [])

            if isinstance(prerequisites, str):
                prerequisites = [
                    p.strip()
                    for p in prerequisites.split(",")
                    if p.strip()
                ]

            cleaned.append({
                "subject": str(row["subject"]).strip(),
                "topic": str(row["topic"]).strip(),
                "difficulty": int(row.get("difficulty", 3)),
                "hours": float(row.get("hours", 2)),
                "prerequisites": prerequisites
            })

        return cleaned

    except Exception as exc:
        st.error(f"Could not read curriculum: {exc}")
        return [dict(item) for item in SAMPLE_CURRICULUM]


def validate_curriculum(topics):
    errors = []
    names = [item["topic"] for item in topics]

    if not topics:
        errors.append("Curriculum is empty.")

    if len(names) != len(set(names)):
        errors.append("Topic names must be unique.")

    known = set(names)

    for item in topics:
        if not item.get("subject") or not item.get("topic"):
            errors.append("Every topic needs a subject and topic.")

        if not 1 <= int(item.get("difficulty", 3)) <= 5:
            errors.append(
                f"Difficulty for {item['topic']} must be 1 to 5."
            )

        if float(item.get("hours", 0)) <= 0:
            errors.append(
                f"Hours for {item['topic']} must be greater than zero."
            )

        for pre in item.get("prerequisites", []):
            if pre not in known:
                errors.append(
                    f"Unknown prerequisite '{pre}' for {item['topic']}."
                )

    return errors


def prerequisite_order(topics, completed_topics):
    by_name = {item["topic"]: item for item in topics}
    pending = set(by_name) - set(completed_topics)
    added = set(completed_topics)
    ordered = []

    while pending:
        ready = [
            name for name in pending
            if all(
                pre in added
                for pre in by_name[name].get("prerequisites", [])
            )
        ]

        if not ready:
            ordered.extend(by_name[name] for name in sorted(pending))
            break

        ready.sort(
            key=lambda name: (
                -int(by_name[name].get("difficulty", 3)),
                by_name[name]["subject"],
                name
            )
        )

        for name in ready:
            ordered.append(by_name[name])
            added.add(name)
            pending.remove(name)

    return ordered


def analyse_curriculum(topics, completed_topics):
    results = []

    total_hours = sum(float(x["hours"]) for x in topics)
    completed_hours = sum(
        float(x["hours"])
        for x in topics
        if x["topic"] in completed_topics
    )

    for item in topics:
        done = item["topic"] in completed_topics

        missing = [
            pre for pre in item.get("prerequisites", [])
            if pre not in completed_topics
        ]

        priority = (
            int(item["difficulty"]) * 2
            + (2 if missing else 0)
            + (1 if not done else 0)
        )

        results.append({
            **item,
            "status": "Completed" if done else "Pending",
            "missing_prerequisites": missing,
            "priority": priority
        })

    completed_count = sum(
        1 for x in topics
        if x["topic"] in completed_topics
    )

    progress = (
        completed_count / len(topics) * 100
        if topics else 0
    )

    return results, progress, total_hours - completed_hours


def get_activity(difficulty):
    if difficulty <= 2:
        return (
            "Read the concept, make short notes, "
            "and solve 3 basic examples."
        )

    if difficulty == 3:
        return (
            "Study the concept, follow one worked example, "
            "and solve 5 practice questions."
        )

    if difficulty == 4:
        return (
            "Review theory, solve 5 varied problems, "
            "and explain the method aloud."
        )

    return (
        "Break the topic into subtopics, solve advanced "
        "problems, and complete a mini-test."
    )


# --------------------------------------------------
# TIMETABLE
# --------------------------------------------------

def generate_timetable(
    topics, completed_topics, daily_hours, exam_date
):
    pending = prerequisite_order(topics, completed_topics)

    plan = []
    current_date = date.today()
    day_number = 1
    remaining_today = float(daily_hours)

    for item in pending:
        needed = float(item["hours"])

        while needed > 0:
            if current_date > exam_date:
                return plan

            if remaining_today <= 0:
                day_number += 1
                current_date += timedelta(days=1)
                remaining_today = float(daily_hours)

            allocated = min(needed, remaining_today)

            plan.append({
                "Day": day_number,
                "Date": current_date.isoformat(),
                "Subject": item["subject"],
                "Topic": item["topic"],
                "Hours": round(allocated, 2),
                "Difficulty": item["difficulty"]
            })

            needed -= allocated
            remaining_today -= allocated

    return plan


# --------------------------------------------------
# BUILT-IN STUDY ROADMAP
# --------------------------------------------------

def build_study_roadmap(
    topics, completed_topics, daily_hours, goal, exam_date
):
    analysis, progress, remaining_hours = analyse_curriculum(
        topics, completed_topics
    )

    pending = prerequisite_order(topics, completed_topics)

    if not pending:
        return (
            "## 🎉 Congratulations!\n\n"
            "You have completed all curriculum topics. "
            "Now attempt a mixed practice test and revise "
            "the concepts you found difficult."
        )

    lines = [
        "# Your STUDYMATE AI Learning Roadmap",
        f"**Goal:** {goal}",
        f"**Daily study time:** {daily_hours} hours",
        f"**Target date:** {exam_date}",
        f"**Progress:** {progress:.1f}%",
        f"**Pending workload:** {remaining_hours:.1f} hours",
        "",
        "## Topic-wise study checkpoints"
    ]

    elapsed_hours = 0.0
    subject_hours = {}

    for item in pending:
        subject_hours[item["subject"]] = (
            subject_hours.get(item["subject"], 0)
            + float(item["hours"])
        )

    for item in pending:
        elapsed_hours += float(item["hours"])

        days_needed = max(
            1, math.ceil(elapsed_hours / daily_hours)
        )

        target_date = min(
            date.today() + timedelta(days=days_needed - 1),
            exam_date
        )

        lines.extend([
            f"### {item['subject']} — {item['topic']}",
            f"- Study time: {item['hours']} hours",
            f"- Difficulty: {item['difficulty']}/5",
            f"- Learning activity: {get_activity(item['difficulty'])}",
            "- Completion test: Explain the topic without notes "
            "and solve at least 5 practice questions or complete "
            "one practical exercise.",
            f"- Target checkpoint: {target_date}"
        ])

        if item.get("prerequisites"):
            lines.append(
                "- Prerequisites: "
                + ", ".join(item["prerequisites"])
            )

        lines.append("")

    lines.append("## Subject milestones")

    running_hours = 0.0

    for subject, hours in subject_hours.items():
        running_hours += hours

        days_needed = max(
            1, math.ceil(running_hours / daily_hours)
        )

        milestone_date = min(
            date.today() + timedelta(days=days_needed - 1),
            exam_date
        )

        lines.append(
            f"- **{subject}:** Complete {hours:.1f} pending "
            f"hours by {milestone_date}."
        )

    lines.extend([
        "",
        "## Revision milestones",
        "- Spend 10 minutes recalling each day's topics without notes.",
        "- Revisit difficult topics after 2 days.",
        "- Take a short test after completing each subject.",
        "- Record mistakes and revise weak concepts.",
        "",
        "## Final milestone",
        "- Complete all pending topics.",
        "- Attempt a mixed test covering all subjects.",
        "- Review incorrect answers and revise prerequisites."
    ])

    estimated_days = math.ceil(
        remaining_hours / daily_hours
    )

    if (
        date.today() + timedelta(days=estimated_days - 1)
        > exam_date
    ):
        lines.append(
            "\n**Workload warning:** The estimated workload may "
            "not fit before the target date. Consider prioritising "
            "important topics or adjusting your study schedule."
        )

    return "\n".join(lines)


# --------------------------------------------------
# GEMINI AI + FALLBACK
# --------------------------------------------------

def get_gemini_recommendations(
    topics, completed_topics, daily_hours, goal, exam_date
):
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

Create a detailed and realistic personalized study roadmap.

STUDENT GOAL:
{goal}

AVAILABLE DAILY STUDY HOURS:
{daily_hours}

TARGET DATE:
{exam_date}

CURRICULUM:
{json.dumps(topics, ensure_ascii=False)}

COMPLETED TOPICS:
{json.dumps(sorted(list(completed_topics)), ensure_ascii=False)}

Generate:

1. STUDENT PROGRESS ANALYSIS
- Completed and pending topics.
- Weak areas only where evidence is available.
- Prerequisite dependencies.

2. TOPIC-WISE CHECKPOINTS
For every pending topic:
- Specific learning tasks.
- Estimated study time.
- Learning activity.
- Practical exercise.
- Measurable completion criterion.

3. SUBJECT-WISE MILESTONES
- Target dates.
- Exact topics to complete.
- Respect prerequisites.

4. WEEKLY LEARNING TARGETS
- Achievable weekly goals.
- Respect available daily hours.

5. REVISION AND SELF-ASSESSMENT
- Revision intervals.
- Practice tests.
- Weak-topic identification.

6. FINAL COMPLETION MILESTONE
- Final revision.
- Mixed assessment.

IMPORTANT:
- Do not invent curriculum topics.
- Do not mark unfinished topics as completed.
- Respect prerequisites.
- Do not exceed daily study hours.
- Be realistic about the target date.
- Use specific actions, headings and checklists.
"""

        response = client.models.generate_content(
            model=model_name,
            contents=prompt
        )

        if response.text:
            return response.text

        return fallback

    except Exception:
        return fallback


# --------------------------------------------------
# APP HEADER
# --------------------------------------------------

st.title("📚 STUDYMATE AI")
st.subheader("Your Personal Adaptive Learning Planner")

st.write(
    "Understand your curriculum, track your progress, "
    "and build a personalized study roadmap."
)

st.caption(
    "The built-in curriculum is a general starter outline, "
    "not a verified official university syllabus."
)


# --------------------------------------------------
# STUDENT PROFILE
# --------------------------------------------------

st.sidebar.title("🎓 Student Profile")

student_name = st.sidebar.text_input(
    "Student name (optional)"
)

education = st.sidebar.text_input(
    "Education level",
    placeholder="e.g. BE / BTech"
)

branch = st.sidebar.text_input(
    "Course / Branch",
    placeholder="e.g. AIML"
)

semester = st.sidebar.text_input(
    "Semester / Year",
    placeholder="e.g. 3rd semester"
)

daily_hours = st.sidebar.slider(
    "Available study hours per day",
    1, 12, 3
)

goal = st.sidebar.selectbox(
    "Your current goal",
    [
        "Prepare for semester examinations",
        "Understand concepts deeply",
        "Improve problem-solving skills",
        "Prepare for competitive examinations",
        "Complete the syllabus"
    ]
)

exam_date = st.sidebar.date_input(
    "Target exam / completion date",
    value=date.today() + timedelta(days=30),
    min_value=date.today()
)


# --------------------------------------------------
# CURRICULUM INPUT
# --------------------------------------------------

st.divider()
st.header("1. Curriculum")

st.write(
    "Your built-in curriculum is ready. "
    "You can start without uploading any file."
)

uploaded_file = st.file_uploader(
    "Optional: Upload your own curriculum (JSON or CSV)",
    type=["json", "csv"]
)

curriculum = load_curriculum(uploaded_file)
errors = validate_curriculum(curriculum)

if errors:
    for error in errors:
        st.error(error)
    st.stop()

subjects = sorted(set(
    item["subject"] for item in curriculum
))

st.success(
    f"Loaded {len(curriculum)} topics "
    f"across {len(subjects)} subjects."
)

with st.expander("View curriculum topics"):
    for subject in subjects:
        st.markdown(f"### {subject}")

        for item in curriculum:
            if item["subject"] == subject:
                st.write(
                    f"• {item['topic']} "
                    f"({item['hours']} hours)"
                )


# --------------------------------------------------
# PROGRESS TRACKING
# --------------------------------------------------

st.divider()
st.header("2. Track Your Learning Progress")

topic_names = [
    item["topic"] for item in curriculum
]

if "completed_topics" not in st.session_state:
    st.session_state.completed_topics = []

st.session_state.completed_topics = [
    topic for topic in st.session_state.completed_topics
    if topic in topic_names
]

completed_topics = set(
    st.multiselect(
        "Select the topics you have completed",
        options=topic_names,
        default=st.session_state.completed_topics
    )
)

st.session_state.completed_topics = list(
    completed_topics
)

analysis, progress, remaining_hours = analyse_curriculum(
    curriculum, completed_topics
)

col1, col2, col3 = st.columns(3)

col1.metric(
    "Overall progress",
    f"{progress:.1f}%"
)

col2.metric(
    "Completed topics",
    f"{len(completed_topics)} / {len(curriculum)}"
)

col3.metric(
    "Remaining study hours",
    f"{remaining_hours:.1f}"
)

st.progress(int(progress))


# --------------------------------------------------
# CURRICULUM ANALYSIS
# --------------------------------------------------

st.divider()
st.header("3. Curriculum Analysis")

analysis_df = pd.DataFrame([
    {
        "Subject": item["subject"],
        "Topic": item["topic"],
        "Difficulty": item["difficulty"],
        "Hours": item["hours"],
        "Status": item["status"],
        "Priority": item["priority"],
        "Missing prerequisites": (
            ", ".join(item["missing_prerequisites"])
            or "None"
        )
    }
    for item in analysis
])

st.dataframe(
    analysis_df,
    use_container_width=True,
    hide_index=True
)

pending_topics = [
    item for item in analysis
    if item["status"] == "Pending"
]

if pending_topics:
    st.markdown("### Topics needing attention")

    highest_priority = sorted(
        pending_topics,
        key=lambda item: item["priority"],
        reverse=True
    )[:5]

    for item in highest_priority:
        st.write(
            f"• {item['topic']} — "
            f"priority {item['priority']}"
        )


# --------------------------------------------------
# PERSONALIZED TIMETABLE
# --------------------------------------------------

st.divider()
st.header("4. Personalized Study Timetable")

st.write(
    "The planner schedules pending topics in prerequisite-first "
    "order and allocates your available daily study hours."
)

if st.button(
    "🗓️ Generate My Study Timetable",
    use_container_width=True
):
    st.session_state.study_timetable = generate_timetable(
        curriculum,
        completed_topics,
        daily_hours,
        exam_date
    )

if "study_timetable" in st.session_state:
    timetable = st.session_state.study_timetable

    if timetable:
        timetable_df = pd.DataFrame(timetable)

        st.dataframe(
            timetable_df,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "⬇ Download Study Timetable",
            data=timetable_df.to_csv(
                index=False
            ).encode("utf-8"),
            file_name="studymate_timetable.csv",
            mime="text/csv"
        )
    else:
        st.success(
            "All topics are completed, or there are no pending topics."
        )


# --------------------------------------------------
# AI CHECKPOINTS AND MILESTONES
# --------------------------------------------------

st.divider()
st.header("5. AI Study Checkpoints & Milestones")

st.write(
    "Generate topic-wise checkpoints, subject milestones, "
    "revision targets and measurable completion goals."
)

if st.button(
    "🤖 Generate My Learning Roadmap",
    use_container_width=True
):
    with st.spinner(
        "Building your personalized study roadmap..."
    ):
        roadmap = get_gemini_recommendations(
            topics=curriculum,
            completed_topics=completed_topics,
            daily_hours=daily_hours,
            goal=goal,
            exam_date=exam_date
        )

        st.session_state.ai_recommendations = roadmap
        st.session_state.roadmap_generated = True

if st.session_state.get("roadmap_generated", False):
    st.markdown(
        st.session_state.get("ai_recommendations", "")
    )

    st.download_button(
        "⬇ Download Learning Roadmap",
        data=st.session_state.get(
            "ai_recommendations", ""
        ),
        file_name="studymate_learning_roadmap.md",
        mime="text/markdown"
    )

if not GEMINI_AVAILABLE:
    st.caption(
        "Gemini package is unavailable. "
        "The built-in planner will still generate your roadmap."
    )
else:
    st.caption(
        "If Gemini is not configured or temporarily unavailable, "
        "the built-in planner is used automatically."
    )


# --------------------------------------------------
# OPTIONAL CURRICULUM FILE HELP
# --------------------------------------------------

with st.expander("How to format an optional curriculum file"):
    st.write("Example JSON format:")

    st.code(
        json.dumps(
            {
                "topics": [
                    {
                        "subject": "Example Subject",
                        "topic": "Example Topic",
                        "difficulty": 3,
                        "hours": 2,
                        "prerequisites": []
                    }
                ]
            },
            indent=2
        ),
        language="json"
    )

    st.write(
        "CSV columns: subject, topic, difficulty, hours, prerequisites. "
        "Separate multiple prerequisite names with commas."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "STUDYMATE AI | Learn smarter. Practice better. Achieve more."
)


