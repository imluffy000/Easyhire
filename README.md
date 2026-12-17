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
- Guests get one free interview and nothing else: the ATS Checker, Resume Builder and dashboard need an account. After the interview the scorecard stays viewable and an invitation to sign up appears
- Free-interview state is kept on the server (see Access control below)

## Setup

Requires Python 3.10 or newer. Use 3.11 or newer in production: the fully patched Tornado needs it.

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
| `ats.py`, `builder.py` | ATS scoring; resume tailoring |
| `tools_pages.py` | ATS Checker screen and the shared resume and job inputs |
| `dashboard.py` | Overview, My Resumes, Interview History and Settings |
| `feature_art.py` | Drawings for the homepage and tools |
| `art.py` | Small icons |
| `interview_ui.py` | Interview layout, progress bar and styles |
| `upload_modal.py` | Resume upload window |
| `report.py`, `report_art.py` | The practice review after an interview and its drawings |
| `access.py` | All permission checks, route guard and safe sign-in redirects |
| `sessions.py` | Sessions that survive a reload, the HttpOnly cookie endpoint and security headers |
| `ratelimit.py` | Limits on password attempts and on paid AI and video use |
| `resume_studio/` | Structured resume, editor, live PDF preview, templates, comparison and PDF/DOCX export (pdf.js is bundled) |
| `database.py` | Path of the SQLite file shared by `auth.py` and `guest.py` |
| `lobby_ui.py` | Video interview readiness lobby: welcome and interview facts |
| `guest.py` | The guest's free interview entitlement, checked on the server |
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
| `secure_interview/` | Device checks, the start button and the monitored interview window |
| `avatar.py` | Beyond Presence agent and transcript calls |
| `utils.py` | API keys, resume parsing and text cleanup |
| `PRD.md` | Original version 1 specification |

## Known limitations

- Refreshing keeps you logged in but clears the visit's work (resume, drafts, interview and history); none of it is stored on the server.
- The ATS score is Easyhire's own estimate, not any employer's system.
- Tailoring checks numbers and listed skills against your resume, but not the wording of every sentence. Read the draft before sending it.
- The secure window deters cheating but cannot prevent it. It cannot see a second device, notes or another person, and its checks run in the browser, so a technical user can bypass them.
- Video interviews last up to 5 minutes. Your Beyond Presence plan may cap sessions shorter than that.
- Accounts are kept in `users.db` on the server's disk, so they can be lost on hosts with temporary storage.
- `PRD.md` differs from the code in places. For example, it specifies no login and a dark theme.

## Access control

Three user states: a new guest, a guest whose free interview is used, and a signed-in user. `access.py` holds every check (`is_authenticated`, `can_start_interview`, `can_access_ats`, `can_access_resume_builder`, `can_access_dashboard`, `require_authentication`). They read server-side session state only, never a URL parameter.

- Protected routes (`ats`, `builder`, `dashboard`, `resumes`, `history`, `settings` and their aliases) are guarded in `app.py` before any feature code runs, so a guest sees a sign-in prompt and nothing is loaded or sent to Groq.
- `ats.analyse`, `builder.tailor`, `builder.to_docx/to_pdf`, `questions.generate` and `evaluation.evaluate` also refuse unauthorised callers.
- The free interview moves AVAILABLE, IN_PROGRESS, CONSUMED in the `guest_sessions` table. It is reserved in one atomic transaction when the interview actually starts; setup, role, upload and mode changes do not use it. Two tabs cannot both reserve it.
- Logging out keeps the entitlement, so it does not grant another free interview.
- Limits: the entitlement follows a first-party cookie, so a guest who clears cookies or switches browser or device gets another free interview. Fingerprinting is deliberately not used. Refreshing mid-interview does not resume it (answers are not stored on the server); the attempt stays used.

## Resume documents

- The PDF embeds Liberation Sans or Serif from `resume_studio/fonts/` (SIL Open Font License), so the preview and the download look the same on any server. They cover Latin, Greek and Cyrillic. Other scripts are reported before export.
- Uploaded text is split into sections only at headings Easyhire recognises; a name or employer written in capitals stays content.
- Dependencies that the layout or documents rely on are held to known versions in `requirements.txt`.

## Navigation and layouts

`shell.layout()` decides from the server session, never from the address:

- **Workspace** (signed in): the shared sidebar on every page, including each step of the AI Interview and the scorecard. The interview keeps its progress when you visit another page; **Start new interview** is what clears it. During a live video call the sidebar links are locked so the call cannot be cut off.
- **Public** (guests): the top bar only.
- The video call itself runs in its own window with no navigation.

## Staying logged in

`sessions.py` keeps you logged in across reloads, tabs and browser restarts.

