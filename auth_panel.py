"""The illustration carousel beside the login and sign-up forms.

It is one self-contained frame, so its timers never rerun the app or touch the form.
"""

import streamlit.components.v1 as components

from auth_art import ASSETS

SLIDES = (
    ("practice", "From Practice to Placement.",
     "Prepare smarter, interview better, and take the next step towards your dream job."),
    ("feedback", "Turn Feedback into Progress.",
     "See your score for each answer, what was missing and what to work on next."),
    ("confidence", "Walk Into Every Interview Confident.",
     "Practise out loud until the real conversation feels familiar."),
)

PAGE = """<!doctype html><meta charset="utf-8">
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');
html,body{height:100%;margin:0;overflow:hidden;background:transparent;font-family:Poppins,system-ui,sans-serif}
main{height:100%;display:flex;flex-direction:column;justify-content:center;animation:in .5s ease-out}
.stage{flex:0 1 auto;min-height:0;display:grid}
.slide{grid-area:1/1;min-height:0;display:flex;flex-direction:column;align-items:center;justify-content:center;
  text-align:center;opacity:0;visibility:hidden;transform:translateY(10px);
  transition:opacity .5s ease,transform .5s ease,visibility .5s}
.slide.on{opacity:1;visibility:visible;transform:none}
.slide svg{flex:0 1 auto;min-height:0;width:100%;max-width:460px;height:min(56vh,390px)}
h2{margin:18px 12px 0;font-size:clamp(21px,2.1vw,28px);line-height:1.3;font-weight:700;color:#111827}
p{margin:8px 12px 0;max-width:34em;font-size:14px;line-height:1.6;color:#64748b}
nav{flex:none;display:flex;justify-content:center;align-items:center;height:44px;margin-top:14px;padding-bottom:12px}
button{border:0;background:transparent;padding:0;cursor:pointer;height:44px;min-width:28px;display:grid;place-items:center;color:#64748b}
button i{display:block;width:8px;height:8px;border-radius:4px;background:#b9c6e4;transition:width .2s,background .2s}
button[aria-current="true"] i{width:24px;background:#204cdb}
button:focus-visible{outline:2px solid #204cdb;outline-offset:-4px;border-radius:8px}
#pause{margin-left:10px;min-width:44px}
#pause svg{width:14px;height:14px;fill:currentColor}
.paused svg *{animation-play-state:paused!important}
@keyframes in{from{opacity:0}to{opacity:1}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}#pause{display:none}}
</style>
<main aria-roledescription="carousel" aria-label="What you can do with Easyhire">
<div class="stage">__SLIDES__</div>
<nav>__DOTS__<button id="pause" type="button" aria-label="Pause animations"></button></nav>
</main>
<script>
const slides = [...document.querySelectorAll(".slide")];
const dots = [...document.querySelectorAll("[data-go]")];
const main = document.querySelector("main");
const pause = document.getElementById("pause");
const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
let current = 0, paused = false, hovering = false, focused = false;
function show(index) {
  current = index;
  slides.forEach((slide, i) => { slide.classList.toggle("on", i === index); slide.setAttribute("aria-hidden", i !== index); });
  dots.forEach((dot, i) => dot.setAttribute("aria-current", i === index));
}
function icon() {
  pause.innerHTML = paused
    ? '<svg viewBox="0 0 14 14"><path d="M3 1.5l9 5.5-9 5.5z"/></svg>'
    : '<svg viewBox="0 0 14 14"><path d="M2.5 1.5h3v11h-3zM8.5 1.5h3v11h-3z"/></svg>';
  pause.setAttribute("aria-label", paused ? "Play animations" : "Pause animations");
}
let timer;
function restart() {
  clearInterval(timer);
  if (still) return;
  timer = setInterval(() => { if (!paused && !hovering && !focused) show((current + 1) % slides.length); }, 7000);
}
dots.forEach((dot, i) => dot.addEventListener("click", () => { show(i); restart(); }));
pause.addEventListener("click", () => { paused = !paused; main.classList.toggle("paused", paused); icon(); });
main.addEventListener("mouseenter", () => hovering = true);
main.addEventListener("mouseleave", () => hovering = false);
main.addEventListener("focusin", (event) => focused = event.target.matches(":focus-visible"));
main.addEventListener("focusout", () => focused = false);
// Follow the form: logging in shows the progress scene, signing up the first one.
const host = window.parent.document;
const heading = slides[1].querySelector("h2"), copy = slides[1].querySelector("p");
const words = [heading.textContent, copy.textContent];
let mode;
function follow() {
  const next = host.body.dataset.auth || (new URLSearchParams(window.parent.location.search).get("view") === "signup" ? "signup" : "login");
  if (next === mode) return;
  mode = next;
  const login = mode === "login";
  heading.textContent = login ? "Your Next Opportunity Awaits." : words[0];
  copy.textContent = login ? "Continue your preparation and get one step closer to your dream career." : words[1];
  show(login ? 1 : 0);
  restart();
}
icon(); follow();
new MutationObserver(follow).observe(host.body, { attributes: true, attributeFilter: ["data-auth"] });
</script>"""


def _page():
    slides = "".join(
        f'<section class="slide">{(ASSETS / f"{name}.svg").read_text(encoding="utf-8")}'
        f"<h2>{title}</h2><p>{text}</p></section>"
        for name, title, text in SLIDES
    )
    dots = "".join(
        f'<button type="button" data-go aria-label="Show scene {number}: {title}"><i></i></button>'
        for number, (_, title, _) in enumerate(SLIDES, 1)
    )
    return PAGE.replace("__SLIDES__", slides).replace("__DOTS__", dots)


def show_carousel():
    # The height here is a fallback; the account styles fit it to the window.
    components.html(_page(), height=640)
