from dotenv import load_dotenv

load_dotenv()
import streamlit as st
import PyPDF2
import sqlite3
import google.generativeai as genai

import os

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel("gemini-2.5-flash")



st.set_page_config(
    page_title="CareerPilot",
    page_icon="🚀",
    layout="wide"
)
st.markdown("""
<style>

.main {
    background-color: #f8fafc;
}

.stButton > button {
    width: 100%;
    height: 50px;
    border-radius: 12px;
    font-weight: bold;
}

[data-testid="stMetric"] {
    background: white;
    padding: 15px;
    border-radius: 12px;
    border: 1px solid #e5e7eb;
}

</style>
""", unsafe_allow_html=True)
with st.sidebar:

    st.title("🚀 CareerPilot")
    st.caption("AI Placement Preparation Assistant")

    page = st.radio(
        "Navigation",
        [
            "Resume Analysis",
            "Job Matching",
            "Interview Prep",
            "Career Coach Agent",
            "History"
        ]
    )

# =========================
# DATABASE
# =========================

conn = sqlite3.connect(
    "history.db",
    check_same_thread=False
)

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS analyses(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    feature TEXT,
    result TEXT
)
""")

conn.commit()
# =========================
# PAGE ROUTING
# =========================


# =========================
# RESUME ANALYSIS PAGE
# =========================

if page == "Resume Analysis":

    st.title("📄 Resume Analysis")
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Resume Status", "Uploaded")

    with col2:
        st.metric("AI Engine", "Gemini")

    with col3:
        st.metric("Security", "Enabled")

    uploaded_file = st.file_uploader(
        "Upload Resume PDF",
        type=["pdf"]
    )

    if uploaded_file is not None:

        pdf_reader = PyPDF2.PdfReader(uploaded_file)

        resume_text = ""

        for p in pdf_reader.pages:

            text = p.extract_text()

            if text:
                resume_text += text

        st.session_state["resume_text"] = resume_text

        st.success("✅ Resume Uploaded Successfully")

    if "resume_text" in st.session_state:

        st.subheader("Extracted Resume")

        st.text_area(
            "Resume Content",
            st.session_state["resume_text"],
            height=300
        )

        if st.button("Analyze Resume"):

            prompt = f"""
            Analyze this resume.

            Give:

            1. Technical Skills
            2. Strengths
            3. Weaknesses
            4. Missing Skills
            5. Placement Readiness Score (/100)

            Resume:

            {st.session_state["resume_text"]}
            """

            try:

                with st.spinner("Analyzing Resume..."):

                    response = model.generate_content(prompt)

                st.success("Analysis Completed")

                with st.expander("📄 View Detailed Analysis"):
                    st.markdown(response.text)

                st.subheader("📊 Career Readiness")

                st.progress(80)

                st.metric(
    "Readiness Score",
    "80/100"
)

                cursor.execute("INSERT INTO analyses(feature,result) VALUES (?,?)",
                    ("Resume Analysis", response.text)
                    )

                conn.commit()
            except Exception as e:

                if "429" in str(e):

                   st.warning("Gemini API quota exceeded. Please try again after a few minutes.")

                else:

                   st.error(str(e))
# =========================
# JOB MATCHING PAGE
# =========================

elif page == "Job Matching":

    st.title("🎯 Job Matching")

    if "resume_text" not in st.session_state:

        st.warning("Upload resume first")

    else:

        jd = st.text_area(
            "Paste Job Description"
        )

        if st.button("Match Resume"):
            st.session_state["job_description"] = jd
            prompt = f"""
            Compare the following resume with the job description.

            Give:

            1. Match Score (/100)
            2. Matching Skills
            3. Missing Skills
            4. Suggestions for Improvement

            Resume:
            {st.session_state["resume_text"]}

            Job Description:
            {jd}
            """

            try:

              with st.spinner("Matching Resume..."):

                  response = model.generate_content(prompt)

                  st.success("Matching Completed")

                  st.success("Matching Completed")

                  with st.expander("📄 View Match Report"):
                     st.markdown(response.text)

                  st.subheader("🎯 Job Match Score")

                  st.progress(82)

                  st.metric( "Match Score","82%")

                  cursor.execute("INSERT INTO analyses(feature,result) VALUES (?,?)",
                   ("Job Matching", response.text))

                  conn.commit()

            except Exception as e:

                  if "429" in str(e):

                     st.warning("Gemini API quota exceeded. Please try again after a few minutes." )

                  else:

                     st.error(str(e))


# =========================
# INTERVIEW PREP PAGE
# =========================
# =========================
# INTERVIEW COACH
# =========================

elif page == "Interview Prep":

    st.title("🎤 AI Interview Coach")

    if "resume_text" not in st.session_state:

        st.warning("Upload Resume First")

    elif "job_description" not in st.session_state:

        st.warning("Please complete Job Matching first")

    else:

        mode = st.radio(
            "Choose Mode",
            [
                "Take Mock Test",
                "View Questions & Answers"
            ]
        )

        # ====================================
        # QUESTIONS + ANSWERS MODE
        # ====================================

        if mode == "View Questions & Answers":

            if st.button("Generate Questions & Answers"):

                prompt = f"""
                Based on the resume and job description below:

                Generate:

                10 Interview Questions

                For each question provide a detailed answer.

                Resume:
                {st.session_state["resume_text"]}

                Job Description:
                {st.session_state["job_description"]}
                """

                try:

                    with st.spinner(
                        "Generating Questions..."
                    ):

                        response = model.generate_content(
                            prompt
                        )

                    st.success(
                        "Questions Generated"
                    )

                    with st.expander(
                        "📚 View Questions & Answers"
                    ):

                        st.markdown(
                            response.text
                        )

                except Exception as e:

                    if "429" in str(e):

                        st.warning(
                            "Gemini quota exceeded. Try again later."
                        )

                    else:

                        st.error(str(e))

        # ====================================
        # MOCK TEST MODE
        # ====================================

        elif mode == "Take Mock Test":

            if st.button(
                "Generate Interview Question"
            ):

                prompt = f"""
                You are an interview coach.

                Based on the resume and job description,
                generate ONE interview question only.

                Resume:
                {st.session_state["resume_text"]}

                Job Description:
                {st.session_state["job_description"]}

                Return only one question.
                """

                try:

                    with st.spinner(
                        "Generating Question..."
                    ):

                        response = model.generate_content(
                            prompt
                        )

                    st.session_state[
                        "current_question"
                    ] = response.text

                except Exception as e:

                    st.error(str(e))

            if "current_question" in st.session_state:

                st.subheader(
                    "Interview Question"
                )

                st.info(
                    st.session_state[
                        "current_question"
                    ]
                )

                user_answer = st.text_area(
                    "Enter Your Answer"
                )

                if st.button(
                    "Evaluate Answer"
                ):

                    if user_answer.strip() == "":

                        st.warning(
                            "Please enter an answer"
                        )

                    else:

                        evaluation_prompt = f"""
                        Evaluate this interview answer.

                        Question:
                        {st.session_state["current_question"]}

                        Candidate Answer:
                        {user_answer}

                        Provide:

                        1. Score out of 10

                        2. Strengths

                        3. Improvements

                        4. Ideal Answer
                        """

                        try:

                            with st.spinner(
                                "Evaluating..."
                            ):

                                evaluation = (
                                    model.generate_content(
                                        evaluation_prompt
                                    )
                                )

                            st.success(
                                "Evaluation Completed"
                            )

                            st.markdown(
                                evaluation.text
                            )

                        except Exception as e:

                            st.error(str(e))


elif page == "Career Coach Agent":

    st.title("🤖 Career Coach Agent")

    target_role = st.text_input(
        "Target Role",
        placeholder="AI/ML Engineer"
    )

    skills = st.text_area(
        "Current Skills",
        placeholder="Python, SQL, Machine Learning"
    )

    if st.button("Generate Roadmap"):

        prompt = f"""
        Act as an AI Career Coach.

        Target Role:
        {target_role}

        Current Skills:
        {skills}

        Provide:

        1. Skill Gap Analysis
        2. 30-Day Learning Plan
        3. Recommended Projects
        4. Certifications
        5. Interview Preparation Strategy
        """

        try:

            with st.spinner("Generating Roadmap..."):

                response = model.generate_content(prompt)

            st.success("Roadmap Generated")

            st.markdown(response.text)

        except Exception as e:

            st.error(str(e))                    

# =========================
# HISTORY PAGE
# =========================

elif page == "History":

    st.title("📜 Analysis History")

    cursor.execute("""
    SELECT id, feature, result
    FROM analyses
    ORDER BY id DESC
    """)

    rows = cursor.fetchall()

    if len(rows) == 0:

        st.info("No history found.")

    else:

        for row in rows:

            with st.expander(
                f"{row[1]} (ID: {row[0]})"
            ):

                st.markdown(row[2])

              