"""The practice review shown after an interview.

Everything here is drawn from the scorer's result. Opening a question or a tab
happens in the browser, so nothing is ever scored twice.
"""

import base64
import html

import streamlit as st

from evaluation import DIMENSIONS, STATUS_LABELS
from report_art import svg

TABS = ("Overview", "Answers", "Resume fit", "Next steps")
HEADINGS = {
    "complete": "Review your answers and identify what to practise next.",
    "partial": "Some questions have no recorded answer. Review what was assessed.",
    "none": "No answers were recorded in this session.",
}


def _text(value):
    """Safe inside the page: no tags, no maths, and no blank lines to end the HTML block."""
    return html.escape(str(value)).replace("$", "&#36;").replace("\r", "").replace("\n", "&#10;")


def _read(result):
    """The evaluated questions, numbered for display."""
    return [
        {**answer, "number": number, "answered": answer["score"] is not None}
        for number, answer in enumerate(result["answers"], 1)
    ]


def _list(values, css=""):
    return f'<ul class="{css}">' + "".join(f"<li>{_text(v)}</li>" for v in values) + "</ul>"


def _joined(values):
    values = [str(v).strip().rstrip(".") for v in values]
    return values[0] if len(values) == 1 else ", ".join(values[:-1]) + " and " + values[-1]


def _capital(words):
    return words[:1].upper() + words[1:]


# --- The three numbers and what they mean --------------------------------------

def _metrics(items, result, count):
    total = len(items)
    if count:
        score = f'<b>{result["interview_score"]}</b><span>out of 100</span>'
        note = (
            f"Average of all {total} answers." if count == total
            else f"Partial assessment: average of {count} of {total} answers."
        )
    else:
        score, note = '<b class="none">Not assessed</b>', "No answers were assessed."
    fit = result.get("resume_fit_percent")
    if fit is None:
        fit_value, fit_bar = '<b class="none">Not available</b>', ""
    else:
        fit_value = f"<b>{int(fit)}%</b><span>estimated</span>"
        fit_bar = _bar(int(fit), "Resume fit")
    dimensions = ""
    if count:
        rows = "".join(
            f'<div><dt>{label}</dt><dd>{result["dimensions"][name]}<small>/{most}</small></dd>'
            f'{_bar(round(result["dimensions"][name] / most * 100), label)}</div>'
            for name, label, most in DIMENSIONS
        )
        dimensions = f'<dl class="dimensions">{rows}</dl>'
    return (
        '<dl class="metrics">'
        f"<div><dt>Interview score</dt><dd>{score}</dd><p>{note}</p></div>"
        f"<div><dt>Resume fit</dt><dd>{fit_value}</dd>{fit_bar}<p>Separate from your interview score.</p></div>"
        f"<div><dt>Questions answered</dt><dd><b>{count}</b><span>of {total}</span></dd>"
        f"<p>Completion {round(count / total * 100)}%.</p></div>"
        f"</dl>{dimensions}"
    )


def _bar(percent, label):
    return (
        f'<div class="meter" role="img" aria-label="{label}: {percent} percent">'
        f'<span style="width:{percent}%"></span></div>'
    )


def _summary(items, result, count):
    if not count:
        text = (
            "Your interview wasn't assessed because no answers were recorded. "
            "You can still review the suggested topics and resume insights."
        )
    elif count < len(items):
        text = (
            f"{count} of {len(items)} questions were assessed. This is a partial assessment, "
            "not comparable with a completed interview."
        )
    else:
        best = max(items, key=lambda item: item["score"])
        worst = min(items, key=lambda item: item["score"])
        text = (
            f'Your strongest answer was question {best["number"]} ({best["score"]} of 100). '
            f'The most room to improve is in question {worst["number"]} ({worst["score"]} of 100).'
            if best["score"] != worst["score"]
            else f'All {len(items)} answers scored {best["score"]} of 100.'
        )
    return f'<p class="summary">{_text(text)}</p>'


# --- The four sections ---------------------------------------------------------

def _steps(items, result):
    steps = []
    open_ones = [str(item["number"]) for item in items if not item["answered"]]
    weak = sorted((i for i in items if i["answered"] and i["score"] < 80), key=lambda i: i["score"])
    for item in weak[:2]:
        advice = item["improvements"][:2] or (["Cover " + _joined(item["missing"])] if item["missing"] else [])
        if advice:
            steps.append((f'Rework your answer to question {item["number"]}', _capital(_joined(advice)) + "."))
    if open_ones:
        noun = "question " if len(open_ones) == 1 else "questions "
        steps.append((f"Prepare an answer to {noun}{_joined(open_ones)}", "Start from the topics listed under Answers."))
    skills = _skills(result)
    if skills:
        steps.append(("Build evidence your resume does not yet show", _capital(_joined(skills[:3])) + "."))
    steps.append(("Take another practice interview", "Try your improved answers out loud or in writing."))
    return steps


