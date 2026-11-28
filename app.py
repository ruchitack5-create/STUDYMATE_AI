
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
    GEMINI_AVAILABLE = False


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="STUDYMATE AI",
    page_icon="📚",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #101326, #191638, #101326);
    color: white;
}
h1, h2, h3 {
    color: #B9A7FF;
}
div[data-testid="stMetric"] {
    background: rgba(255,255,255,0.07);
    padding: 15px;
    border-radius: 12px;
}
.stButton button {
    background-color: #7657E8;
    color: white;
    border-radius: 10px;
    border: none;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SAMPLE CURRICULUM
# --------------------------------------------------

SAMPLE_CURRICULUM = [
    {
        "subject": "Python Programming",
        "topic": "Variables and Data Types",
        "difficulty": 1,
        "hours": 2,
        "prerequisites": [],
        "status": "Not Started"
    },
    {
        "subject": "Python Programming",
        "topic": "Conditional Statements",
        "difficulty": 2,
        "hours": 2,
        "prerequisites": ["Variables and Data Types"],
        "status": "Not Started"
    },
    {
        "subject": "Python Programming",
        "topic": "Loops",
        "difficulty": 2,
        "hours": 3,
        "prerequisites": ["Conditional Statements"],
        "status": "Not Started"
    },
    {
        "subject": "Data Structures",
        "topic": "Arrays",
        "difficulty": 2,
        "hours": 3,
        "prerequisites": ["Variables and Data Types"],
        "status": "Not Started"
    },
    {
        "subject": "Data Structures",
        "topic": "Linked Lists",
        "difficulty": 3,
        "hours": 4,
        "prerequisites": ["Arrays"],
        "status": "Not Started"
    },
    {
        "subject": "Mathematics",
        "topic": "Matrices",
        "difficulty": 2,
        "hours": 3,
        "prerequisites": [],
        "status": "Not Started"
    },
    {
        "subject": "Mathematics",
        "topic": "Differentiation",
        "difficulty": 3,
        "hours": 4,
        "prerequisites": ["Matrices"],
        "status": "Not Started"
    }
]


# --------------------------------------------------
# CURRICULUM LOADER
# --------------------------------------------------

def load_curriculum(uploaded_file):
    if uploaded_file is None:
        return SAMPLE_CURRICULUM

    filename = uploaded_file.name.lower()

    if filename.endswith(".json"):
        data = json.load(uploaded_file)

        if isinstance(data, dict):
            data = data.get("topics", data.get("curriculum", []))

        if not isinstance(data, list):
            raise ValueError("JSON must contain a list of topics.")

        return data

    if filename.endswith(".csv"):
        df = pd.read_csv(uploaded_file)

        if "prerequisites" in df.columns:
            df["prerequisites"] = df["prerequisites"].fillna("").apply(
                lambda x: [
                    item.strip()
                    for item in str(x).split(";")
                    if item.strip()
                ]
            )

        return df.to_dict(orient="records")

    raise ValueError("Upload a JSON or CSV curriculum file.")


def validate_curriculum(topics):
    required = ["subject", "topic", "difficulty", "hours"]

    for item in topics:
        for field in required:
            if field not in item:
                raise ValueError(f"Missing field: {field}")

        item["difficulty"] = int(item["difficulty"])
        item["hours"] = float(item["hours"])

        if not 1 <= item["difficulty"] <= 5:
            raise ValueError("Difficulty must be between 1 and 5.")

        if item["hours"] <= 0:
            raise ValueError("Topic hours must be greater than zero.")

        item.setdefault("prerequisites", [])
        item.setdefault("status", "Not Started")

        if isinstance(item["prerequisites"], str):
            item["prerequisites"] = [
                x.strip()
                for x in item["prerequisites"].split(";")
                if x.strip()
            ]

    names = [item["topic"] for item in topics]

    if len(names) != len(set(names)):
        raise ValueError("Topic names must be unique.")

    for item in topics:
        for prerequisite in item["prerequisites"]:
            if prerequisite not in names:
                raise ValueError(
                    f"Unknown prerequisite '{prerequisite}' "
                    f"for topic '{item['topic']}'."
                )

    return topics


# --------------------------------------------------
# CURRICULUM ANALYSER
# --------------------------------------------------

def analyse_curriculum(topics, completed_topics):
    results = []

    for item in topics:
        topic = item["topic"]
        difficulty = item["difficulty"]
        hours = item["hours"]
        prerequisites = item["prerequisites"]

        completed = topic in completed_topics

        missing_prerequisites = [
            p for p in prerequisites
            if p not in completed_topics
        ]

        if completed:
            status = "Completed"
        elif missing_prerequisites:
            status = "Prerequisites Pending"
        else:
            status = "Ready"

        # Higher difficulty and lower progress increase priority.
        priority = (
            difficulty * 10
            + min(hours, 10) * 2
            + len(missing_prerequisites) * 5
        )

        if completed:
            priority = 0

        results.append({
            **item,
            "status": status,
            "priority": priority,
            "missing_prerequisites": missing_prerequisites
        })

    return sorted(
        results,
        key=lambda x: x["priority"],
        reverse=True
    )


# --------------------------------------------------
# PERSONALIZED TIMETABLE GENERATOR
# --------------------------------------------------

def generate_timetable(
    topics,
    completed_topics,
    daily_hours,
    exam_date
):
    today = date.today()
    remaining_days = max((exam_date - today).days, 1)

    analysis = analyse_curriculum(topics, completed_topics)

    ready_topics = [
        item for item in analysis
        if item["status"] == "Ready"
    ]

    pending_topics = [
        item for item in analysis
        if item["status"] == "Prerequisites Pending"
    ]

    plan = []
    scheduled_topics = set(completed_topics)
    current_day = 0

    # Schedule topics only after their prerequisites.
    while current_day < remaining_days:
        daily_capacity = float(daily_hours)
        daily_tasks = []

        while daily_capacity > 0:
            available = [
                item for item in analysis
                if item["topic"] not in scheduled_topics
                and all(
                    prerequisite in scheduled_topics
                    for prerequisite in item["prerequisites"]
                )
            ]

            if not available:
                break

            available.sort(
                key=lambda x: x["priority"],
                reverse=True
            )

            selected = available[0]
            allocated = min(
                selected["hours"],
                daily_capacity
            )

            daily_tasks.append({
                "date": str(today + timedelta(days=current_day)),
                "subject": selected["subject"],
                "topic": selected["topic"],
                "study_hours": round(allocated, 2),
                "difficulty": selected["difficulty"],
                "activity": get_activity(selected["difficulty"])
            })

            daily_capacity -= allocated

            # Mark complete in the schedule only when all planned
            # hours for that topic have been allocated.
            remaining_hours = selected["hours"] - allocated

            if remaining_hours <= 0:
                scheduled_topics.add(selected["topic"])
                selected["hours"] = 0
            else:
                selected["hours"] = remaining_hours
                break

        if daily_tasks:
            plan.extend(daily_tasks)

        current_day += 1

        if len(scheduled_topics) >= len(topics):
            break

    unscheduled = [
        item["topic"] for item in analysis
        if item["topic"] not in scheduled_topics
    ]

    return pd.DataFrame(plan), unscheduled


# --------------------------------------------------
# LEARNING ACTIVITY RECOMMENDATIONS
# --------------------------------------------------

def get_activity(difficulty):
    if difficulty <= 2:
        return "Read concepts + basic examples"

    if difficulty <= 3:
        return "Watch tutorial + solve practice questions"

    if difficulty <= 4:
        return "Deep learning + problem solving"

    return "Advanced practice + revision + mock test"


# --------------------------------------------------
# GEMINI AI RECOMMENDATIONS
# --------------------------------------------------

def get_gemini_recommendations(
    topics,
    completed_topics,
    daily_hours,
    goal
):
    if not GEMINI_AVAILABLE:
        return "Gemini package is not installed."

    try:
        api_key = st.secrets.get("GEMINI_API_KEY", "")
        model_name = st.secrets.get(
            "GEMINI_MODEL",
            "gemini-2.5-flash"
        )

        if not api_key:
            return "Gemini API key is not configured. Using the built-in planner."

        client = genai.Client(api_key=api_key)

        prompt = f"""
You are STUDYMATE AI, an educational planning assistant.

STUDENT GOAL:
{goal}

AVAILABLE STUDY HOURS PER DAY:
{daily_hours}

CURRICULUM:
{json.dumps(topics, indent=2)}

COMPLETED TOPICS:
{json.dumps(list(completed_topics))}

Provide:
1. A short analysis of the student's learning progress.
2. The most important topics to focus on.
3. Recommended learning activities.
4. Revision suggestions.
5. Practical study tips.

Respect topic prerequisites.
Do not invent topics outside the supplied curriculum.
Do not mark unfinished topics as completed.
Keep the response clear and student-friendly.
"""

        response = client.models.generate_content(
            model=model_name,
            contents=prompt
        )

        return response.text

    except Exception as error:
        return (
            "AI recommendations are temporarily unavailable. "
            "The timetable can still be generated. "
            f"Details: {str(error)[:250]}"
        )


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "completed_topics" not in st.session_state:
    st.session_state.completed_topics = []

if "study_plan" not in st.session_state:
    st.session_state.study_plan = pd.DataFrame()

if "unscheduled" not in st.session_state:
    st.session_state.unscheduled = []


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("📚 STUDYMATE AI")
st.subheader("Your Personalised Adaptive Study Plan Generator")

st.write(
    "Study smarter with curriculum analysis, "
    "personalised scheduling and AI-powered recommendations."
)

st.divider()


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("Student Profile")

student_name = st.sidebar.text_input(
    "Student name (optional)",
    placeholder="Enter your name"
)

education = st.sidebar.text_input(
    "Education / Course",
    placeholder="Example: BE, BTech, Diploma, BSc"
)

branch = st.sidebar.text_input(
    "Branch / Specialisation",
    placeholder="Example: AIML, CSE, ECE"
)

semester = st.sidebar.text_input(
    "Semester / Study level",
    placeholder="Example: Semester 3"
)

daily_hours = st.sidebar.slider(
    "Available study hours per day",
    min_value=1,
    max_value=12,
    value=3
)

goal = st.sidebar.selectbox(
    "Learning goal",
    [
        "Prepare for upcoming examination",
        "Complete the syllabus",
        "Improve weak subjects",
        "Build strong fundamentals",
        "Prepare for competitive examinations"
    ]
)

exam_date = st.sidebar.date_input(
    "Target exam / completion date",
    value=date.today() + timedelta(days=14),
    min_value=date.today()
)


# --------------------------------------------------
# CURRICULUM INPUT
# --------------------------------------------------

st.header("1. Curriculum Input")

st.write(
    "Upload your curriculum as JSON or CSV. "
    "You can also use the sample curriculum to test the application."
)

uploaded_file = st.file_uploader(
    "Upload curriculum",
    type=["json", "csv"]
)

try:
    curriculum = load_curriculum(uploaded_file)
    curriculum = validate_curriculum(curriculum)

    st.success(
        f"Successfully loaded {len(curriculum)} curriculum topics."
    )

except Exception as error:
    st.error(f"Curriculum error: {error}")
    st.stop()


curriculum_df = pd.DataFrame(curriculum)

with st.expander("View curriculum data"):
    st.dataframe(curriculum_df, use_container_width=True)


# --------------------------------------------------
# PROGRESS TRACKING
# --------------------------------------------------

st.header("2. Learning Progress")

all_topics = [item["topic"] for item in curriculum]

completed_topics = st.multiselect(
    "Select topics you have already completed",
    options=all_topics,
    default=[
        topic for topic in st.session_state.completed_topics
        if topic in all_topics
    ]
)

st.session_state.completed_topics = completed_topics

progress = (
    len(completed_topics) / len(all_topics) * 100
    if all_topics else 0
)

st.progress(progress / 100)

st.metric(
    "Curriculum completion",
    f"{progress:.1f}%"
)


# --------------------------------------------------
# GENERATE STUDY PLAN
# --------------------------------------------------

st.header("3. Generate Personalised Study Plan")

if st.button("✨ Generate My Study Plan", use_container_width=True):

    if not curriculum:
        st.error("Please provide a valid curriculum.")
    elif exam_date < date.today():
        st.error("Please select a valid target date.")
    else:
        plan, unscheduled = generate_timetable(
            topics=[dict(item) for item in curriculum],
            completed_topics=completed_topics,
            daily_hours=daily_hours,
            exam_date=exam_date
        )

        st.session_state.study_plan = plan
        st.session_state.unscheduled = unscheduled

        st.success("Your personalised study plan is ready!")


# --------------------------------------------------
# DISPLAY GENERATED PLAN
# --------------------------------------------------

if not st.session_state.study_plan.empty:

    plan = st.session_state.study_plan

    st.header("4. Your Personalised Timetable")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Scheduled sessions",
        len(plan)
    )

    col2.metric(
        "Total planned hours",
        round(plan["study_hours"].sum(), 1)
    )

    col3.metric(
        "Topics completed",
        len(completed_topics)
    )

    st.dataframe(
        plan,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Daily Study Schedule")

    for day, group in plan.groupby("date"):
        with st.expander(f"📅 {day}"):
            for _, task in group.iterrows():
                st.write(
                    f"**{task['subject']} — {task['topic']}**"
                )
                st.write(
                    f"Time: {task['study_hours']} hours"
                )
                st.write(
                    f"Activity: {task['activity']}"
                )

    if st.session_state.unscheduled:
        st.warning(
            "These topics could not fit into the available "
            "schedule or have unresolved prerequisites: "
            + ", ".join(st.session_state.unscheduled)
        )

    st.subheader("Download Your Study Plan")

    csv_data = plan.to_csv(index=False).encode("utf-8")

    json_data = plan.to_json(
        orient="records",
        indent=4
    ).encode("utf-8")

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            "⬇ Download CSV",
            csv_data,
            file_name="studymate_study_plan.csv",
            mime="text/csv"
        )

    with col2:
        st.download_button(
            "⬇ Download JSON",
            json_data,
            file_name="studymate_study_plan.json",
            mime="application/json"
        )


