"""Draws the three animated account-page illustrations.

Run `python auth_art.py` after changing a drawing to rewrite assets/auth/*.svg.
All three scenes share one character, one outline weight and one palette.
A commissioned SVG with the same file name can replace any of them.
"""

from pathlib import Path

ASSETS = Path(__file__).with_name("assets") / "auth"

INK, BLUE, DEEP, SKIN, SHADE = "#1b1f4b", "#204cdb", "#2d3270", "#f6c3a4", "#e9a487"
PEACH, BUTTER, MINT, LILAC, SKY = "#ffc9ae", "#ffd873", "#a9e6cd", "#d9cffb", "#dbeafe"

STYLE = f"""<style>
.o{{stroke:{INK};stroke-width:2.2;stroke-linejoin:round;stroke-linecap:round}}
.l{{fill:none;stroke:{INK};stroke-width:2.2;stroke-linejoin:round;stroke-linecap:round}}
text{{font-family:Poppins,system-ui,sans-serif;fill:#111827;font-weight:600;font-size:11px}}
.soft{{fill:#64748b;font-weight:500;font-size:9.5px}}
.breathe{{animation:breathe 3.8s ease-in-out infinite}}
.sway{{animation:sway 5.6s ease-in-out infinite}}
.blink{{animation:blink 5s ease-in-out infinite;transform-box:fill-box;transform-origin:center}}
.type{{animation:type .62s ease-in-out infinite}}
.gesture{{animation:gesture 4.2s ease-in-out infinite;transform-box:view-box}}
.float{{animation:float 4s ease-in-out infinite}}
.say{{animation:say 7s ease-in-out infinite;transform-box:fill-box;transform-origin:bottom left}}
.voice{{animation:voice 1.3s ease-in-out infinite;transform-box:fill-box;transform-origin:center}}
.grow{{animation:grow 7s cubic-bezier(.22,1,.36,1) infinite;transform-box:fill-box;transform-origin:bottom}}
.tick{{stroke-dasharray:26;animation:tick 7s ease-in-out infinite}}
.spin{{animation:spin 6s ease-in-out infinite;transform-box:fill-box;transform-origin:center}}
.blob{{animation:blob 9s ease-in-out infinite;transform-box:fill-box;transform-origin:center}}
@keyframes breathe{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-2px)}}}}
@keyframes sway{{0%,100%{{transform:translate(0,0)}}35%{{transform:translate(1.5px,-1px)}}70%{{transform:translate(-1.5px,.5px)}}}}
@keyframes blink{{0%,45%,49%,100%{{transform:scaleY(1)}}47%{{transform:scaleY(.1)}}}}
@keyframes type{{0%,100%{{transform:translate(0,0)}}50%{{transform:translate(1px,-2.5px)}}}}
@keyframes gesture{{0%,100%{{transform:rotate(0)}}50%{{transform:rotate(-4deg)}}}}
@keyframes float{{0%,100%{{transform:translateY(-3px)}}50%{{transform:translateY(3px)}}}}
@keyframes say{{0%{{opacity:0;transform:scale(.9)}}10%,86%{{opacity:1;transform:scale(1)}}100%{{opacity:0;transform:scale(.9)}}}}
@keyframes voice{{0%,100%{{transform:scaleY(.35)}}50%{{transform:scaleY(1)}}}}
@keyframes grow{{0%{{transform:scaleY(.12)}}28%,90%{{transform:scaleY(1)}}100%{{transform:scaleY(.12)}}}}
@keyframes tick{{0%{{stroke-dashoffset:26}}12%,94%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:26}}}}
@keyframes spin{{0%,100%{{transform:rotate(-14deg) scale(.85)}}50%{{transform:rotate(18deg) scale(1.08)}}}}
@keyframes blob{{0%,100%{{transform:scale(1) rotate(0)}}50%{{transform:scale(1.025) rotate(2deg)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>"""


def shape(d, fill, extra=""):
    return f'<path class="o" d="{d}" fill="{fill}" {extra}/>'


def line(d, extra=""):
    return f'<path class="l" d="{d}" {extra}/>'


