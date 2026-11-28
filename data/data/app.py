import streamlit as st
import json
import pandas as pd
import os

st.set_page_config(
    page_title="STUDYMATE AI",
    page_icon="🎓",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background-color: #090914;
    color: white;
}
h1 {
    color: #a78bfa;
}
</style>
""", unsafe_allow_html=True)

st.title("🎓 STUDYMATE AI")

st.subheader(
    "Your Intelligent Personal Study Planner"
)

st.write(
    "Learn smarter. Plan better. Achieve more."
)

st.divider()

st.header("📚 Student Dashboard")

name = st.text_input("Enter your name")

hours = st.slider(
    "Daily available study hours",
    1, 12, 4
)

goal = st.selectbox(
    "Your learning goal",
    [
        "Complete syllabus",
        "Exam preparation",
        "Improve weak subjects",
        "Revision"
    ]
)

if st.button("Generate My Study Plan"):

    st.success("Student profile received!")

    st.write("Student:", name)
    st.write("Available hours:", hours)
    st.write("Learning goal:", goal)

    st.info(
        "Your personalised study planner "
        "is being developed!"
    )

st.divider()

st.caption(
    "STUDYMATE AI | Personalised Adaptive Learning"
)
