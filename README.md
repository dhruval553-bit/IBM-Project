# StudyForge AI
AI-powered study and revision assistant using TF-IDF and cosine similarity. This is an extractive NLP project, not an LLM chatbot.

## Run on Windows
Install Python 3.11 or 3.12. Open CMD inside the extracted folder.
```
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
Open the local URL shown in CMD. Ask "What is supervised learning?", upload a text PDF, view notes, complete a quiz, open flashcards and check the dashboard. Quiz and flashcards use the original educational dataset; notes and search also use uploaded PDF passages. Scores are session-only. The dataset is original illustrative educational content.

## Submission
Run the app and capture actual screenshots of the question-answer page and quiz result. Add them to the draft report PDF before submitting. Upload all files to a public GitHub repository; do not upload .venv. The core tests can be run using `python test_engine.py`. Streamlit UI must be tested on your computer.

## Redesigned interface
The custom stylesheet is in `assets/style.css`; Streamlit theme settings are in `.streamlit/config.toml`. Keep both folders when uploading to GitHub. The report remains a draft pending actual screenshots of the redesigned application.

## Version 3 — Student accounts
Choose Create account, enter your name, email and password (8–128 characters), then Log in. Quiz scores are saved separately for each account in `data/studyforge.sqlite3`, automatically created on first run. Passwords use salted PBKDF2-HMAC-SHA256. Do not upload the database to GitHub. This is a local educational demo, not production authentication: no email verification, password reset, persistent login or rate limiting. Refreshing/reconnecting may require logging in again. The draft report needs updated account documentation and genuine screenshots.
