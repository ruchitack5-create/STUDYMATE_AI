youtube_resources = recommend_for_all_subjects(
    topic_analysis,
    selected_branch
)

st.subheader("YouTube Learning Resources")

for resource in youtube_resources:

    st.markdown(
        f"### {resource['subject']} – {resource['topic']}"
    )

    st.link_button(
        "Watch / Search on YouTube",
        resource["url"]
    )
