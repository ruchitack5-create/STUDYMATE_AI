import math
from datetime import date, timedelta
import streamlit as st
import pandas as pd
import json
import math
from datetime import date, timedelta
# --------------------------------------------------
# AI STUDY CHECKPOINTS AND MILESTONES
# --------------------------------------------------

st.divider()

st.header("5. AI Study Checkpoints & Milestones")

st.write(
    "Get a personalized learning roadmap with topic-wise "
    "checkpoints, subject milestones, revision targets "
    "and measurable completion goals."
)

if st.button(
    "🤖 Generate My AI Learning Roadmap",
    use_container_width=True
):

    with st.spinner(
        "Creating your personalized study roadmap..."
    ):

        recommendations = get_gemini_recommendations(
            topics=curriculum,
            completed_topics=completed_topics,
            daily_hours=daily_hours,
            goal=goal,
            exam_date=exam_date
        )

        st.session_state.ai_recommendations = recommendations

        st.success("Your learning roadmap is ready!")

if st.session_state.get("ai_recommendations"):

    st.markdown(
        st.session_state.ai_recommendations
    )

    st.download_button(
        "⬇ Download Learning Roadmap",
        data=st.session_state.ai_recommendations,
        file_name="studymate_learning_roadmap.md",
        mime="text/markdown"
    ) 