- After a password is checked, the server stores a session and the page swaps a single-use ticket for a random token in an `HttpOnly`, `SameSite=Lax` cookie (`Secure` on HTTPS). Only hashes are stored.
- Each page load restores the account from that cookie before anything is drawn. Each permission check confirms the session is still live, so logging out in one tab stops the others.
- Sessions end after 7 days, or 72 hours unused (`EASYHIRE_SESSION_DAYS`, `EASYHIRE_IDLE_HOURS`). There is no separate refresh token.
- The cookie endpoint is added to Streamlit's own Tornado server, which is not a public Streamlit API. That is why the Streamlit version is capped; test reloads before raising it. It has not been tested on Streamlit Community Cloud or behind a reverse proxy.
- Serve production over HTTPS. A proxy must pass the original `Host` header.

## Security

- **Limits** (`ratelimit.py`): 8 log-in attempts per email and address, and 30 per email, every 15 minutes; 5 new accounts per address an hour (60 in all); 80 AI requests per account an hour; guests 20 per address and 200 in all an hour; 10 video interviews per account a day, guests 3 per address and 30 in all.
- A visitor's address can be faked, so only the per-email and all-guest limits hold against a determined attacker. Someone who knows an email can use up its log-in attempts for 15 minutes.
- Visitors never see error details; `.streamlit/config.toml` keeps them in the server log.
- Security headers are added by the same Tornado hook as the session cookie. A hosting proxy may replace them. There is no script-blocking content policy, because Streamlit needs inline scripts.
- There are no administrator accounts or admin pages.
- There is no email verification or password reset, and signing up reveals whether an email already has an account.

## Privacy

Resume text, job descriptions and answers are sent to Groq. Video interviews run on Beyond Presence. Never commit `.env` or `users.db`; both are listed in `.gitignore`.

## How the ATS score works

70% is the share of the job's requirements found in the resume (required ones count twice) and 30% is seven format checks. The AI lists the requirements and quotes the resume; the code verifies each quote and does the arithmetic. Without a job description only the format is checked.

## How an interview is scored

Each assessed answer is marked out of 100: technical accuracy 40, relevance 25, reasoning 20, clarity 15. The interview score is the average of the assessed answers, and completion (answered out of five) is shown separately. Skipped, unanswered and untranscribed questions are not scored.

In video mode all five questions are given to the interviewer when the call is created, and the transcript is matched back to each question after the call. The app receives nothing live from the video window.

## Transcript review and assessment limits

Video interviews now include a confirmation screen. Compare draft answers with the original conversation and copy any unmatched replies into the right answer. Ambiguous prompts clear the previous match. Technical sentences such as “I repeat the process” count as answers. The original messages remain in the active interview session during editing. The text fallback also preserves long drafts.

Each submitted answer must fit 2,000 characters. Edit longer answers before scoring. Only confirmed answer text goes into the answer field sent for evaluation. History marks incomplete interviews and the scorecard reports how many answers contributed to the average. Scores are practice feedback.

## Free deployment for a text interview demo

1. In [Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud), connect GitHub, select this repository and the reviewed branch, choose the root entry point `app.py`, and select Python 3.12. Dependencies come from `requirements.txt`.
2. Create a [Groq Free](https://console.groq.com/docs/rate-limits) key with paid usage disabled. Check that the configured model is available and the project has enough tokens per minute for a five-answer review. In Advanced settings add these root-level TOML secrets, replacing the placeholder locally in the dashboard.

   ```toml
   GROQ_API_KEY = "replace-with-your-free-key"
   EASYHIRE_TEXT_ONLY = "1"
   ```

3. Leave `BEY_API_KEY` unset. Text-only mode skips avatar usage checks and disables starting a video call. Video needs separate Beyond Presence entitlement. Verify the deployed app displays the disabled video button.
4. Use a synthetic resume and throwaway credentials. Account, session, guest and rate-limit state use local SQLite and can reset when the host rebuilds. History and documents are session-scoped. Do not promise durable accounts or allow real applicant data in a public demo. Resume and answer content is sent to Groq. Restrict access for private testing.
5. Check `/_stcore/health`, then test sign-up, reload, logout, guest text interview, skip, answer editing, scorecard and history. Verify an oversized answer remains editable. Test a quota failure without losing the draft. Check that the session cookie survives a normal reload over HTTPS.
6. Monitor Cloud logs and Groq usage. The app may sleep. If quotas run out, wait for reset. Keep billing disabled. For rollback redeploy the last tested commit and revoke any exposed key. For permanent use migrate the SQLite-backed account and guest tables to durable storage first.

Run `python -m unittest discover tests` before publishing. The suite uses simulated provider responses.