def head(x, y, tilt=0, mouth="smile"):
    """The same face in every scene: a loose bun, a side fringe and long lashes of hair."""
    mouths = {
        "smile": line("M-9 15q8 8 18-1"),
        "open": shape("M-10 13q10 19 23-2z", INK) + '<path d="M-3 22q6-5 10-2-4 5-10 2z" fill="#ff8d8d"/>',
        "calm": line("M-6 17q7 4 14-2"),
    }
    return f"""<g transform="translate({x} {y}) rotate({tilt})"><g class="sway">
{shape("M-12-30C-40-62-68-22-34-14c10 2 20-4 22-16z", INK)}
{shape("M6-37c30-4 40 22 32 44-5 15 3 27 17 29-14 12-40 8-40-17z", INK)}
{shape("M-23-8c0-18 10-29 25-29s25 12 24 31C25 15 15 33 0 34c-14 0-23-18-23-42z", SKIN)}
<ellipse class="o" cx="26" cy="3" rx="5.5" ry="8" fill="{SKIN}"/>
{shape("M-26-2c-8-30 14-45 34-42 22 3 30 20 22 40-14-3-24-12-28-25-6 14-15 24-28 27z", INK)}
<path d="M-4-38c14-3 25 4 28 14" fill="none" stroke="#5a5fa8" stroke-width="2" stroke-linecap="round"/>
{line("M-17-3q6-4 11-1M7-5q6-3 11 1")}
<g class="blink"><ellipse cx="-11" cy="5" rx="2.6" ry="3.4" fill="{INK}"/><ellipse cx="12" cy="4" rx="2.6" ry="3.4" fill="{INK}"/></g>
{line("M2 3q-1 7-5 9 3 2 6 0", 'style="stroke-width:1.7"')}
<ellipse cx="-16" cy="14" rx="5" ry="3.5" fill="#ff9a84" opacity=".6"/><ellipse cx="17" cy="13" rx="5" ry="3.5" fill="#ff9a84" opacity=".6"/>
{mouths[mouth]}
<circle class="o" cx="27" cy="14" r="3.8" fill="{BUTTER}" style="stroke-width:1.6"/>
</g></g>"""


def neck(x, y):
    return shape(f"M{x - 9} {y - 22}v26q9 10 20 0l-1-28z", SKIN) + f'<path d="M{x - 9} {y - 12}q10 9 20-1v9q-9 7-20 0z" fill="{SHADE}" opacity=".7"/>'


def star(x, y, size, colour, delay=0):
    return (
        f'<g transform="translate({x} {y}) scale({size})"><path class="o spin" style="animation-delay:{delay}s;stroke-width:1.6" '
        f'd="M0-11q2 9 11 11-9 2-11 11-2-9-11-11 9-2 11-11z" fill="{colour}"/></g>'
    )


def card(x, y, width, tilt, title, subtitle, icon, tint, delay):
    """A small tilted note with an icon."""
    return f"""<g class="float" style="animation-delay:{delay}s"><g transform="translate({x} {y}) rotate({tilt})">
<rect x="2" y="4" width="{width}" height="40" rx="13" fill="{INK}" opacity=".07"/>
<rect width="{width}" height="40" rx="13" fill="#fff" stroke="{INK}" stroke-width="1.4"/>
<circle cx="21" cy="20" r="12.5" fill="{tint}"/>
<g transform="translate(21 20)">{ICONS[icon]}</g>
<text x="40" y="18">{title}</text><text class="soft" x="40" y="31">{subtitle}</text>
</g></g>"""


ICONS = {
    "mic": f'<rect x="-3" y="-8" width="6" height="11" rx="3" fill="{INK}"/><path class="l" style="stroke-width:1.6" d="M-6-1a6 6 0 0 0 12 0M0 5v3"/>',
    "doc": '<path class="l" style="stroke-width:1.6" d="M-5-8h7l4 4v12h-11zM-2-2h5M-2 3h5"/>',
    "check": '<path class="l tick" style="stroke-width:2.4" d="M-6 0l4 5 8-9"/>',
    "up": '<path class="l" style="stroke-width:2" d="M-7 5l5-6 4 3 6-8M3-6h5v5"/>',
}


def leaves(x, y, flip=1):
    """A growing plant: a quiet nod to a growing career."""
    return f"""<g transform="translate({x} {y}) scale({flip} 1)"><g class="sway">
{line("M0 0C-2-36 6-62 20-84")}
{shape("M2-22C-24-22-32-40-30-48-8-48 4-36 2-22z", MINT)}
{shape("M6-48c22 4 36-8 38-18-20-6-36 2-38 18z", MINT)}
{shape("M14-72C-6-74-10-92-6-98 12-96 18-84 14-72z", MINT)}
{shape("M20-84c2-18 18-24 26-22-1 16-12 24-26 22z", MINT)}
</g></g>"""


