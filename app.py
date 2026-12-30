import streamlit as st
from workflow import StudyPackWorkflow, WorkflowError

st.set_page_config(
    page_title="AI Study Pack Generator",
    page_icon="📚",
    layout="wide",
)

st.title("📚 AI Study Pack Generator")
st.write(
    "Create personalized study notes, flashcards, quizzes, and revision plans "
    "using a five-stage AI workflow powered by Groq."
)

with st.sidebar:
    st.header("⚙️ Settings")
    groq_api_key = st.text_input(
        "Groq API key",
        type="password",
        help="Alternatively, configure GROQ_API_KEY in Streamlit Secrets.",
    )
    model = st.text_input(
        "Groq model",
        value="llama-3.3-70b-versatile",
        help="Choose a model currently available to your Groq account.",
    )
    flashcard_count = st.slider("Number of flashcards", 5, 30, 10)
    question_count = st.slider("Number of quiz questions", 5, 25, 10)
    max_review_cycles = st.slider("Maximum review/refinement cycles", 1, 2, 2)

st.subheader("1. Your learning profile")

with st.form("study_pack_form"):
    col1, col2 = st.columns(2)

    with col1:
        topic = st.text_input(
            "Study topic *",
            placeholder="Example: Human digestive system",
        )
        level = st.selectbox(
            "Education level",
            [
                "Middle school",
                "High school",
                "Undergraduate",
                "Graduate",
                "Professional / self-study",
            ],
        )
        prior_knowledge = st.selectbox(
            "Current knowledge",
            ["Beginner", "Some familiarity", "Intermediate", "Advanced"],
        )

    with col2:
        learning_preference = st.selectbox(
            "Preferred learning approach",
            [
                "Balanced",
                "Simple explanations",
                "Examples and applications",
                "Exam-focused",
                "Concise revision",
            ],
        )
        available_time = st.selectbox(
            "Available study time",
            ["30 minutes", "1 hour", "2–3 hours", "Several days", "One week or more"],
        )
        learning_goals = st.text_area(
            "Learning goals",
            placeholder="What do you want to understand or achieve?",
            height=100,
        )

    source_material = st.text_area(
        "Paste your notes or learning material (optional)",
        placeholder="Paste class notes, textbook excerpts, or your own material...",
        height=180,
    )

    generate = st.form_submit_button(
        "🚀 Generate personalized study pack",
        type="primary",
        use_container_width=True,
    )

if generate:
    if not topic.strip():
        st.error("Please enter a study topic.")
        st.stop()

    if not groq_api_key.strip():
        try:
            groq_api_key = st.secrets.get("GROQ_API_KEY", "")
        except Exception:
            groq_api_key = ""

    if not groq_api_key:
        st.error(
            "Groq API key is missing. Enter it in the sidebar or add "
            "GROQ_API_KEY to Streamlit Secrets."
        )
        st.stop()

    learner_profile = {
        "education_level": level,
        "prior_knowledge": prior_knowledge,
        "learning_preference": learning_preference,
        "available_time": available_time,
        "learning_goals": learning_goals.strip(),
    }

    workflow = StudyPackWorkflow(
        api_key=groq_api_key,
        model=model.strip(),
        max_review_cycles=max_review_cycles,
    )

    progress = st.progress(0, text="Preparing your AI workflow...")
    status = st.empty()

    try:
        with st.spinner("Your AI agents are collaborating. Please wait..."):
            result = workflow.generate_study_pack(
                topic=topic.strip(),
                learner_profile=learner_profile,
                source_material=source_material.strip(),
                flashcard_count=flashcard_count,
                question_count=question_count,
                on_stage=lambda stage, percent: (
                    status.info(f"Running: {stage}"),
                    progress.progress(percent, text=stage),
                ),
            )

        progress.progress(100, text="Workflow completed")
        status.success("Your personalized study pack is ready!")
        st.session_state["study_pack_result"] = result
        st.session_state["study_pack_topic"] = topic.strip()

    except WorkflowError as exc:
        status.empty()
        st.error(f"Study pack generation failed: {exc}")
        st.info(
            "Check your Groq API key, model availability, account limits, "
            "and network connection. Submit again to restart the workflow."
        )

if "study_pack_result" in st.session_state:
    result = st.session_state["study_pack_result"]
    topic_name = st.session_state.get("study_pack_topic", "Study Pack")

    st.divider()
    st.header("2. AI workflow results")

    st.caption(
        f"Review cycles used: {result['review_cycles']} | "
        f"Final review score: {result['review_score']}/10"
    )

    tabs = st.tabs(
        [
            "Final Study Pack",
            "Planning",
            "Content",
            "Assessment",
            "Quality Review",
            "Workflow Log",
        ]
    )

    with tabs[0]:
        st.markdown(result["final_pack"])
        st.download_button(
            "⬇️ Download final study pack",
            data=result["final_pack"].encode("utf-8"),
            file_name="final_study_pack.md",
            mime="text/markdown",
            use_container_width=True,
        )

    with tabs[1]:
        st.markdown(result["plan"])

    with tabs[2]:
        st.markdown(result["content"])

    with tabs[3]:
        st.markdown(result["assessment"])

    with tabs[4]:
        st.markdown(result["review"])

    with tabs[5]:
        for entry in result["workflow_log"]:
            st.write(f"• {entry}")

    complete_report = f"""# AI Study Pack Workflow Report

Topic: {topic_name}

## Final Study Pack
{result['final_pack']}

## Planning Agent
{result['plan']}

## Content Generation Agent
{result['content']}

## Assessment Agent
{result['assessment']}

## Final Quality Review
{result['review']}

## Workflow Log
""" + "\n".join(f"- {item}" for item in result["workflow_log"])

    st.download_button(
        "⬇️ Download complete workflow report",
        data=complete_report.encode("utf-8"),
        file_name="study_pack_workflow_report.md",
        mime="text/markdown",
    )

st.divider()
st.caption(
    "AI-generated educational content can contain mistakes. Verify important "
    "information against your course materials or other trusted references."
)
