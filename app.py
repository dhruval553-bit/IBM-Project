from pathlib import Path
import pandas as pd
import streamlit as st
from pypdf import PdfReader
from auth import Accounts
from engine import retrieve, pdf_records, notes, quiz

ROOT = Path(__file__).parent
st.set_page_config(page_title="StudyForge AI", page_icon="📚", layout="wide")
st.markdown("<style>" + (ROOT / "assets/style.css").read_text() + "</style>", unsafe_allow_html=True)
accounts = Accounts(ROOT / "data" / "studyforge.sqlite3")
if not st.session_state.get("user"):
    st.markdown('<div class="sf-hero"><div class="sf-kicker">✦ StudyForge AI</div><h1>Your study journey starts here.</h1><p>Learn smarter, practise confidently and track your progress.</p></div>', unsafe_allow_html=True)
    left, center, right = st.columns([1, 2, 1])
    with center:
        with st.container(border=True):
            mode = st.radio("Welcome", ["Log in", "Create account"], horizontal=True)
            with st.form("auth", clear_on_submit=True):
                if mode == "Create account":
                    name = st.text_input("Full name")
                email = st.text_input("Email address")
                password = st.text_input("Password", type="password")
                if mode == "Create account":
                    confirm = st.text_input("Confirm password", type="password")
                submit = st.form_submit_button(mode, type="primary", use_container_width=True)
            if submit:
                if mode == "Create account":
                    try:
                        if password != confirm:
                            raise ValueError("Passwords do not match.")
                        accounts.register(name, email, password)
                        st.success("Account created. Select Log in to continue.")
                    except ValueError as e:
                        st.error(str(e))
                else:
                    user = accounts.login(email, password)
                    if user:
                        st.session_state.user = user
                        st.rerun()
                    else:
                        st.error("Incorrect email or password.")
            st.caption("Local student accounts · Email verification is not required in this demo.")
    st.stop()
user = st.session_state.user
base = pd.read_csv(ROOT / "dataset.csv").to_dict("records")
records = list(base)
scores = accounts.scores(user["id"])
with st.sidebar:
    st.markdown('<div class="sf-brand">✦ StudyForge AI</div>', unsafe_allow_html=True)
    st.caption("YOUR PERSONAL LEARNING SPACE")
    st.text(user["name"])
    st.caption(user["email"])
    if st.button("Log out", use_container_width=True):
        st.session_state.clear()
        st.rerun()
    st.divider()
    page = st.radio("WORKSPACE", ["Ask AI", "Study notes", "Quiz", "Flashcards", "Dashboard"])
    st.divider()
    st.subheader("Study library")
    upload = st.file_uploader("Add a text-based PDF", type=["pdf"])
    if upload:
        try:
            extra = pdf_records(PdfReader(upload))
            records.extend(extra)
            if extra:
                st.success(f"{len(extra)} passages added")
            else:
                st.warning("No extractable text. Scanned PDFs need OCR first.")
        except Exception as e:
            st.error(f"Unable to read PDF: {e}")
    st.caption("Local processing · No API key required")

headings = {
    "Ask AI": ("Find answers. Learn smarter.", "Ask a question about your study material and discover the most relevant information."),
    "Study notes": ("Make revision effortless.", "Review concise, extractive notes from your study library."),
    "Quiz": ("Put your knowledge to the test.", "Practise five multiple-choice questions from the built-in dataset."),
    "Flashcards": ("Remember what matters.", "Reveal definitions and revise important concepts at your own pace."),
    "Dashboard": ("See your learning progress.", "Review your quiz attempts and scores across your saved attempts.")
}
heading, subtitle = headings[page]
st.markdown(f'<div class="sf-hero"><div class="sf-kicker">StudyForge / {page}</div><h1>{heading}</h1><p>{subtitle}</p><span class="sf-pill">✦ AI-powered learning workspace</span></div>', unsafe_allow_html=True)
a,b,c = st.columns(3)
a.metric("Built-in concepts", len(base))
b.metric("Library entries", len(records))
c.metric("Quiz attempts", len(scores))

if page == "Ask AI":
    with st.container(border=True):
        st.subheader("Ask your study assistant")
        st.caption("Search your dataset and uploaded PDF passages.")
        with st.form("search"):
            q = st.text_input("Your question", placeholder="What is supervised learning?")
            submitted = st.form_submit_button("Find answer", type="primary", use_container_width=True)
        if submitted:
            hits = retrieve(q, records)
            if not hits:
                st.warning("No relevant passage found. Try another question or upload relevant notes.")
            else:
                st.success("Best matching passage")
                st.write(hits[0][0]["definition"])
                st.caption("Source: " + hits[0][0]["topic"])
                for r, score in hits[1:]:
                    with st.expander("Related: " + r["topic"]):
                        st.write(r["definition"])
    st.info("Answers are retrieved from study material, not generated by an LLM.")
elif page == "Study notes":
    output = notes(records)
    st.download_button("Download revision notes", "\n\n".join(t+"\n"+d for t,d in output), "notes.txt", type="primary")
    for topic, definition in output:
        with st.container(border=True):
            st.subheader(topic)
            st.write(definition)
elif page == "Quiz":
    questions = quiz(base)
    with st.form("quiz"):
        answers = []
        for i, question in enumerate(questions):
            st.caption(f"QUESTION {i+1:02d} / {len(questions):02d}")
            answers.append(st.radio(question["prompt"], question["options"], index=None, key=f"q{i}"))
            if i < len(questions)-1:
                st.divider()
        submitted = st.form_submit_button("Check answers", type="primary", use_container_width=True)
    if submitted:
        if None in answers:
            st.warning("Answer all questions first.")
        else:
            score = sum(a == q["answer"] for a,q in zip(answers,questions))
            accounts.save_score(user["id"], round(100*score/len(questions)))
            st.success(f"Score: {score}/{len(questions)}")
            st.progress(score/len(questions))
            for i, question in enumerate(questions):
                st.write(f'{i+1}. Correct answer: {question["answer"]}')
elif page == "Flashcards":
    st.caption("Select a card to reveal its definition.")
    cols = st.columns(2)
    for i,r in enumerate(base):
        with cols[i%2]:
            with st.expander(f'{i+1:02d} · {r["topic"]}'):
                st.write(r["definition"])
else:
    with st.container(border=True):
        st.subheader("Your quiz performance")
        if scores:
            x,y = st.columns(2)
            x.metric("Average score", f"{sum(scores)/len(scores):.1f}%")
            y.metric("Best score", f"{max(scores)}%")
            st.line_chart(pd.DataFrame({"Score (%)":scores}, index=range(1,len(scores)+1)))
        else:
            st.info("Complete a quiz to see your performance.")
st.markdown('<div class="sf-footer">StudyForge AI · Learn • Practice • Revise · Local NLP study assistant</div>', unsafe_allow_html=True)
