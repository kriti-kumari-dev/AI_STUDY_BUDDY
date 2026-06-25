import streamlit as st
from pypdf import PdfReader
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))



# Page Config
st.set_page_config(
    page_title="AI Study Buddy",
    page_icon="📚",
    layout="wide"
)

# CSS
st.markdown("""
<style>

/* =========================
   APP BACKGROUND
========================= */
.stApp {
    background-color: #FFFFFF;
}

/* =========================
   HEADINGS
========================= */
h1 {
    color: #4F46E5 !important;
    text-align: center;
    font-weight: 700;
}

h2, h3 {
    color: #6366F1 !important;
}

p, label, div {
    color: #111827;
}

/* =========================
   SIDEBAR
========================= */
section[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #EEF2FF 0%,
        #F8FAFC 100%
    );
    border-right: 1px solid #D1D5DB;
}

/* Sidebar Text */
section[data-testid="stSidebar"] * {
    color: #1F2937 !important;
}

/* =========================
   RADIO MENU
========================= */
div[role="radiogroup"] {
    background: white;
    padding: 15px;
    border-radius: 15px;
    border: 1px solid #E5E7EB;
}

/* =========================
   INPUT BOXES
========================= */
[data-testid="stTextInput"] input {
    background-color: white !important;
    color: #111827 !important;
    border: 2px solid #D1D5DB !important;
    border-radius: 10px !important;
    padding: 10px !important;
}

[data-testid="stTextArea"] textarea {
    background-color: white !important;
    color: #111827 !important;
    border: 2px solid #D1D5DB !important;
    border-radius: 10px !important;
}

/* Focus Effect */
[data-testid="stTextInput"] input:focus,
[data-testid="stTextArea"] textarea:focus {
    border: 2px solid #7C3AED !important;
    box-shadow: 0 0 8px rgba(124, 58, 237, 0.3);
}

/* =========================
   BUTTONS
========================= */
.stButton > button {
    width: 100%;
    border-radius: 12px;
    background: linear-gradient(
        90deg,
        #7C3AED,
        #A855F7
    );
    color: white !important;
    font-weight: bold;
    border: none;
    padding: 12px;
    font-size: 16px;
}

.stButton > button:hover {
    background: linear-gradient(
        90deg,
        #6D28D9,
        #9333EA
    );
    transform: scale(1.02);
    transition: 0.3s;
}

/* =========================
   SUCCESS MESSAGE
========================= */
.stSuccess {
    border-radius: 12px;
}

/* =========================
   FILE UPLOADER
========================= */
[data-testid="stFileUploader"] {
    border: 2px dashed #C4B5FD;
    border-radius: 12px;
    padding: 10px;
}

/* =========================
   FOOTER
========================= */
footer {
    visibility: hidden;
}

/* =========================
   HORIZONTAL LINE
========================= */
.custom-line {
    border-top: 1px solid black;
    margin-top: 30px;
    margin-bottom: 15px;
}

</style>
""", unsafe_allow_html=True)




# Session State
if "points" not in st.session_state:
    st.session_state.points = 0

if "completed_topics" not in st.session_state:
    st.session_state.completed_topics = []

# Sidebar
with st.sidebar:

    st.title("📚 AI Study Buddy")
    st.markdown("---")

    feature = st.radio(
        "",
        [
            "Home",
            "Study Notes",
            "Quiz Generator",
            "PDF Assistant",
            "AI Tutor"
        ]
    )
# HOME
if feature == "Home":

    st.title("📚 AI Study Buddy")
    st.markdown("""
    <h3 style='text-align:center; color:#4B5563;'>
    Your Personal AI Learning Assistant
    </h3>
    """, unsafe_allow_html=True)

    st.success("🎓 Study smarter with AI-powered learning tools.")

   
    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.info("""
        📝 **Study Notes**

        Generate detailed notes on any topic.
        """)

        st.info("""
        📄 **PDF Assistant**

        Generate notes and quizzes from PDFs.
        """)

    with col2:
        st.info("""
        ❓ **Quiz Generator**

        Create interactive quizzes instantly.
        """)

        st.info("""
        🤖 **AI Tutor**

        Ask questions and get AI explanations.
        """)

    st.markdown("---")

    st.success("🚀 Select a feature from the sidebar to start learning.")

# STUDY NOTES
elif feature == "Study Notes":

    st.title("📝 AI Study Notes")

    topic = st.text_input("Enter Topic")

    if st.button("Generate Notes"):

        if topic:

            with st.spinner("Generating Notes..."):

                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=f"""
                    Generate detailed study notes on {topic}.
                    Include:
                    - Definition
                    - Key Concepts
                    - Examples
                    - Applications
                    - Important Exam Points
                    """
                )

            st.write(response.text)
            