# --------------------------------------------------
# AI RECOMMENDATIONS
# --------------------------------------------------

st.divider()

st.header("5. AI Learning Recommendations")

if st.button("🤖 Get AI Recommendations"):

    with st.spinner("Analysing your learning profile..."):

        recommendations = get_gemini_recommendations(
            curriculum,
            completed_topics,
            daily_hours,
            goal
        )

        st.session_state.ai_recommendations = recommendations

if "ai_recommendations" in st.session_state:
    st.markdown(
        st.session_state.ai_recommendations
    )


# --------------------------------------------------
# ADAPTIVE PLANNING
# --------------------------------------------------

st.divider()

st.header("6. Adaptive Study Planner")

st.write(
    "Update your completed topics and regenerate your plan. "
    "STUDYMATE AI will use your latest progress and available "
    "study time to create an updated timetable."
)

if st.button("🔄 Update My Study Plan"):
    st.session_state.study_plan = pd.DataFrame()
    st.session_state.unscheduled = []
    st.rerun()


# --------------------------------------------------
# FEEDBACK
# --------------------------------------------------

st.divider()

st.header("7. Student Feedback")

rating = st.slider(
    "How relevant is this study plan?",
    min_value=1,
    max_value=5,
    value=4
)

feedback = st.text_area(
    "Suggestions to improve STUDYMATE AI",
    placeholder="Tell us what could be improved..."
)

if st.button("Submit Feedback"):
    st.success(
        f"Thank you! Your feedback rating is {rating}/5."
    )

    if feedback.strip():
        st.write("Your feedback:")
        st.write(feedback)


# --------------------------------------------------
# DOCUMENTATION
# --------------------------------------------------

with st.expander("📖 Curriculum Data Format and Usage"):

    st.write("Your JSON curriculum should follow this structure:")

    st.code("""
{
  "topics": [
    {
      "subject": "Data Structures",
      "topic": "Arrays",
      "difficulty": 2,
      "hours": 3,
      "prerequisites": [],
      "status": "Not Started"
    },
    {
      "subject": "Data Structures",
      "topic": "Linked Lists",
      "difficulty": 3,
      "hours": 4,
      "prerequisites": ["Arrays"],
      "status": "Not Started"
    }
  ]
}
""", language="json")

    st.write(
        "Difficulty must be between 1 and 5. "
        "Hours must be greater than zero. "
        "Prerequisites must refer to topic names in the same curriculum."
    )

    st.write(
        "CSV columns: subject, topic, difficulty, hours, prerequisites. "
        "Separate multiple prerequisites using semicolons."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "STUDYMATE AI | Personalised Learning | "
    "Adaptive Planning | Powered by AI"
)