def _skills(result):
    return result.get("missing_skills", [])


def _step_list(steps):
    return '<ol class="plan">' + "".join(
        f"<li><b>{_text(title)}</b><p>{_text(detail)}</p></li>" for title, detail in steps
    ) + "</ol>"


def _overview(items, result):
    rows = ""
    for item in items:
        value = (
            f'{_bar(item["score"], "Score")}<b>{item["score"]}<small>/100</small></b>'
            if item["answered"] else f'<span class="state">{STATUS_LABELS[item["status"]]}</span>'
        )
        rows += f'<li><i>{item["number"]:02d}</i><p>{_text(item["question"])}</p><div>{value}</div></li>'
    return (
        '<div class="split"><section><h3>Question by question</h3>'
        f'<ol class="glance">{rows}</ol></section>'
        f"<section><h3>Start here</h3>{_step_list(_steps(items, result)[:2])}</section></div>"
    )


def _question(item, open_):
    parts = [f'<h4>Question</h4><p>{_text(item["question"])}</p>']
    if item["answer"]:
        parts.append(f'<h4>Your answer</h4><blockquote>{_text(item["answer"])}</blockquote>')
    elif item["status"] == "transcription_failed":
        parts.append('<h4>Your answer</h4><p class="quiet">Your voice was not transcribed. This is not scored.</p>')
    else:
        parts.append('<h4>Your answer</h4><p class="quiet">No answer was recorded.</p>')
    if item["answered"]:
        marks = " · ".join(f'{label} {item["dimensions"][name]}/{most}' for name, label, most in DIMENSIONS)
        parts.append(f"<h4>Marks</h4><p>{marks}</p>")
        if item["evidence"]:
            parts.append(f'<h4>Based on</h4><p>{_text(item["evidence"])}</p>')
    for title, key in (("What worked", "strengths"), ("Factual errors", "factual_errors")):
        if item[key]:
            parts.append(f"<h4>{title}</h4>{_list(item[key], 'points')}")
    if item["missing"]:
        title = "Missing concepts" if item["answered"] else "Topics to practise"
        parts.append(f"<h4>{title}</h4>{_list(item['missing'], 'points')}")
    if item["improvements"]:
        parts.append(f"<h4>How to improve</h4>{_list(item['improvements'], 'points')}")
    if item["approach"]:
        parts.append(f'<h4>A way to answer it</h4><p>{_text(item["approach"])}</p>')
    value = f'{item["score"]} / 100' if item["answered"] else STATUS_LABELS[item["status"]]
    return (
        f'<details{" open" if open_ else ""}><summary><i>{item["number"]:02d}</i>'
        f'<span class="title">{_text(item["question"])}</span><span class="value">{value}</span>'
        '<span class="msr chevron" aria-hidden="true">expand_more</span></summary>'
        f'<div class="detail">{"".join(parts)}</div></details>'
    )


def _answers(items, all_open=False):
    return '<div class="questions">' + "".join(
        _question(item, all_open or item["number"] == 1) for item in items
    ) + "</div>"


def _fit(result, role):
    fit = result.get("resume_fit_percent")
    body = "<h3>Resume alignment</h3>"
    if fit is None:
        body += '<p class="quiet">No resume estimate is available for this session.</p>'
    else:
        body += (
            f'<p class="lede"><b>{int(fit)}%</b> estimated alignment with the {_text(role)} role.</p>'
            f'{_bar(int(fit), "Resume fit")}'
            '<p class="quiet">An AI estimate from your resume and target role. It is not a chance of being hired.</p>'
        )
    skills = _skills(result)
    if skills:
        rows = "".join(f"<tr><th scope=\"row\">{_text(s)}</th><td>Not evidenced</td></tr>" for s in skills)
        body += (
            '<table><thead><tr><th scope="col">Skill</th><th scope="col">In your submitted resume</th></tr></thead>'
            f"<tbody>{rows}</tbody></table>"
            '<p class="quiet">This means the resume does not show them, not that you lack them.</p>'
        )
    return f'<div class="narrow">{body}</div>'


