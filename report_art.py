"""The character holding a clipboard, drawn once for each kind of scorecard.

Run `python report_art.py` after changing a drawing to rewrite assets/report/*.svg.
"""

from pathlib import Path

from auth_art import BLUE, BUTTER, INK, MINT, SKIN, SKY, STYLE, floor, head, leaves, line, neck, shape, star
from interview_art import HANGING, POINTING, figure

ASSETS = Path(__file__).with_name("assets") / "report"

MOTION = """<style>
.nod{animation:nod 8s ease-in-out infinite;transform-box:view-box;transform-origin:212px 140px}
@keyframes nod{0%,10%,22%,100%{transform:rotate(0)}14%{transform:rotate(5deg)}18%{transform:rotate(-1deg)}}
.hold{animation:hold 7s ease-in-out infinite}
@keyframes hold{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}
.draw{stroke-dasharray:240;animation:draw 7s cubic-bezier(.22,1,.36,1) infinite}
@keyframes draw{0%{stroke-dashoffset:240}35%,92%{stroke-dashoffset:0}100%{stroke-dashoffset:240}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
</style>"""


def _clipboard(ticked):
    """Three rows; as many are ticked as the person has answered."""
    rows = ""
    for index in range(3):
        y = 190 + index * 18
        mark = (
            f'<path class="l tick" style="stroke-width:2.4;animation-delay:{index * .4:.1f}s" d="M227 {y}l3 4 6-8"/>'
            if index < ticked else f'<circle cx="231" cy="{y}" r="4" fill="#fff" stroke="#9aa8c7" stroke-width="1.6"/>'
        )
        rows += mark + f'<rect x="242" y="{y - 3}" width="{36 - index * 5}" height="6" rx="3" fill="#cdd6ea"/>'
    return (
        f'<rect class="o" x="214" y="162" width="76" height="86" rx="9" fill="#fff"/>'
        f'<rect class="o" x="237" y="155" width="30" height="13" rx="5" fill="{MINT}"/>{rows}'
    )


def _figure(ticked, mouth, tilt, head_class):
    return f"""<circle cx="218" cy="156" r="104" fill="{SKY}"/>
<g class="breathe">{neck(212, 150)}
{shape("M192 146c-20 8-26 30-24 56 1 18 2 34 8 58h74c6-30 10-52 2-76-6-18-22-30-54-28z", BLUE)}
{shape("M196 142q14 18 34 2l-3 15q-13 9-26-4z", "#fff")}
<g class="{head_class}">{head(212, 108, tilt, mouth)}</g>
<g class="hold">{shape("M244 156c18 8 30 30 54 52l-6 22-22-2-30-48z", BLUE)}
{_clipboard(ticked)}
{shape("M292 214c-10-4-18 0-16 8 2 6 12 12 20 8z", SKIN)}
{shape("M186 160c-18 14-24 44-12 64 6 10 16 12 28 10l22-6-4-18-18 2c-4-14 0-26 4-38z", BLUE)}
{shape("M216 212c8-3 16 0 16 6s-8 12-16 12z", SKIN)}</g></g>
{line("M118 258h200", f'style="stroke:{INK};opacity:.25"')}"""


def _journey():
    """Standing beside three rising steps, with an arrow drawing itself upwards."""
    steps = "".join(
        f'<rect class="o" x="{x}" y="{354 - h}" width="52" height="{h}" rx="6" fill="{colour}"/>'
        for x, h, colour in ((262, 56, SKY), (314, 106, "#9db4f0"), (366, 160, BLUE))
    )
    arrow = (
        f'<path class="draw" d="M264 262C300 250 318 208 346 196S384 150 402 128" fill="none" stroke="{INK}" stroke-width="3.2" stroke-linecap="round"/>'
        f'<path class="l" style="stroke-width:3.2" d="M386 126l18-2 2 18"/>'
    )
    return (
        f'<circle cx="236" cy="206" r="150" fill="{SKY}" opacity=".45"/>{floor()}{steps}{arrow}'
        f'<g transform="translate(70 354) scale(.8)">{leaves(0, 0)}</g>'
        f'{figure(-76, (HANGING, POINTING), -4)}'
        f'{star(250, 90, 1, BUTTER)}{star(404, 76, .8, MINT, -2)}{star(86, 120, .8, SKY, -4)}'
    )


# The number of ticked rows matches the number of answered questions.
SCENES = {
    "complete": lambda: _figure(3, "smile", -4, "nod"),
    "partial": lambda: _figure(1, "calm", 3, ""),
    "none": lambda: _figure(0, "calm", 6, ""),
}


def journey_svg():
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="30 50 400 314">'
        f"{STYLE}{MOTION}{_journey()}</svg>"
    )


def svg(state):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="108 46 220 214">'
        f"{STYLE}{MOTION}{SCENES[state]()}</svg>"
    )


if __name__ == "__main__":
    ASSETS.mkdir(parents=True, exist_ok=True)
    for name in SCENES:
        (ASSETS / f"{name}.svg").write_text(svg(name) + "\n", encoding="utf-8")
        print(ASSETS / f"{name}.svg")
    (ASSETS / "journey.svg").write_text(journey_svg() + "\n", encoding="utf-8")
    print(ASSETS / "journey.svg")
