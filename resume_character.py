"""Draws the resume character shown in the upload window, one pose per state.

Run `python resume_character.py` after changing it to rewrite assets/upload/*.svg.
Each part (document, eyes, arms, arrow, pages, stars) is its own animated layer.
"""

from pathlib import Path

ASSETS = Path(__file__).with_name("assets") / "upload"
BLUE, NAVY = "#204cdb", "#111a45"

STYLE = f"""<style>
.o{{stroke:{BLUE};stroke-width:2.6;stroke-linejoin:round;stroke-linecap:round}}
.l{{fill:none;stroke:{BLUE};stroke-width:2.6;stroke-linejoin:round;stroke-linecap:round}}
.bob{{animation:bob 3.6s ease-in-out infinite}}
.blink{{animation:blink 4.8s ease-in-out infinite;transform-box:fill-box;transform-origin:center}}
.wave{{animation:wave 1.1s ease-in-out infinite;transform-box:view-box;transform-origin:134px 88px}}
.sway{{animation:sway 3.6s ease-in-out infinite;transform-box:view-box;transform-origin:134px 88px}}
.rise{{animation:rise 1.8s ease-in-out infinite}}
.drift{{animation:drift 4.4s ease-in-out infinite}}
.twinkle{{animation:twinkle 2.8s ease-in-out infinite;transform-box:fill-box;transform-origin:center}}
.draw{{stroke-dasharray:30;animation:draw .7s .15s ease-out both}}
.scan{{animation:scan 1.8s ease-in-out infinite}}
.lit{{animation:lit 1.8s ease-in-out infinite}}
.hop{{animation:hop 1.2s ease-in-out infinite}}
@keyframes bob{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-5px)}}}}
@keyframes blink{{0%,44%,50%,100%{{transform:scaleY(1)}}47%{{transform:scaleY(.1)}}}}
@keyframes wave{{0%,100%{{transform:rotate(-8deg)}}50%{{transform:rotate(14deg)}}}}
@keyframes sway{{0%,100%{{transform:rotate(0)}}50%{{transform:rotate(5deg)}}}}
@keyframes rise{{0%,100%{{transform:translateY(3px)}}50%{{transform:translateY(-6px)}}}}
@keyframes drift{{0%,100%{{transform:translate(0,0)}}50%{{transform:translate(-3px,-6px)}}}}
@keyframes twinkle{{0%,100%{{opacity:.4;transform:scale(.8)}}50%{{opacity:1;transform:scale(1.1)}}}}
@keyframes draw{{from{{stroke-dashoffset:30}}to{{stroke-dashoffset:0}}}}
@keyframes scan{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(66px)}}}}
@keyframes lit{{0%,60%,100%{{fill:#cfdaf8}}30%{{fill:{BLUE}}}}}
@keyframes hop{{0%,100%{{transform:translateY(0)}}40%{{transform:translateY(-8px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>"""


def star(x, y, colour, delay):
    return (
        f'<g transform="translate({x} {y})"><path class="twinkle" style="animation-delay:{delay}s" fill="{colour}" '
        'd="M0-8q1.5 6.500 8 8-6.500 1.500-8 8-1.500-6.500-8-8 6.500-1.500 8-8z"/></g>'
    )


def pages():
    return (
        '<g class="drift"><rect class="o" x="22" y="34" width="26" height="32" rx="5" fill="#e9e5fd" transform="rotate(-12 35 50)"/>'
        '<path class="l" d="M29 45h12M29 53h8" transform="rotate(-12 35 50)"/></g>'
        '<g class="drift" style="animation-delay:-2s"><rect class="o" x="168" y="96" width="22" height="28" rx="5" fill="#dcfce7" transform="rotate(14 179 110)"/></g>'
    )


def eyes(mood):
    brows = '<path class="l" d="M80 63l11 3M120 63l-11 3"/>' if mood == "worried" else ""
    return (
        f'{brows}<g class="blink"><ellipse cx="86" cy="75" rx="4" ry="5.500" fill="{NAVY}"/>'
        f'<ellipse cx="114" cy="75" rx="4" ry="5.500" fill="{NAVY}"/></g>'
        '<circle cx="77" cy="86" r="5" fill="#ffb4a2" opacity=".7"/><circle cx="123" cy="86" r="5" fill="#ffb4a2" opacity=".7"/>'
    )