def _brief(result):
    """The recommended project as a short brief, or as written when that is all there is."""
    objective = result.get("project_objective") or ""
    tools = result.get("project_technologies") or []
    tasks = result.get("project_deliverables") or []
    idea = result.get("project_idea") or ""
    if not (objective or idea):
        return "", ""
    body, plain = "", ["A project to build next"]
    if objective and tasks:
        body += f"<h4>Objective</h4><p>{_text(objective)}</p>"
        plain += ["", "Objective: " + objective]
        if tools:
            body += f"<h4>Technologies</h4>{_list(tools, 'tags')}"
            plain.append("Technologies: " + ", ".join(tools))
        body += f"<h4>What to build</h4>{_list(tasks, 'points')}"
        plain += ["What to build:"] + ["- " + task for task in tasks]
    else:
        body += f"<p>{_text(idea)}</p>"
        plain += ["", idea]
    return body, "\n".join(plain)


def _next(items, result, copy=True):
    body, plain = _brief(result)
    project = ""
    if body:
        button = ""
        if copy:
            code = base64.b64encode(plain.encode("utf-8")).decode("ascii")
            button = (
                f'<button type="button" class="quiet-button" data-copy="{code}">'
                '<span class="msr" aria-hidden="true">content_copy</span><span role="status">Copy brief</span></button>'
            )
        basis = (
            "Chosen from the weaknesses in your answers." if result.get("recommendation_basis") == "performance"
            else "Based on your role and resume, as no answers were assessed."
        )
        project = (
            f'<section><h3>A project to build next</h3><p class="quiet">{basis}</p>{body}'
            f'<p class="quiet">A learning exercise, not a validated or production system.</p>{button}</section>'
        )
    return (
        f'<div class="split"><section><h3>What to practise</h3>{_step_list(_steps(items, result))}</section>'
        f"{project}</div>"
    )


def _session(video, violations, asked=None, total=0):
    if not video:
        line = "Text interview. Tab switching is not monitored in this mode."
    elif violations:
        line = f"{len(violations)} tab or window warning(s) recorded: " + "; ".join(map(str, violations)) + "."
    else:
        line = "No tab or window switching was recorded."
    if video and asked is not None:
        line += f" The interviewer asked {asked} of {total} prepared questions."
    return (
        f'<footer class="session"><h3>Session</h3><p>{_text(line)}</p>'
        "<p>AI-generated practice feedback is not a hiring decision.</p></footer>"
    )


# --- The page ------------------------------------------------------------------

def show_report(action, on_action, extras=()):
    state_ = st.session_state
    result = state_.result
    video = state_.mode == "video"
    items = _read(result)
    count = sum(item["answered"] for item in items)
    kind = "none" if not count else "complete" if count == len(items) else "partial"
    status = {"complete": "Interview complete", "partial": "Partly answered", "none": "Not assessed"}[kind]
    meta = f'{state_.name} · {state_.role} · {"Video" if video else "Text"} interview'
    seconds = result.get("duration_seconds")
    if seconds:
        meta += f" · {seconds // 60} min {seconds % 60} s"
    art = base64.b64encode(svg(kind).encode("utf-8")).decode("ascii")
    intro = (
        f'<header class="intro-block"><div><h1>Your practice review</h1><p class="meta">{_text(meta)}</p>'
        f'<p class="status {kind}">{status}</p><p class="lede">{HEADINGS[kind]}</p></div>'
        f'<img src="data:image/svg+xml;base64,{art}" alt=""></header>'
    )
    numbers = _metrics(items, result, count) + _summary(items, result, count)
    session = _session(video, state_.get("violations", []), result.get("asked_count"), len(items))

    with st.container(key="report"):
        st.markdown(intro, unsafe_allow_html=True)
        with st.container(horizontal=True, vertical_alignment="center", key="report_actions"):
            if st.button(action, type="primary"):
                on_action()
            for label, handler in extras:
                st.button(label, on_click=handler)
            if not any(label == "Return to dashboard" for label, _ in extras) and st.button("Return home"):
                st.query_params.clear()
                st.rerun()
            st.markdown(
                '<button type="button" class="quiet-button" data-print>'
                '<span class="msr" aria-hidden="true">print</span>Print or save as PDF</button>',
                unsafe_allow_html=True, width="content",
            )
        st.markdown(numbers, unsafe_allow_html=True)
        overview, answers, fit, next_ = st.tabs(TABS)
        with overview:
            st.markdown(_overview(items, result), unsafe_allow_html=True)
        with answers:
            st.markdown(_answers(items), unsafe_allow_html=True)
        with fit:
            st.markdown(_fit(result, state_.role), unsafe_allow_html=True)
        with next_:
            st.markdown(_next(items, result), unsafe_allow_html=True)
        st.markdown(session, unsafe_allow_html=True)

    # Paper gets one straight document with every section open.
    st.markdown(
        '<div class="print-report">'
        f'<h1>Your practice review</h1><p class="meta">{_text(meta)} · {status}</p>{numbers}'
        f"<h2>Answers</h2>{_answers(items, all_open=True)}{_fit(result, state_.role)}"
        f"<h2>Next steps</h2>{_next(items, result, copy=False)}{session}</div>",
        unsafe_allow_html=True,
    )
    return count