def floor():
    return line("M18 354C130 351 300 357 424 353")


def practice():
    """Scene 1: sitting on a stack of blocks, answering an AI interview on a laptop."""
    voice = "".join(
        f'<rect class="voice" style="animation-delay:{i * .14:.2f}s" x="{346 + i * 9}" y="116" width="4.5" height="20" rx="2.2" fill="{BLUE}"/>'
        for i in range(6)
    )
    return f"""
<g id="backdrop"><path class="blob" d="M86 108C132 44 238 78 300 60s124 20 118 96-6 98-60 150-170 42-254 8S40 172 86 108z" fill="{LILAC}" opacity=".6"/>
<circle cx="72" cy="150" r="15" fill="{PEACH}"/>{line("M30 202q10-10 20 0t20 0", f'style="stroke:{BLUE}"')}</g>
<g id="plant">{leaves(66, 353)}</g>
<g id="blocks">{shape("M92 288q0-6 6-6h70v72H92z", "#fff")}{shape("M168 262q0-6 6-6h76q6 0 6 6v92h-88z", BUTTER)}
{line("M108 338q22-4 30-30M127 310l11-4 4 12")}</g>
<g id="floor">{floor()}</g>
<g id="back-leg">{shape("M168 250c34-2 62-6 80-4 12 2 18 12 15 24l-14 68h-22l6-58c-22 8-50 10-68 6z", DEEP)}
{shape("M224 338h24c2 8 12 6 16 12 2 4-2 6-8 6h-32c-2-6-2-12 0-18z", PEACH)}</g>
<g id="character" class="breathe">
{neck(188, 168)}
{shape("M172 162c-24 8-36 34-34 62 1 18 6 34 14 44 22 8 52 6 68-4 8-30 8-64-6-86-8-12-24-20-42-16z", BLUE)}
{shape("M174 160q12 18 32 4l-4 14q-12 10-24-4z", "#fff")}
{head(188, 124, -4)}
</g>
<g id="front-leg">{shape("M146 244c24-12 62-22 108-26 28-2 46 4 52 18 8 20 20 62 32 94l-24 8c-14-28-28-58-36-72-36 8-86 18-118 14-18-2-26-24-14-36z", INK)}
{shape("M312 330l24-8c4 6 18 8 28 16 6 6 4 12-4 12h-40c-8-4-10-12-8-20z", PEACH)}{line("M318 344h40")}</g>
<g id="laptop">{shape("M214 214l66-6 10 10-68 8z", "#fff")}{shape("M276 209l26-58q3-7 10-4l8 3-30 68z", SKY)}
<circle cx="300" cy="180" r="3.5" fill="{BLUE}"/></g>
<g id="arm" class="type">{shape("M170 176c-18 10-28 36-26 54 2 14 14 20 28 16l54-18-6-18-40 6c0-12 4-22 12-30z", BLUE)}
{shape("M219 212c8-4 18-6 28-4 6 1 6 6 0 7l-6 1c8 0 10 6 3 8l-18 6z", SKIN)}</g>
<g id="interview" class="float" style="animation-delay:-2s"><g transform="rotate(4 348 106)">
<rect class="o" x="290" y="66" width="118" height="86" rx="14" fill="#fff"/>
<circle cx="303" cy="79" r="3" fill="{PEACH}"/><circle cx="313" cy="79" r="3" fill="{BUTTER}"/><circle cx="323" cy="79" r="3" fill="{MINT}"/>
<circle class="o" cx="318" cy="116" r="18" fill="{MINT}"/>{line("M311 120q7 7 14 0")}<circle cx="312" cy="112" r="2" fill="{INK}"/><circle cx="324" cy="112" r="2" fill="{INK}"/>
{voice}</g></g>
<g id="bubble" class="say">{shape("M232 62c0-9 7-14 15-14h22c9 0 15 6 15 14s-7 14-16 14h-18l-14 11 4-13c-5-2-8-6-8-12z", "#fff")}
<circle cx="247" cy="62" r="2.8" fill="{BLUE}"/><circle cx="258" cy="62" r="2.8" fill="{BLUE}"/><circle cx="269" cy="62" r="2.8" fill="{BLUE}"/></g>
<g id="cards">{card(8, 62, 152, -5, "AI mock interview", "Voice or text", "mic", SKY, 0)}
{card(284, 244, 150, 5, "Your questions", "From your resume", "doc", PEACH, -1.6)}</g>
{star(206, 34, .9, BUTTER)}{star(402, 44, .7, MINT, -2)}{star(40, 262, .8, LILAC, -4)}
"""


