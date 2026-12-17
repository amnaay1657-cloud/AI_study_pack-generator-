
import streamlit as st
import os
from workflow import run_stage, STAGES

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="AI Study Pack Generator",
    page_icon="📚",
    layout="wide"
)

# ---------------- SESSION STATE ----------------
if "study_context" not in st.session_state:
    st.session_state.study_context = {}

if "outputs" not in st.session_state:
    st.session_state.outputs = {}

if "started" not in st.session_state:
    st.session_state.started = False

# ---------------- API SETTINGS ----------------
st.sidebar.title("⚙️ Settings")

api_key = st.sidebar.text_input(
    "Groq API Key",
    type="password"
)

if not api_key:
    try:
        api_key = st.secrets["GROQ_API_KEY"]
    except Exception:
        api_key = os.getenv("GROQ_API_KEY", "")

model = st.sidebar.selectbox(
    "AI Model",
    ["llama-3.3-70b-versatile",
     "openai/gpt-oss-20b"]
)

st.sidebar.info("Powered by Groq API and Streamlit")

# ---------------- HEADER ----------------
st.title("📚 AI Personalized Study Pack Generator")

st.markdown(
    "Generate your personalized study material "
    "through a five-stage AI workflow."
)

st.write(
    "Planning → Content Generation → Assessment "
    "→ Review → Refinement"
)

# ---------------- USER INPUT ----------------
st.subheader("🎓 Create Your Study Pack")

with st.form("study_form"):

    col1, col2 = st.columns(2)

    with col1:
        subject = st.text_input(
            "Enter Subject",
            placeholder="e.g. Pharmacognosy"
        )

        topic = st.text_input(
            "Enter Topic",
            placeholder="e.g. Crude Drug Evaluation"
        )

        level = st.selectbox(
            "Education Level",
            ["School", "College", "Undergraduate"]
        )

    with col2:
        language = st.selectbox(
            "Preferred Language",
            ["Simple English", "Roman Urdu", "Urdu",
             "English + Roman Urdu"]
        )

        study_time = st.selectbox(
            "Available Study Time",
            ["30 Minutes", "1 Hour", "2 Hours",
             "1 Day", "1 Week"]
        )

        learning_goal = st.text_input(
            "Learning Goal",
            placeholder="Prepare for examination"
        )

    source_material = st.text_area(
        "Paste Lecture Notes (Optional)",
        height=150
    )

    sections = st.multiselect(
        "Select Study Pack Content",
        [
            "Simple Notes",
            "Definitions",
            "Long Questions",
            "Short Questions",
            "MCQs",
            "Flashcards",
            "Memory Tricks"
        ],
        default=["Simple Notes", "Definitions",
                 "Short Questions", "MCQs"]
    )

    submitted = st.form_submit_button(
        "🚀 Generate Study Pack",
        type="primary"
    )

if submitted:

    if not subject or not topic:
        st.error("Please enter subject and topic.")

    elif not api_key:
        st.error("Please enter your Groq API key in Settings.")

    else:
        st.session_state.study_context = {
            "subject": subject,
            "topic": topic,
            "level": level,
            "language": language,
            "study_time": study_time,
            "learning_goal": learning_goal,
            "source_material": source_material,
            "sections": sections
        }

        st.session_state.outputs = {}
        st.session_state.started = True

# ---------------- WORKFLOW ----------------
if st.session_state.started:

    context = st.session_state.study_context
    outputs = st.session_state.outputs

    st.divider()

    st.subheader(
        f"📖 {context['subject']} - {context['topic']}"
    )

    for index, stage in enumerate(STAGES):

        stage_name = stage["name"]
        stage_key = stage["key"]

        with st.expander(
            f"{index + 1}. {stage_name}",
            expanded=True
        ):

            if stage_key in outputs:

                st.success("Stage Completed")

                st.markdown(outputs[stage_key])

                if st.button(
                    f"Regenerate {stage_name}",
                    key=f"regen_{stage_key}"
                ):

                    for later_stage in STAGES[index:]:
                        outputs.pop(later_stage["key"], None)

                    st.rerun()

            else:

                previous_stages = [
                    s["key"] for s in STAGES[:index]
                ]

                can_run = all(
                    key in outputs for key in previous_stages
                )

                if not can_run:
                    st.info(
                        "Complete the previous stage first."
                    )

                else:

                    if st.button(
                        f"Run {stage_name}",
                        key=f"run_{stage_key}",
                        type="primary"
                    ):

                        if not api_key:
                            st.error("Groq API key is missing.")

                        else:
                            with st.spinner(
                                f"Running {stage_name}..."
                            ):
                                try:
                                    result = run_stage(
                                        stage_key,
                                        context,
                                        outputs,
                                        api_key,
                                        model
                                    )

                                    outputs[stage_key] = result

                                    st.session_state.outputs = outputs

                                    st.rerun()

                                except Exception as e:
                                    st.error(
                                        f"Error in {stage_name}: {e}"
                                    )

    # ---------------- FINAL STUDY PACK ----------------
    if "refinement" in outputs:

        st.divider()

        st.success(
            "🎉 Your Personalized Study Pack is Ready!"
        )

        st.subheader("Final Study Pack")

        st.markdown(outputs["refinement"])

        st.download_button(
            label="⬇️ Download Study Pack",
            data=outputs["refinement"],
            file_name="Personalized_Study_Pack.txt",
            mime="text/plain"
        )

# ---------------- FOOTER ----------------
st.divider()

st.caption(
    "AI Personalized Study Pack Generator | "
    "Powered by Groq API and Streamlit"
)