STYLES = """
[data-testid="stMainBlockContainer"] { max-width:1200px; }
.st-key-report { max-width:1104px; width:100%; margin:0 auto; gap:0; }
.st-key-report [data-testid="stMarkdownContainer"], .print-report { color:#111827; }
.st-key-report [data-testid="stMarkdownContainer"] { margin-bottom:0; }
[data-testid="stMain"] :is(.st-key-report, .print-report) :is(h1,h3,h4,p,li,dt,dd,th,td,blockquote,summary) { margin:0; padding:0; line-height:1.55; }

/* A smaller progress line: the report is the point of this page. */
[data-testid="stMain"] ol.steps { max-width:620px; }
[data-testid="stMain"] .steps li { flex-direction:row; justify-content:center; gap:8px; font-size:13px; }
[data-testid="stMain"] .steps li span.msr { width:22px; height:22px; font-size:14px; border-width:1.5px; box-shadow:none !important; }
.steps li::before, .steps li::after { top:11px; height:1px; width:36px; left:-18px; }

.intro-block { display:flex; align-items:center; justify-content:space-between; gap:32px; padding-top:8px; }
[data-testid="stMain"] .intro-block h1 { font-size:34px; font-weight:600; line-height:1.25; }
[data-testid="stMain"] .intro-block p.meta { margin-top:8px; color:#64748b; font-size:14px; }
[data-testid="stMain"] .intro-block p.status { display:inline-block; margin-top:16px; padding:2px 10px; border:1px solid #e2e8f0; border-radius:6px; background:#fff; font-size:12.5px; font-weight:600; }
[data-testid="stMain"] .intro-block p.status.complete { color:#146c43; border-color:#a3cfbb; }
[data-testid="stMain"] .intro-block p.status.partial { color:#8a5a12; border-color:#e8d2a6; }
[data-testid="stMain"] .intro-block p.lede { margin-top:8px; font-size:16px; }
.intro-block img { flex:none; width:156px; height:auto; }
.st-key-report_actions { gap:12px; margin-top:20px; }
.st-key-report_actions > div:last-child { margin-left:auto; }
[data-testid="stMain"] button.quiet-button { display:inline-flex; align-items:center; gap:8px; min-height:44px; padding:0 8px; border:0; background:transparent; color:#204cdb; font:500 14px var(--sans); cursor:pointer; }
.quiet-button span.msr { font-size:18px; }

.metrics { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); margin:32px 0 0; background:#fff; border:1px solid #e2e8f0; border-radius:14px; }
.metrics > div { padding:20px 24px; }
.metrics > div + div { border-left:1px solid #e2e8f0; }
.metrics dt { font-size:13px; font-weight:500; color:#64748b; }
[data-testid="stMain"] .metrics dd { display:flex; align-items:baseline; gap:8px; margin:4px 0 8px; font-variant-numeric:tabular-nums; }
.metrics dd b { font-size:40px; font-weight:600; line-height:1.2; }
.metrics dd b.none { font-size:26px; line-height:48px; }
.metrics dd span { color:#64748b; font-size:14px; }
[data-testid="stMain"] .metrics p { font-size:12.5px; color:#64748b; }
.metrics .meter { margin-bottom:8px; }
[data-testid="stMain"] .dimensions { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:24px; margin:20px 0 0; }
.dimensions dt { font-size:13px; font-weight:500; color:#64748b; }
[data-testid="stMain"] .dimensions dd { margin:4px 0 8px; font-size:22px; font-weight:600; font-variant-numeric:tabular-nums; }
.dimensions small { font-size:13px; font-weight:500; color:#64748b; }
@media (max-width:640px) { [data-testid="stMain"] .dimensions { grid-template-columns:repeat(2,minmax(0,1fr)); gap:16px; } }
.meter { height:6px; border-radius:3px; background:#e6ebf4; overflow:hidden; }
.meter span { display:block; height:100%; background:#204cdb; animation:meter .6s cubic-bezier(.22,1,.36,1); }
@keyframes meter { from { width:0; } }
[data-testid="stMain"] p.summary { margin-top:16px; padding:12px 16px; background:#edf2ff; border-radius:10px; font-size:14.5px; }

.st-key-report [data-testid="stTabs"] { margin-top:32px; }
.st-key-report [data-baseweb="tab-list"] { gap:28px; border-bottom:1px solid #e2e8f0; overflow-x:auto; }
[data-testid="stMain"] .st-key-report button[data-baseweb="tab"] { min-height:44px; padding:0 2px; border:0; border-radius:0; background:transparent; }
.st-key-report button[data-baseweb="tab"] p { font-size:14.5px; font-weight:500; white-space:nowrap; }
.st-key-report [data-baseweb="tab-panel"] { padding-top:24px; }

[data-testid="stMain"] :is(.st-key-report, .print-report) h3 { font-size:18px; font-weight:600; margin-bottom:16px; }
[data-testid="stMain"] :is(.st-key-report, .print-report) h4 { font-family:var(--sans); font-size:13px; font-weight:600; color:#64748b; margin:20px 0 6px; }
[data-testid="stMain"] :is(.st-key-report, .print-report) p.quiet { color:#64748b; font-size:13px; margin-top:12px; }
.split { display:grid; grid-template-columns:minmax(0,7fr) minmax(0,5fr); gap:48px; align-items:start; }
.narrow { max-width:720px; }
[data-testid="stMain"] p.lede b { font-size:22px; font-variant-numeric:tabular-nums; }
.narrow .meter { margin-top:12px; }

[data-testid="stMain"] ol.glance, [data-testid="stMain"] ol.plan { list-style:none; margin:0; padding:0; }
.glance li { display:grid; grid-template-columns:28px minmax(0,1fr) 120px; gap:12px; align-items:center; padding:14px 0 !important; border-top:1px solid #e2e8f0; }
.glance li > i, .questions summary i { font-style:normal; font-size:13px; font-weight:600; color:#64748b; font-variant-numeric:tabular-nums; }
[data-testid="stMain"] .glance li p { font-size:14px; }
.glance li > div { display:flex; align-items:center; justify-content:flex-end; gap:10px; font-variant-numeric:tabular-nums; }
.glance .meter { flex:1; }
.glance b small { color:#64748b; font-weight:500; }
.state { font-size:12.5px; color:#64748b; white-space:nowrap; }
[data-testid="stMain"] ol.plan { counter-reset:plan; }
.plan li { counter-increment:plan; position:relative; padding:0 0 16px 36px !important; }
.plan li::before { content:counter(plan); position:absolute; left:0; top:0; width:24px; height:24px; display:grid; place-items:center; border-radius:6px; background:#edf2ff; color:#204cdb; font-size:12.5px; font-weight:600; }
[data-testid="stMain"] .plan li b { font-size:14.5px; font-weight:600; }
[data-testid="stMain"] .plan li p { color:#64748b; font-size:13.5px; }

.questions { background:#fff; border:1px solid #e2e8f0; border-radius:14px; }
.questions details + details { border-top:1px solid #e2e8f0; }
.questions summary { display:grid; grid-template-columns:28px minmax(0,1fr) auto 24px; gap:12px; align-items:center; min-height:60px; padding:10px 20px !important; cursor:pointer; list-style:none; }
.questions summary::-webkit-details-marker { display:none; }
.questions summary:focus-visible { outline:3px solid #204cdb; outline-offset:-3px; border-radius:12px; }
.questions .title { font-size:14.5px; font-weight:500; overflow:hidden; white-space:nowrap; text-overflow:ellipsis; }
.questions .value { font-size:13px; font-weight:600; color:#64748b; white-space:nowrap; font-variant-numeric:tabular-nums; }
.questions .chevron { color:#64748b; transition:transform .22s cubic-bezier(.22,1,.36,1); }
.questions details[open] .chevron { transform:rotate(180deg); }
.questions .detail { max-width:70ch; padding:0 20px 20px 60px; font-size:14.5px; animation:reveal .22s cubic-bezier(.22,1,.36,1); }
[data-testid="stMain"] .questions .detail h4:first-child { margin-top:4px; }
[data-testid="stMain"] .questions blockquote p, [data-testid="stMain"] .questions blockquote { border-left:3px solid #e2e8f0; padding-left:14px !important; color:#111827 !important; opacity:1; white-space:pre-wrap; overflow-wrap:anywhere; }
@keyframes reveal { from { opacity:0; transform:translateY(-6px); } }
[data-testid="stMain"] ul.points { margin:0; padding-left:18px; }
[data-testid="stMain"] ul.points li { margin:2px 0; font-size:14.5px; }
[data-testid="stMain"] ul.tags { display:flex; flex-wrap:wrap; gap:8px; margin:0; padding:0; list-style:none; }
[data-testid="stMain"] ul.tags li { margin:0; padding:2px 10px; border:1px solid #e2e8f0; border-radius:6px; font-size:13px; }

:is(.st-key-report, .print-report) table { width:100%; margin-top:24px; border-collapse:collapse; font-size:14px; }
:is(.st-key-report, .print-report) :is(th,td) { padding:10px 0 !important; border:0; border-bottom:1px solid #e2e8f0; text-align:left; }
:is(.st-key-report, .print-report) thead th { font-size:12.5px; font-weight:600; color:#64748b; }
:is(.st-key-report, .print-report) tbody th { font-weight:500; }
:is(.st-key-report, .print-report) td { color:#64748b; }
.session { margin-top:40px; padding-top:20px; border-top:1px solid #e2e8f0; }
[data-testid="stMain"] .session h3 { font-size:14px; margin-bottom:6px; }
[data-testid="stMain"] .session p { font-size:13px; color:#64748b; }
.print-report { display:none; }
[data-testid="stElementContainer"]:has(.print-report) { display:none; }

@media (max-width:900px) {
    .split { grid-template-columns:minmax(0,1fr); gap:32px; }
    .intro-block img { width:116px; }
}
@media (max-width:640px) {
    .intro-block { gap:12px; align-items:flex-start; }
    [data-testid="stMain"] .intro-block h1 { font-size:26px; }
    .intro-block img { width:84px; }
    .st-key-report_actions > div:last-child { margin-left:0; }
    .metrics { grid-template-columns:minmax(0,1fr); }
    .metrics > div { padding:16px; }
    .metrics > div + div { border-left:0; border-top:1px solid #e2e8f0; }
    .st-key-report [data-baseweb="tab-list"] { gap:14px; }
    .st-key-report button[data-baseweb="tab"] p { font-size:13.5px; }
    .glance li { grid-template-columns:24px minmax(0,1fr); }
    .glance li > div { grid-column:2; justify-content:flex-start; }
    .glance .meter { max-width:160px; }
    .questions summary { grid-template-columns:24px minmax(0,1fr) 24px; padding:10px 14px !important; }
    .questions summary .value { grid-column:2; grid-row:2; }
    .questions summary .chevron { grid-column:3; grid-row:1; }
    .questions .title { white-space:normal; }
    .questions .detail { padding:0 14px 16px 14px; }
}
@media print {
    @page { margin:14mm; }
    html, body, #root, .stApp, [data-testid="stApp"], [data-testid="stAppViewContainer"], [data-testid="stMain"], [data-testid="stMainBlockContainer"] { height:auto !important; min-height:0 !important; overflow:visible !important; position:static !important; background:#fff !important; }
    [data-testid="stMainBlockContainer"] { max-width:none !important; padding:0 !important; }
    * { animation:none !important; transition:none !important; }
    [data-testid="stLayoutWrapper"]:has(> .st-key-cardhead), .st-key-cardhead, [data-testid="stLayoutWrapper"]:has(> .st-key-report), .st-key-report, iframe, [role="dialog"] { display:none !important; }
    [data-testid="stElementContainer"]:has(.print-report), .print-report { display:block !important; }
    .print-report .split { grid-template-columns:minmax(0,1fr); gap:20px; }
    .print-report .chevron { display:none; }
    .print-report details, .print-report .metrics, .print-report tr, .print-report .plan li { break-inside:avoid; }
    [data-testid="stMain"] .print-report :is(h2,h3,h4) { break-after:avoid; }
    [data-testid="stMain"] .print-report h1 { font-size:24px; }
    [data-testid="stMain"] .print-report h2 { font-size:17px; margin:24px 0 10px; }
    .print-report .narrow { margin-top:24px; }
    .print-report .questions .title { white-space:normal; }
    * { -webkit-print-color-adjust:exact; print-color-adjust:exact; }
}
"""
