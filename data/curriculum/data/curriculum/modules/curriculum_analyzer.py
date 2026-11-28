
import json


def load_curriculum(file_path="data/curriculum.json"):
    """Load the curriculum database."""
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        raise FileNotFoundError(
            f"Curriculum file not found: {file_path}"
        )
    except json.JSONDecodeError as error:
        raise ValueError(
            f"Invalid curriculum JSON: {error}"
        )


def analyze_curriculum(curriculum):
    """Extract subjects and topics from all branches."""

    analyzed_subjects = []

    # Common engineering subjects
    for subject in curriculum.get("common_subjects", []):
        analyzed_subjects.append({
            "branch": "COMMON",
            "subject": subject["subject_name"],
            "topics": subject.get("core_topics", [])
        })

    # Branch-specific subjects
    for branch_code, branch_data in curriculum.get("branches", {}).items():
        for subject in branch_data.get("subjects", []):
            analyzed_subjects.append({
                "branch": branch_code,
                "subject": subject["subject_name"],
                "topics": subject.get("core_topics", [])
            })

    return analyzed_subjects


def estimate_difficulty(topic):
    """Estimate difficulty using a simple keyword-based baseline."""

    topic_lower = topic.lower()

    advanced_keywords = [
        "optimization", "transformer", "backpropagation",
        "concurrency", "frequency response", "quantum",
        "structural design", "machine learning"
    ]

    medium_keywords = [
        "analysis", "calculus", "programming",
        "database", "network", "statistics",
        "thermodynamics", "classification"
    ]

    if any(word in topic_lower for word in advanced_keywords):
        return "Hard"

    if any(word in topic_lower for word in medium_keywords):
        return "Medium"

    return "Easy"


def identify_prerequisites(topic):
    """Suggest basic prerequisites using editable topic rules."""

    rules = {
        "Differential Calculus": ["Basic Algebra", "Functions"],
        "Integral Calculus": ["Differential Calculus"],
        "Machine Learning": ["Python Basics", "Probability", "Statistics"],
        "Deep Learning": ["Machine Learning", "Linear Algebra"],
        "Data Structures and Algorithms": ["Programming Basics"],
        "Database Management Systems": ["Programming Basics"],
        "Operating Systems": ["Programming Basics"],
        "Computer Networks": ["Basic Computer Concepts"],
        "Electrical Machines": ["Electrical Circuit Theory"],
        "Control Systems": ["Engineering Mathematics"],
        "Thermodynamics": ["Engineering Physics", "Basic Mathematics"],
        "Fluid Mechanics": ["Engineering Mechanics"],
        "Structural Engineering": ["Engineering Mechanics"],
        "Natural Language Processing": ["Python Basics", "Machine Learning"]
    }

    return rules.get(topic, [])


def calculate_priority(difficulty, completion=0, exam_days_remaining=30):
    """Calculate a priority score from 1 to 100."""

    difficulty_score = {
        "Easy": 20,
        "Medium": 50,
        "Hard": 80
    }.get(difficulty, 50)

    completion = max(0, min(100, completion))
    exam_days_remaining = max(1, exam_days_remaining)

    urgency_score = min(100, 100 / exam_days_remaining * 10)

    priority = (
        difficulty_score * 0.40
        + (100 - completion) * 0.35
        + urgency_score * 0.25
    )

    return round(priority, 2)


def build_topic_analysis(curriculum):
    """Create an analysis record for every curriculum topic."""

    subjects = analyze_curriculum(curriculum)
    results = []

    for subject_data in subjects:
        for topic in subject_data["topics"]:
            difficulty = estimate_difficulty(topic)

            results.append({
                "branch": subject_data["branch"],
                "subject": subject_data["subject"],
                "topic": topic,
                "difficulty": difficulty,
                "prerequisites": identify_prerequisites(topic),
                "priority": calculate_priority(difficulty)
            })

    return results
