"""Draws the interview-journey scenes with the same character as the account pages.

Run `python interview_art.py` after changing a drawing to rewrite assets/interview/*.svg.
"""

import base64
from pathlib import Path

from auth_art import (
    BLUE, BUTTER, INK, LILAC, MINT, PEACH, SKIN, SKY, STYLE,
    card, floor, head, leaves, line, neck, shape, standing_legs, star,
)

FOLDER = Path(__file__).with_name("assets")
ASSETS = FOLDER / "interview"

# --- Arms, drawn for a body centred on x=212 ----------------------------------
HANGING = (
    shape("M194 154c-20 10-30 34-33 62l-3 28 19 2 7-30c3-12 9-22 18-28z", BLUE)
    + shape("M159 242c-3 8-2 18 4 22 4 2 7-1 5-5 6 5 11 1 9-5v-11z", SKIN)
)
WAVING = (
    '<g class="gesture" style="transform-origin:238px 162px;animation-duration:1.6s">'
    + shape("M232 150c16 2 28-8 34-22l8-36 21 6-9 40c-8 24-30 36-54 32z", BLUE)
    + shape("M276 92c-6-8-8-20-3-21 4-1 5 6 6 9-2-13 1-19 5-18 4 0 4 8 4 16 2-12 5-16 8-14 4 2 0 10-1 17 3-7 8-9 9-6 1 5-4 13-8 20z", SKIN)
    + "</g>"
)
POINTING = (
    '<g class="gesture" style="transform-origin:238px 164px">'
    + shape("M232 150c18 6 26 24 42 30l30-30 15 14-35 42c-8 8-20 6-30-2l-24-24z", BLUE)
    + shape("M303 151l12-12c4-3 8-5 20-9 6-1 7 5 1 7l-10 5c6 4 4 9-1 12l-12 8z", SKIN)
    + "</g>"
)
THINKING = (
    '<g class="gesture" style="transform-origin:240px 190px;animation-duration:5s">'
    + shape("M234 154c14 16 28 44 16 58-10 10-26 4-36-14l-10-42 17-6 12 32c6 6 8 2 4-10z", BLUE)
    + shape("M204 158c-6-6-6-14-1-20 6-5 14-5 16 1 2 8-2 14-6 20z", SKIN)
    + "</g>"
)
HOLDING = (
    '<g class="type">'
    + shape("M194 154c-24 12-40 36-36 54 3 12 14 16 26 12l30-14-8-18-22 8c2-10 10-18 20-24z", BLUE)
    + shape("M208 186c8-4 18-4 20 2 2 6-8 10-18 14z", SKIN)
    + "</g>"
)


def figure(dx, arms, tilt=-4, mouth="smile"):
    """The whole character, moved sideways by dx."""
    return f"""<g transform="translate({dx} 0)">
<g id="legs">{standing_legs()}</g>
<g id="character" class="breathe">{neck(212, 150)}
{shape("M192 146c-20 8-26 30-24 56 1 18 2 34 12 48 20 8 46 8 66-2 4-26 8-50 0-74-6-18-22-30-54-28z", BLUE)}
{shape("M196 142q14 18 34 2l-3 15q-13 9-26-4z", "#fff")}
{head(212, 108, tilt, mouth)}
{"".join(arms)}</g></g>"""


def backdrop(colour, dot):
    return (
        f'<path class="blob" d="M60 118C100 46 192 78 266 52s152 30 150 112-4 112-60 162-176 34-244 0S20 188 60 118z" fill="{colour}" opacity=".75"/>'
        f'<circle cx="52" cy="112" r="14" fill="{dot}"/>'
    )


def sheet(x, y, rows=4):
    """A resume page."""
    lines = "".join(
        f'<rect x="{x + 18}" y="{y + 66 + i * 22}" width="{w}" height="6" rx="3" fill="#cdd6ea"/>'
        for i, w in enumerate((104, 82, 96, 70, 90)[:rows])
    )
    return (
        f'<rect x="{x + 6}" y="{y + 8}" width="140" height="190" rx="14" fill="{INK}" opacity=".07"/>'
        f'<rect class="o" x="{x}" y="{y}" width="140" height="190" rx="14" fill="#fff"/>'
        f'<circle class="o" cx="{x + 30}" cy="{y + 30}" r="13" fill="{PEACH}"/>'
        f'<rect x="{x + 52}" y="{y + 22}" width="68" height="7" rx="3.5" fill="{INK}"/>'
        f'<rect x="{x + 52}" y="{y + 35}" width="46" height="5" rx="2.5" fill="#cdd6ea"/>{lines}'
    )