def feedback():
    """Scene 2: standing beside the scorecard, pointing at a result."""
    bars = "".join(
        f'<rect class="o grow" style="animation-delay:{i * .22:.2f}s;stroke-width:1.8" x="{x}" y="{190 - h}" width="24" height="{h}" rx="8" fill="{c}"/>'
        f'<text class="soft" x="{x + 6}" y="206">Q{i + 1}</text>'
        for i, (x, h, c) in enumerate(((262, 38, BUTTER), (298, 54, MINT), (334, 72, BLUE)))
    )
    rows = "".join(
        f'<circle cx="270" cy="{y}" r="9" fill="{MINT}"/>'
        f'<path class="l tick" style="stroke-width:2.2;animation-delay:{i * .55:.2f}s" d="M265.5 {y}l3.5 4 6-7"/>'
        f'<rect x="286" y="{y - 3}" width="{w}" height="6" rx="3" fill="#cdd6ea"/>'
        for i, (y, w) in enumerate(((232, 86), (258, 62), (284, 76)))
    )
    return f"""
<g id="backdrop"><path class="blob" d="M58 122C96 52 190 80 262 48s158 26 152 112 8 114-60 164-178 32-246-2S22 188 58 122z" fill="{SKY}" opacity=".85"/>
<circle cx="62" cy="98" r="14" fill="{PEACH}"/></g>
<g id="scorecard" class="float" style="animation-delay:-1s"><g transform="rotate(3 316 190)">
<rect x="252" y="76" width="142" height="244" rx="20" fill="{INK}" opacity=".07"/>
<rect class="o" x="246" y="68" width="142" height="244" rx="20" fill="#fff"/>
<text x="262" y="96">Your scorecard</text><text class="soft" x="262" y="110">Score for each answer</text>
{bars}{rows}</g></g>
<g id="plant"><g transform="translate(406 354) scale(.8)">{leaves(0, 0, -1)}</g></g>
<g id="floor">{floor()}</g>
<g id="legs">{shape("M100 238c-4 34-12 72-18 106h26l26-72 14 72h26c-2-38-6-76-16-108z", INK)}
{shape("M84 340h24c0 8 2 14 0 16H68c-2-8 6-12 16-16zM148 340h25c10 4 20 8 18 16h-42c-3-4-3-10-1-16z", PEACH)}</g>
<g id="character" class="breathe">
{neck(130, 150)}
{shape("M110 146c-18 8-24 30-22 54 1 18 4 34 6 46 20 8 46 8 66 0 2-26 8-52 0-74-6-18-24-30-50-26z", BLUE)}
{shape("M116 142q12 18 32 3l-4 15q-12 9-24-4z", "#fff")}
{head(130, 106, 5, "calm")}
<g id="resting-arm">{shape("M104 156c-18 12-26 36-28 64l-2 26 18 2 8-30c4-14 10-24 18-30z", BLUE)}
{shape("M74 244c-3 8-2 18 4 22 4 2 7-1 5-5 6 5 11 1 9-5v-11z", SKIN)}</g>
<g id="pointing-arm" class="gesture" style="transform-origin:154px 166px">
{shape("M150 154c16 6 24 22 38 30l30-28 14 14-34 40c-8 8-18 6-28-2l-22-24z", BLUE)}
{shape("M219 158l12-12c4-3 8-5 20-9 6-1 7 5 1 7l-10 5c6 4 4 9-1 12l-12 8z", SKIN)}</g>
</g>
<g id="cards">{card(6, 20, 152, -6, "Instant feedback", "After you practise", "check", MINT, -2.4)}
{card(164, 306, 138, 4, "Next project", "An idea to build", "up", BUTTER, -.8)}</g>
{star(206, 70, .9, BUTTER)}{star(46, 196, .8, LILAC, -3)}{star(418, 40, .7, PEACH, -1.5)}
"""