# QUIZ GENERATOR
elif feature == "Quiz Generator":


    st.title("❓ AI Quiz Generator")

    topic = st.text_input("Enter Topic for Quiz")

    num_questions = st.radio(
        "📊 Number of Questions",
        [5, 10, 15, 20]
    )

    if "quiz_data" not in st.session_state:
        st.session_state.quiz_data = []

    if "q_index" not in st.session_state:
        st.session_state.q_index = 0

    if "score" not in st.session_state:
        st.session_state.score = 0

    if "quiz_started" not in st.session_state:
        st.session_state.quiz_started = False


    def parse_quiz(text):

        questions = text.split("Question:")
        quiz = []

        for q in questions[1:]:

            try:

                parts = q.split("Answer:")

                question_part = parts[0].strip()
                answer_part = parts[1].strip()

                lines = question_part.split("\n")

                question_text = lines[0].strip()

                options = []

                for line in lines[1:]:

                    if line.strip().startswith(
                        ("A)", "B)", "C)", "D)")
                    ):
                        options.append(line.strip())

                quiz.append({
                    "question": question_text,
                    "options": options,
                    "answer": answer_part[0]
                })

            except:
                continue

        return quiz


    if st.button("Generate Quiz") and topic:

        with st.spinner("Creating Quiz..."):

            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=f"""
                Create exactly {num_questions} MCQs on {topic}.

                Format exactly:

                Question:
                What is XYZ?

                A) Option 1
                B) Option 2
                C) Option 3
                D) Option 4

                Answer: A
                """
            )

        st.session_state.quiz_data = parse_quiz(response.text)

        if len(st.session_state.quiz_data) == 0:

            st.error("Quiz could not be generated. Try again.")

        else:

            st.session_state.q_index = 0
            st.session_state.score = 0
            st.session_state.quiz_started = True


    if st.session_state.quiz_started:

        quiz = st.session_state.quiz_data
        i = st.session_state.q_index

        if i < len(quiz):

            q = quiz[i]

            st.subheader(
                f"Question {i+1} of {len(quiz)}"
            )

            st.write(q["question"])

            selected = st.radio(
                "Choose Answer:",
                q["options"],
                key=i
            )

            if st.button("Submit Answer"):

                if selected.startswith(q["answer"]):

                    st.session_state.score += 1
                    st.success("✅ Correct!")

                else:

                    st.error(
                        f"❌ Wrong! Correct Answer: {q['answer']}"
                    )

                st.session_state.q_index += 1
                st.rerun()

        else:

            st.success("🎉 Quiz Completed!")

            st.write(
                f"Score: {st.session_state.score}/{len(quiz)}"
            )

            if len(quiz) > 0:

                accuracy = (
                    st.session_state.score / len(quiz)
                ) * 100

                st.write(
                    f"Accuracy: {accuracy:.2f}%"
                )

            if st.button("Restart Quiz"):

                st.session_state.quiz_started = False
                st.session_state.quiz_data = []
                st.session_state.q_index = 0
                st.session_state.score = 0
                  
# PDF ASSISTANT
elif feature == "PDF Assistant":

    st.title("📄 PDF Assistant")

    uploaded_file = st.file_uploader(
        "Upload a PDF",
        type="pdf"
    )

    if uploaded_file is not None:

        reader = PdfReader(uploaded_file)

        pdf_text = ""

        for page in reader.pages:

            text = page.extract_text()

            if text:
                pdf_text += text

        st.success("✅ PDF uploaded successfully!")

        if "show_pdf_quiz_options" not in st.session_state:
            st.session_state.show_pdf_quiz_options = False

        col1, col2 = st.columns(2)

        with col1:
            notes_btn = st.button("📄 Generate Notes")

        with col2:
            generate_quiz_btn = st.button("❓ Generate Quiz")

        if generate_quiz_btn:
            st.session_state.show_pdf_quiz_options = True

        if st.session_state.show_pdf_quiz_options:

            num_questions = st.radio(
                "📊 Select Number of Questions",
                [5, 10, 15, 20]
            )

            start_quiz_btn = st.button("🚀 Start Quiz")

        else:
            start_quiz_btn = False
            num_questions = 5

        # NOTES
        if notes_btn:

            with st.spinner("Generating Notes..."):

                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=f"""
                    Create detailed study notes from:

                    {pdf_text[:12000]}
                    """
                )

            st.subheader("📄 Generated Notes")
            st.write(response.text)

        # QUIZ
        if start_quiz_btn:

            with st.spinner("Generating Quiz..."):

                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=f"""
                    Create exactly {num_questions} MCQs from:

                    {pdf_text[:12000]}

                    Format:

                    Question:
                    What is XYZ?

                    A) Option 1
                    B) Option 2
                    C) Option 3
                    D) Option 4

                    Answer: A
                    """
                )

            quiz_text = response.text

            questions = quiz_text.split("Question:")

            st.subheader("❓ Generated Quiz")

            for i, q in enumerate(questions[1:]):

                try:

                    parts = q.split("Answer:")

                    question_part = parts[0].strip()
                    answer = parts[1].strip()

                    lines = question_part.split("\n")

                    question = lines[0]

                    options = []

                    for line in lines[1:]:

                        if line.strip().startswith(
                            ("A)", "B)", "C)", "D)")
                        ):
                            options.append(line.strip())

                    st.markdown(f"### Question {i+1}")

                    st.write(question)

                    st.radio(
                        "Choose an option:",
                        options,
                        key=f"pdf_q_{i}"
                    )

                    with st.expander("✅ Show Answer"):
                        st.success(
                            f"Correct Answer: {answer}"
                        )

                    st.divider()

                except:
                    pass

# AI TUTOR 
 
elif feature == "AI Tutor":

    st.title("🤖 AI Tutor")

    question = st.text_area(
        "Ask any study-related question"
    )

    if st.button("Ask AI"):

        if question:

            with st.spinner("Thinking..."):

                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=question
                )

                st.subheader("📖 Answer")
                st.write(response.text)

                st.session_state.points += 5

        else:
            st.warning("Please enter a question.")

st.markdown("""
<hr style="
border:1px solid black;
margin-top:30px;
margin-bottom:10px;
">
""", unsafe_allow_html=True)

st.markdown(
    "<center>📚 AI Study Buddy | Powered by Gemini AI & Streamlit</center>",
    unsafe_allow_html=True
)