def bubble(x, y, words):
    width = 20 + len(words) * 8
    return (
        f'<g class="say"><path class="o" fill="#fff" d="M{x} {y}h{width}a14 14 0 0 1 0 28h-{width - 14}l-18 13 6-14a14 14 0 0 1 12-27z"/>'
        f'<text x="{x + 8}" y="{y + 18}" style="font-size:12.5px">{words}</text></g>'
    )


def welcome():
    return f"""{backdrop(LILAC, PEACH)}{floor()}
<g transform="translate(66 354)">{leaves(0, 0)}</g><g transform="translate(386 354)">{leaves(0, 0, -1)}</g>
{figure(0, (HANGING, WAVING), -6, "open")}
{bubble(60, 76, "Hi there!")}
{star(116, 190, 1, BUTTER)}{star(356, 52, 1.2, MINT, -2)}{star(376, 220, .8, SKY, -4)}"""


def career():
    target = (
        f'<g class="float" style="animation-delay:-1s"><circle cx="338" cy="136" r="62" fill="#fff" class="o"/>'
        f'<circle class="o" cx="338" cy="136" r="42" fill="{SKY}"/><circle class="o" cx="338" cy="136" r="22" fill="#fff"/>'
        f'<circle cx="338" cy="136" r="8" fill="{BLUE}"/></g>'
    )
    return f"""{backdrop(SKY, BUTTER)}{target}{floor()}
<g transform="translate(386 354) scale(.8)">{leaves(0, 0, -1)}</g>
{figure(-84, (HANGING, POINTING), 5)}
{card(4, 24, 126, -6, "AI Engineer", "A role to aim for", "up", MINT, 0)}
{card(262, 226, 142, 5, "Software Developer", "Or any other role", "doc", PEACH, -2)}
{star(220, 44, 1, BUTTER)}{star(404, 56, .8, LILAC, -3)}"""


def resume():
    magnifier = (
        f'<g class="float" style="animation-delay:-2s"><circle cx="370" cy="238" r="30" fill="{SKY}" fill-opacity=".7" stroke="{BLUE}" stroke-width="7"/>'
        f'<path class="l" style="stroke-width:9" d="M391 260l22 24"/></g>'
    )
    return f"""{backdrop(LILAC, MINT)}{floor()}
<g class="float">{sheet(256, 66)}</g>
{figure(-84, (HANGING, POINTING), 4)}
{magnifier}
{card(4, 18, 134, -5, "Your projects", "Shape the questions", "check", MINT, -1)}
{star(220, 38, .9, BUTTER)}{star(54, 214, .8, SKY, -3)}"""


def scanning():
    scan = f'<g class="float" style="animation-duration:2.4s"><rect x="244" y="150" width="164" height="7" rx="3.5" fill="{BLUE}" opacity=".7"/></g>'
    return f"""{backdrop(SKY, LILAC)}{floor()}
{sheet(256, 66, 5)}<g transform="translate(0 4)">{scan}</g>
{figure(-84, (HANGING, THINKING), 7, "calm")}
{card(4, 24, 118, -6, "Skills", "Taking a look", "doc", BUTTER, 0)}
{card(8, 226, 118, 5, "Experience", "Taking a look", "doc", PEACH, -2)}
{star(220, 40, 1, MINT)}{star(416, 40, .8, BUTTER, -2)}"""


def choose():
    voice = "".join(
        f'<rect class="voice" style="animation-delay:{i * .15:.2f}s" x="{36 + i * 11}" y="216" width="5" height="26" rx="2.5" fill="{BLUE}"/>'
        for i in range(6)
    )
    keys = "".join(
        f'<rect x="{324 + c * 17}" y="{116 + r * 15}" width="11" height="9" rx="2.5" fill="{INK}"/>'
        for r in range(2) for c in range(4)
    )
    dots = "".join(
        f'<circle class="spin" style="animation-delay:{-i * .4:.1f}s" cx="{346 + i * 16}" cy="216" r="5" fill="{BLUE}"/>' for i in range(3)
    )
    return f"""{backdrop(PEACH, MINT)}{floor()}
<g class="float"><circle class="o" cx="70" cy="140" r="46" fill="#fff"/><rect x="59" y="114" width="22" height="36" rx="11" fill="{BLUE}" class="o"/>
{line("M48 138a22 22 0 0 0 44 0M70 160v12M56 172h28")}</g>{voice}
<g class="float" style="animation-delay:-2s"><rect class="o" x="312" y="102" width="88" height="60" rx="12" fill="#fff"/>{keys}
<rect x="338" y="147" width="36" height="7" rx="3" fill="{INK}"/></g>{dots}
{figure(0, (HANGING, THINKING), -7)}
{star(128, 52, 1, BUTTER)}{star(300, 46, 1, LILAC, -2)}{star(390, 282, .8, SKY, -4)}"""