def standing_legs():
    """Two planted legs with proper shoes, shared by the standing poses."""
    return (
        shape("M186 244c-4 34-12 68-18 102h26l22-70 18 70h26c-4-36-8-72-18-102z", INK)
        + shape("M168 342h26c1 5 2 8 1 12h-40c-3-8 4-11 13-12z", PEACH)
        + shape("M234 342h26c9 1 17 4 14 12h-40c-1-4-1-7 0-12z", PEACH)
    )


def confidence():
    """Scene 3: standing tall, lifting a trophy."""
    confetti = "".join(
        f'<g transform="translate({x} {y}) rotate({r})"><rect class="float" style="animation-delay:{-i * .55:.2f}s" width="8" height="15" rx="4" fill="{c}"/></g>'
        for i, (x, y, r, c) in enumerate((
            (70, 112, 30, PEACH), (112, 52, -28, BLUE), (322, 42, 35, BUTTER), (390, 140, -42, MINT),
            (48, 262, -20, BUTTER), (372, 262, 28, PEACH), (146, 26, 20, MINT),
        ))
    )
    trophy = (
        shape("M-17-22h34v11c0 13-8 21-17 21s-17-8-17-21zM-4 10h8v14h-8zM-13 24h26v8h-26z", BUTTER)
        + line("M-17-17h-8c0 11 6 16 13 17M17-17h8c0 11-6 16-13 17")
    )
    return f"""
<g id="backdrop"><path class="blob" d="M220 44c92 0 160 62 156 146s-62 134-154 134S62 276 62 190 128 44 220 44z" fill="{PEACH}" opacity=".5"/>
<circle cx="220" cy="186" r="98" fill="#fff" opacity=".55"/></g>
<g id="confetti">{confetti}</g>
<g id="floor">{floor()}</g>
<g id="plant">{leaves(66, 354)}</g>
<g id="legs">{standing_legs()}</g>
<g id="character" class="breathe">
{neck(212, 150)}
{shape("M192 146c-20 8-26 30-24 56 1 18 2 34 12 48 20 8 46 8 66-2 4-26 8-50 0-74-6-18-22-30-54-28z", BLUE)}
{shape("M196 142q14 18 34 2l-3 15q-13 9-26-4z", "#fff")}
{head(212, 108, -5, "open")}
<g id="hip-arm">{shape("M190 154c-22 10-40 30-48 46-3 7 0 12 6 16l34 18 9-15-26-17c8-10 20-18 32-22z", BLUE)}
{shape("M180 220c8-2 15 3 16 10 1 6-5 11-10 8l-13-8z", SKIN)}</g>
<g id="trophy-arm" class="gesture" style="transform-origin:240px 162px">
{shape("M232 150c18 2 32-6 42-20l16-36 20 9-17 40c-12 22-34 33-58 28z", BLUE)}
<g transform="translate(305 60) rotate(8)">{trophy}</g>
{shape("M290 96c-3-9 1-17 8-20l15 5c3 8 0 16-5 22z", SKIN)}{line("M298 82l13 4M296 89l13 4")}</g>
</g>
<g id="cards">{card(6, 164, 142, -5, "Walk in ready", "Confidence grows", "up", BUTTER, -1.2)}
{card(286, 192, 148, 6, "Practice done", "3 of 3 answered", "check", MINT, -3.1)}</g>
{star(86, 66, 1.2, BUTTER)}{star(262, 30, .8, MINT, -1)}{star(402, 74, .9, SKY, -2)}{star(354, 322, .8, LILAC, -4)}
"""


SCENES = {
    "practice": (practice, "A young professional on a stack of blocks, answering an AI mock interview on a laptop"),
    "feedback": (feedback, "The same person pointing at a scorecard with a score for each answer"),
    "confidence": (confidence, "The same person lifting a trophy after finishing a practice interview"),
}


def svg(name):
    drawing, description = SCENES[name]
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 370" role="img" '
        f'aria-label="{description}">{STYLE}{drawing()}</svg>\n'
    )


if __name__ == "__main__":
    ASSETS.mkdir(parents=True, exist_ok=True)
    for name in SCENES:
        (ASSETS / f"{name}.svg").write_text(svg(name), encoding="utf-8")
        print(ASSETS / f"{name}.svg")