MOUTHS = {
    "smile": f'<path class="l" style="stroke:{NAVY}" d="M92 86q8 8 16 0"/>',
    "grin": f'<path class="o" style="stroke:{NAVY}" fill="{NAVY}" d="M90 85q10 15 20 0z"/>',
    "worried": f'<path class="l" style="stroke:{NAVY}" d="M92 92q8-6 16 0"/>',
    "think": f'<path class="l" style="stroke:{NAVY}" d="M93 90q7 3 14-2"/>',
}


def lines(lit):
    highlight = 'class="lit" ' if lit else ""
    return "".join(
        f'<rect {highlight}x="74" y="{104 + i * 11}" width="{w}" height="5" rx="2.5" '
        f'fill="#cfdaf8" style="animation-delay:{i * .3:.1f}s"/>'
        for i, w in enumerate((52, 40, 46))
    )


def badge(colour, mark):
    return f'<circle cx="144" cy="38" r="17" fill="{colour}" stroke="#fff" stroke-width="3"/>{mark}'


def arm(d, hand_x, hand_y, css=""):
    return f'<g class="{css}"><path class="l" style="stroke-width:5" d="{d}"/><circle class="o" cx="{hand_x}" cy="{hand_y}" r="6" fill="#fff"/></g>'


def character(left, right, mood="smile", mouth="smile", lit=False, extra="", body_class="bob"):
    return f"""{pages()}
<ellipse cx="100" cy="154" rx="46" ry="5" fill="{BLUE}" opacity=".1"/>
<g class="{body_class}">
{left}{right}
<path class="o" d="M62 42q0-8 8-8h46l22 22v78q0 8-8 8H70q-8 0-8-8z" fill="#fff"/>
<path class="o" d="M116 34v16q0 6 6 6h16z" fill="#dbeafe"/>
{eyes(mood)}{MOUTHS[mouth]}{lines(lit)}
{extra}
</g>
{star(54, 18, "#ffd873", 0)}{star(178, 56, "#a9e6cd", -1)}{star(34, 112, "#ffc9ae", -2)}"""


LEFT_DOWN = arm("M63 94q-20 4-22 24", 41, 120)
RIGHT_DOWN = arm("M137 94q20 4 22 24", 159, 120, "sway")
ARROW = (
    f'<g class="rise"><circle cx="144" cy="38" r="17" fill="{BLUE}" stroke="#fff" stroke-width="3"/>'
    '<path d="M144 46V31M137 37l7-7 7 7" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></g>'
)
CHECK = badge("#16a34a", '<path class="draw" d="M136 38l6 6 11-12" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')

POSES = {
    "idle": lambda: character(LEFT_DOWN, RIGHT_DOWN, extra=ARROW),
    "hover": lambda: character(LEFT_DOWN, arm("M137 90q22-2 26-26", 163, 62, "wave"), mouth="grin", extra=ARROW),
    "drag": lambda: character(
        arm("M63 88q-24-8-24-36", 39, 48), arm("M137 88q24-8 24-36", 161, 48), mouth="grin",
        extra=f'<g class="rise" style="animation-duration:.8s"><circle cx="100" cy="16" r="14" fill="{BLUE}"/>'
        '<path d="M100 23V10M94 15l6-6 6 6" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></g>',
    ),
    "selected": lambda: character(LEFT_DOWN, arm("M137 92q20-6 24-24", 161, 66), mouth="grin", extra=CHECK, body_class="hop"),
    "processing": lambda: character(
        LEFT_DOWN, arm("M137 96q18 8 22 14", 159, 112), mouth="think", lit=True,
        extra=f'<g class="scan"><rect x="56" y="52" width="88" height="5" rx="2.5" fill="{BLUE}" opacity=".55"/></g>'
        f'<circle cx="166" cy="104" r="16" fill="#dbeafe" fill-opacity=".7" stroke="{BLUE}" stroke-width="4.500"/>',
    ),
    "error": lambda: character(
        LEFT_DOWN, RIGHT_DOWN, mood="worried", mouth="worried",
        extra=badge("#dc2626", '<path d="M144 30v9M144 45v1" stroke="#fff" stroke-width="4" stroke-linecap="round"/>'),
    ),
}


def svg(pose, still=False):
    freeze = "<style>*{animation:none!important}</style>" if still else ""
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 164">'
        f"{STYLE}{POSES[pose]()}{freeze}</svg>"
    )


if __name__ == "__main__":
    ASSETS.mkdir(parents=True, exist_ok=True)
    for name in POSES:
        (ASSETS / f"{name}.svg").write_text(svg(name) + "\n", encoding="utf-8")
        print(ASSETS / f"{name}.svg")