def desk():
    """The interviewer at a desk: headset, laptop, a typing hand and an occasional wave."""
    motion = (
        "<style>.hello{animation:hello 7s ease-in-out infinite;transform-box:view-box;transform-origin:250px 180px}"
        ".glow{animation:glow 3.2s ease-in-out infinite}"
        "@keyframes hello{0%,60%,100%{transform:rotate(0)}68%,80%{transform:rotate(8deg)}74%,86%{transform:rotate(-4deg)}}"
        "@keyframes glow{0%,100%{opacity:.35}50%{opacity:1}}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>"
    )
    wave = (
        '<g class="hello">'
        + shape("M246 176c18 6 36-2 44-18l14-36 20 8-16 42c-10 24-36 32-60 22z", BLUE)
        + shape("M310 122c-6-8-8-20-3-21 4-1 5 6 6 9-2-13 1-19 5-18 4 0 4 8 4 16 2-12 5-16 8-14 4 2 0 10-1 17 3-7 8-9 9-6 1 5-4 13-8 20z", SKIN)
        + "</g>"
    )
    headset = (
        '<g class="sway"><path class="l" style="stroke-width:5" d="M190 122c-12-66 68-72 62-6"/>'
        f'<rect class="o" x="182" y="114" width="15" height="28" rx="7" fill="{BLUE}"/>'
        '<path class="l" style="stroke-width:3" d="M189 140c2 18 14 22 26 19"/>'
        f'<circle class="o glow" cx="218" cy="159" r="4.5" fill="{MINT}"/></g>'
    )
    rows = "".join(
        f'<rect class="glow" style="animation-delay:{i * .5:.1f}s" x="112" y="{232 + i * 12}" width="{w}" height="5" rx="2.5" fill="{BLUE}"/>'
        for i, w in enumerate((46, 32, 40))
    )
    return f"""{motion}{backdrop(SKY, PEACH)}
<g class="breathe">{neck(220, 176)}
{shape("M194 170c-26 8-36 34-34 66l4 62h112l4-62c2-32-10-58-36-66z", BLUE)}
{shape("M204 166q14 18 34 2l-3 15q-13 9-26-4z", "#fff")}
{head(220, 134, -3)}{headset}</g>{wave}
<g class="type">{shape("M180 192c-18 14-26 42-18 58 8 12 26 10 48 4l-4-18-26 4c-2-14 4-28 14-36z", BLUE)}
{shape("M204 238c10-4 20-4 24 2 3 6-8 10-22 14z", SKIN)}</g>
{shape("M90 218h92l16 68h-92z", "#fff")}{rows}{shape("M104 286h120v10H104z", INK)}
{shape("M44 296h352v15H44z", BUTTER)}{line("M72 311v43M368 311v43")}
<g transform="translate(362 296) scale(.55)">{leaves(0, 0, -1)}</g>
{shape("M296 268h30l-4 28h-22z", "#fff")}{line("M326 274c12 0 12 14-1 14")}
{floor()}
{bubble(92, 78, "Hello!")}
{star(120, 62, .9, BUTTER)}{star(386, 76, .8, MINT, -2)}"""


SCENES = {
    "desk": (desk, "Your AI interviewer at a desk with a laptop and headset, waving"),
    "welcome": (welcome, "The Easyhire character waving hello"),
    "career": (career, "The character pointing at a target for the role you want"),
    "resume": (resume, "The character looking over a resume"),
    "scanning": (scanning, "The character thinking while a resume is being read"),
    "choose": (choose, "The character choosing between speaking and typing"),
}


def svg(name):
    drawing, description = SCENES[name]
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 370" role="img" '
        f'aria-label="{description}">{STYLE}{drawing()}</svg>\n'
    )


def _img(text, description, css_class=""):
    data = base64.b64encode(text.encode("utf-8")).decode("ascii")
    return f'<img class="{css_class}" src="data:image/svg+xml;base64,{data}" alt="{description}">'


def picture(path, description=""):
    """A drawing from the assets folder as an image tag."""
    return _img((FOLDER / path).read_text(encoding="utf-8"), description)


def portrait():
    """The character's face, for chat messages."""
    face = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-52 -56 108 108">'
        f'{STYLE}<circle cx="2" cy="-2" r="54" fill="{SKY}"/>{head(0, 2)}</svg>'
    )
    return _img(face, "Priya, your interview coordinator", "portrait")


if __name__ == "__main__":
    ASSETS.mkdir(parents=True, exist_ok=True)
    for name in SCENES:
        (ASSETS / f"{name}.svg").write_text(svg(name), encoding="utf-8")
        print(ASSETS / f"{name}.svg")
