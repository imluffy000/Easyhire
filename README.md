# Easyhire

A Streamlit app for preparing a job application: check a resume against a job description, tailor it, and practise the interview.

## Features

- **ATS Checker:** an estimated match score, with each requirement shown as found or missing
- **Resume Builder:** a tailored, editable draft from your own resume, downloadable as PDF or DOCX
- **AI Interview:** five questions generated from your role, resume and job description (Groq, `openai/gpt-oss-120b`)
- A signed-in dashboard with saved resumes, interview history and settings, all kept for the current visit only
- Text mode, or a video interviewer powered by Beyond Presence
- Video interviews run in a separate full screen window that records tab and window switching and ends on the third warning
- Practice review with a score per answer, resume fit, skills the resume does not show and a project brief; it can be printed or saved as PDF
- Sign-up and login stored in a local SQLite database
- One free interview for guests, then an invitation to create an account. The record is kept in the same database against a random cookie, so clearing cookies or using another browser starts again

## Setup

Requires Python 3.10 or newer.

```bash
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```

Add your keys to `.env` before starting the app:

| Key | Used for | Where to get it |
|---|---|---|
| `GROQ_API_KEY` | Questions and scoring | console.groq.com |
| `BEY_API_KEY` | Video interviewer | bey.studio |

On Streamlit Community Cloud, add the same keys as app secrets.

## Project structure

| File | Purpose |
|---|---|
| `app.py` | Entry point, routing and interview screens |
| `landing.py` | Homepage |
| `shell.py` | Public header, signed-in sidebar and shared page styles |
| `workspace.py` | Resume, job description and results shared between features, per session |
| `ats.py`, `builder.py` | ATS scoring; resume tailoring and PDF/DOCX export |
| `tools_pages.py` | ATS Checker and Resume Builder screens |
| `dashboard.py` | Overview, My Resumes, Interview History and Settings |
| `feature_art.py` | Drawings for the homepage and tools |
| `art.py` | Small icons |
| `interview_ui.py` | Interview layout, progress bar and styles |
| `upload_modal.py` | Resume upload window |
| `report.py`, `report_art.py` | The practice review after an interview and its drawings |
| `guest.py` | The guest's free interview, checked on the server |
| `conversion.py` | Account invitation shown to guests |
| `auth_panel.py` | Illustration carousel on the account screens |
| `auth_art.py`, `interview_art.py`, `resume_character.py` | Draw the animated characters; run one to rewrite its SVGs |
| `assets/` | The generated SVG illustrations |
| `theme.py` | Shared colours, type and control styles |
| `auth.py` | Accounts, login and sign-up |
| `llm.py` | Groq calls: strict JSON replies, timeouts and bounded retries |
| `questions.py` | Writes the five questions from the role and resume |
| `transcript.py` | Splits a video call's transcript into one answer per question |
| `evaluation.py` | Marks each answer and calculates every score |
| `tests/` | Engine and resume-tool tests with faked services: `python -m unittest discover tests` |
| `secure_interview/` | Monitored interview window |
| `avatar.py` | Beyond Presence agent and transcript calls |
| `utils.py` | API keys, resume parsing and text cleanup |
| `PRD.md` | Original version 1 specification |

## Known limitations

- Refreshing the page logs you out and clears the visit's work; there is no persistent login or saved history.
- The ATS score is Easyhire's own estimate, not any employer's system.
- Tailoring checks numbers and listed skills against your resume, but not the wording of every sentence. Read the draft before sending it.
- The ATS Checker and Resume Builder have no usage limit, so anyone with the link can spend your Groq quota.
- PDF export supports Western European characters only.
- The secure window deters cheating but cannot prevent it. It cannot see a second device, notes or another person, and its checks run in the browser, so a technical user can bypass them.
- Video interviews last up to 5 minutes. Your Beyond Presence plan may cap sessions shorter than that.
- Accounts are kept in `users.db` on the server's disk, so they can be lost on hosts with temporary storage.
- `PRD.md` differs from the code in places. For example, it specifies no login and a dark theme.

## Privacy

Resume text, job descriptions and answers are sent to Groq. Video interviews run on Beyond Presence. Never commit `.env` or `users.db`; both are listed in `.gitignore`.

## How the ATS score works

70% is the share of the job's requirements found in the resume (required ones count twice) and 30% is seven format checks. The AI lists the requirements and quotes the resume; the code verifies each quote and does the arithmetic. Without a job description only the format is checked.

## How an interview is scored

Each assessed answer is marked out of 100: technical accuracy 40, relevance 25, reasoning 20, clarity 15. The interview score is the average of the assessed answers, and completion (answered out of five) is shown separately. Skipped, unanswered and untranscribed questions are not scored.

In video mode all five questions are given to the interviewer when the call is created, and the transcript is matched back to each question after the call. The app receives nothing live from the video window.
