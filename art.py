"""Small animated illustrations for the landing page, drawn as SVG."""

import base64

# Shared colours and motion. Animations stop for people who ask for less movement.
STYLE = """<style>
.blue{fill:#1d4ed8}.tint{fill:#e8effc}.sky{fill:#60a5fa}.skin{fill:#c98f6b}.ink{fill:#0f172a}
.paper{fill:#fff;stroke:#d5dce6;stroke-width:2}.rule{stroke:#d5dce6;stroke-width:5;stroke-linecap:round}
.pop{animation:pop 6s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
.bar{animation:bar 4s ease-in-out infinite;transform-box:fill-box;transform-origin:bottom}
.wave{animation:wave 1.2s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
.nod{animation:nod 4s ease-in-out infinite}
.scan{animation:scan 3s ease-in-out infinite}
.draw{stroke-dasharray:60;animation:draw 4s ease-in-out infinite}
.enter{animation:enter .6s ease-out both}
.float{animation:float 3s ease-in-out infinite}
.swing{animation:swing 2.4s ease-in-out infinite;transform-box:fill-box;transform-origin:50% 100%}
.blink{animation:blink 1.6s steps(1) infinite}
.line{fill:none;stroke:#0f172a;stroke-width:6;stroke-linecap:round;stroke-linejoin:round}
@keyframes enter{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
@keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-10px)}}
@keyframes swing{0%,100%{transform:rotate(-12deg)}50%{transform:rotate(14deg)}}
@keyframes blink{50%{opacity:.15}}
@keyframes pop{0%,8%{opacity:0;transform:scale(.9)}16%,90%{opacity:1;transform:scale(1)}100%{opacity:0}}
@keyframes bar{0%{transform:scaleY(.1)}40%,90%{transform:scaleY(1)}100%{transform:scaleY(.1)}}
@keyframes wave{0%,100%{transform:scaleY(.35)}50%{transform:scaleY(1)}}
@keyframes nod{0%,100%{transform:translateY(0)}50%{transform:translateY(4px)}}
@keyframes scan{0%,100%{transform:translateY(0)}50%{transform:translateY(52px)}}
@keyframes draw{0%{stroke-dashoffset:60}35%,100%{stroke-dashoffset:0}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
</style>"""

# --- Line-art figures ---------------------------------------------------------
INK = 'stroke="#0f172a" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"'
GROUND = '<path class="line" style="stroke-width:2.5" d="M0 290h300"/>'
HAIR = {
    "short": "M-19-2c0-30 40-30 39-4-14 1-24-4-28-11-2 7-6 12-11 15z",
    "bun": "M-19 0c0-30 40-30 39-4-14 1-24-4-28-11-2 7-6 12-11 15zM-16-18c-14-12 2-26 12-12z",
    "tail": "M-19 0c0-30 40-30 39-4-14 1-24-4-28-11-2 7-6 12-11 15zM-17-12c-26 0-20 28-30 36 20 4 30-10 30-24z",
}


def head(x, y, hair):
    # A round face with one of three hairstyles.
    return (
        f'<circle cx="{x}" cy="{y}" r="19" fill="#fff" {INK}/>'
        f'<path class="ink" transform="translate({x} {y})" d="{HAIR[hair]}"/>'
    )


def limb(d, width=8):
    return f'<path class="line" style="stroke-width:{width}" d="{d}"/>'


def standing(x, hair, top, arms):
    # A person standing on the ground line, with the given arm strokes.
    return (
        f'<path fill="#fff" {INK} d="M{x-20} 188h40l6 96h-16l-10-70-10 70h-16z"/>'
        f'<path class="ink" d="M{x-22} 284h18v6h-26c0-4 4-6 8-6zM{x+4} 284h18c4 0 8 2 8 6h-26z"/>'
        f'<g class="nod"><path class="{top}" d="M{x-22} 192c-2-44 6-68 22-68s24 24 22 68z"/>'
        f"{head(x, 103, hair)}{''.join(limb(arm) for arm in arms)}</g>"
    )


def block(x, y, width, height, fill="#fff", extra=""):
    return f'<rect {extra} x="{x}" y="{y}" width="{width}" height="{height}" fill="{fill}" {INK}/>'


def sparks(x, y):
    return f'<path class="line blink" style="stroke:#1d4ed8;stroke-width:3" d="M{x-18} {y+8}l-9-8M{x} {y}v-13M{x+18} {y+8}l9-8"/>'


# Home page: two people talking across a table.
SCENE = f"""
<path class="line" style="stroke-width:2.5" d="M20 360h480"/>
{block(62, 292, 62, 68, "#bfdbfe")}{block(396, 292, 62, 68, "#bfdbfe")}
<g class="nod">
  <path class="blue" d="M80 292c-8-56 4-92 34-92s36 34 30 92z"/>{head(114, 178, "bun")}
  {limb("M128 224l32 36 32-8", 9)}
</g>
<g class="nod" style="animation-delay:-2s">
  <path class="ink" d="M440 292c8-56-4-92-34-92s-36 34-30 92z"/>{head(406, 178, "short")}
  {limb("M392 224l-32 36-30-8", 9)}
</g>
<path fill="#fff" {INK} d="M150 258h220v14H150z"/>
{limb("M176 272v86M344 272v86", 6)}
<path fill="#fff" {INK} d="M234 258l8-38h52l-8 38z"/>
<g class="pop">
  <path fill="#fff" {INK} d="M70 40h170a14 14 0 0 1 14 14v52a14 14 0 0 1-14 14h-82l-30 28 6-28H70a14 14 0 0 1-14-14V54a14 14 0 0 1 14-14z"/>
  <path class="rule" d="M80 68h150M80 92h104"/>
</g>
<g class="pop" style="animation-delay:2s">
  <path fill="#bfdbfe" {INK} d="M300 70h132a14 14 0 0 1 14 14v42a14 14 0 0 1-14 14h-38l6 24-30-24h-70a14 14 0 0 1-14-14V84a14 14 0 0 1 14-14z"/>
  <g class="blue">
    <rect class="wave" x="316" y="88" width="9" height="34" rx="4"/><rect class="wave" style="animation-delay:.2s" x="338" y="88" width="9" height="34" rx="4"/>
    <rect class="wave" style="animation-delay:.4s" x="360" y="88" width="9" height="34" rx="4"/><rect class="wave" style="animation-delay:.6s" x="382" y="88" width="9" height="34" rx="4"/>
    <rect class="wave" style="animation-delay:.8s" x="404" y="88" width="9" height="34" rx="4"/>
  </g>
</g>
"""

# A resume being read.
RESUME = """
<rect class="paper" x="22" y="8" width="52" height="80" rx="5"/>
<circle class="blue" cx="36" cy="24" r="6"/>
<path class="rule" d="M48 24h16M32 42h32M32 54h32M32 66h22"/>
<g class="scan"><rect class="sky" x="14" y="18" width="68" height="4" rx="2"/></g>
"""

# A microphone picking up speech.
VOICE = """
<circle class="tint" cx="48" cy="48" r="44"/>
<rect class="blue" x="39" y="20" width="18" height="36" rx="9"/>
<path fill="none" stroke="#0f172a" stroke-width="4" stroke-linecap="round" d="M31 46a17 17 0 0 0 34 0M48 64v12M38 76h20"/>
<g class="sky">
  <rect class="wave" x="12" y="34" width="5" height="28" rx="2"/>
  <rect class="wave" style="animation-delay:.3s" x="22" y="40" width="5" height="16" rx="2"/>
  <rect class="wave" style="animation-delay:.3s" x="69" y="40" width="5" height="16" rx="2"/>
  <rect class="wave" x="79" y="34" width="5" height="28" rx="2"/>
</g>
"""

# A scorecard filling in.
SCORE = """
<rect class="paper" x="10" y="10" width="76" height="76" rx="6"/>
<rect class="bar blue" x="22" y="50" width="12" height="26" rx="2"/>
<rect class="bar blue" style="animation-delay:.3s" x="42" y="38" width="12" height="38" rx="2"/>
<rect class="bar sky" style="animation-delay:.6s" x="62" y="26" width="12" height="50" rx="2"/>
<path class="draw" fill="none" stroke="#1d4ed8" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" d="M22 28l8 8 16-17"/>
"""

# Account screens, left side: someone practising on a laptop, sitting on a stack of blocks.
LEARNER = """
<path class="line" style="stroke-width:2.5" d="M0 296h300"/>
<rect x="52" y="226" width="66" height="70" fill="#fff" stroke="#0f172a" stroke-width="2.5"/>
<rect x="118" y="208" width="66" height="88" fill="#bfdbfe" stroke="#0f172a" stroke-width="2.5"/>
<path class="line draw" style="stroke-width:2.5" d="M70 280c14-4 24-14 28-30m-12 6 12-8 4 14"/>
<g class="nod">
  <path class="ink" d="M104 96c-22-2-30 12-24 22-10 6-2 18 8 14 8-2 12-10 16-16z"/>
  <circle cx="124" cy="116" r="19" fill="#fff" stroke="#0f172a" stroke-width="2.5"/>
  <path class="ink" d="M105 114c0-28 40-28 39-4-14 1-24-4-28-11-2 7-6 12-11 15z"/>
  <path class="ink" d="M104 140c22-12 44-2 46 16l-6 40h-48c-4-24-2-44 8-56z"/>
  <path class="line" style="stroke-width:7" d="M136 160l18 22 24-6"/>
</g>
<path fill="#fff" stroke="#0f172a" stroke-width="2.5" stroke-linejoin="round" d="M98 196h74c14 0 20 10 22 24l12 62h-18l-18-58c-30 4-60 0-74-6-10-6-8-22 2-22z"/>
<path class="ink" d="M186 282h24c8 0 14 6 14 12h-38z"/>
<path class="line blue" style="stroke:#1d4ed8;stroke-width:6" d="M158 182h34l16-40"/>
<path class="line blink" style="stroke-width:3" d="M92 70l8 14M118 62v16M146 70l-10 14"/>
"""

# Account screens, right side: progress, bar by bar.
PROGRESS = """
<path class="line" style="stroke-width:2.5" d="M0 296h300"/>
<rect class="bar" x="70" y="176" width="78" height="120" fill="#fff" stroke="#0f172a" stroke-width="2.5"/>
<rect class="bar" style="animation-delay:.4s" x="148" y="126" width="78" height="170" fill="#bfdbfe" stroke="#0f172a" stroke-width="2.5"/>
<g class="float">
  <path fill="#fff" stroke="#0f172a" stroke-width="2.5" stroke-linecap="round" d="M196 92c-4-18 18-28 30-16 6-22 42-18 40 6 18-2 24 24 4 28h-62c-16 0-22-14-12-18z"/>
</g>
<path class="line blink" style="stroke:#1d4ed8;stroke-width:3" d="M84 140l-12-10M110 128v-18M136 140l12-10"/>
"""

# Name: saying hello.
WAVE = f"""{GROUND}
{block(206, 236, 56, 54, "#bfdbfe")}{block(38, 258, 48, 32)}
{standing(140, "tail", "blue", ["M124 142l-18 34 6 20", "M156 142l30 8"])}
<g class="swing">{limb("M186 150l16-38")}<circle cx="204" cy="104" r="10" fill="#fff" {INK}/></g>
{sparks(226, 88)}
"""

# Role: pointing at the target.
TARGET = f"""{GROUND}
{limb("M214 200l-22 90M214 200l22 90", 4)}
<circle cx="214" cy="140" r="64" fill="#fff" {INK}/><circle cx="214" cy="140" r="42" fill="#bfdbfe" {INK}/>
<circle cx="214" cy="140" r="21" fill="#fff" {INK}/><circle class="blue pop" cx="214" cy="140" r="8"/>
{standing(74, "short", "ink", ["M58 142l-16 40", "M90 140l36 4 28-6"])}
{sparks(74, 62)}
"""

# Resume: holding it up.
UPLOAD = f"""{GROUND}
{block(214, 214, 60, 76, "#bfdbfe")}
{standing(100, "bun", "blue", ["M116 142l26 22 30-12", "M84 142l24 42 62 4"])}
<g class="float">
  <rect x="160" y="82" width="74" height="100" rx="6" fill="#fff" {INK}/>
  <circle class="blue" cx="180" cy="104" r="9"/><path class="rule" d="M196 104h24M174 128h46M174 144h46M174 160h30"/>
</g>
{sparks(197, 62)}
"""

# Mode: weighing a microphone against a keyboard.
CHOICE = f"""{GROUND}
{standing(150, "short", "blue", ["M134 142l-30 28-30-8", "M166 142l30 28 30-8"])}
<g class="float">
  <circle cx="62" cy="122" r="36" fill="#fff" {INK}/><rect class="blue" x="53" y="100" width="18" height="30" rx="9"/>
  {limb("M46 120a16 16 0 0 0 32 0M62 136v10", 4)}
</g>
<g class="float" style="animation-delay:-1.5s">
  <circle cx="238" cy="122" r="36" fill="#bfdbfe" {INK}/><rect class="ink" x="215" y="108" width="46" height="28" rx="5"/>
  <path class="line" style="stroke:#fff;stroke-width:3.5" d="M223 117h1m9 0h1m9 0h1m9 0h1M227 127h22"/>
</g>
"""

# Video: sitting in front of a camera on a tripod.
WEBCAM = f"""{GROUND}
{block(40, 232, 62, 58, "#bfdbfe")}
<g class="nod">
  <path class="blue" d="M54 232c-8-52 2-86 28-86s34 32 26 86z"/>{head(86, 124, "tail")}{limb("M96 170l20 36 28-10")}
</g>
<path fill="#fff" {INK} d="M76 220h60c14 0 20 12 20 24v46h-18v-40H76z"/>
{limb("M236 168l-24 122M236 168l24 122M236 168v122", 4)}
<rect x="204" y="116" width="62" height="48" rx="10" fill="#fff" {INK}/><path class="ink" d="M204 128l-22-12v48l22-12z"/>
<circle cx="236" cy="140" r="12" fill="#bfdbfe" {INK}/><circle class="blue blink" cx="256" cy="100" r="8"/>
"""

# Text mode: typing at a desk.
TYPING = f"""{GROUND}
{block(34, 232, 56, 58)}
<g class="nod">
  <path class="ink" d="M46 232c-8-52 2-86 28-86s34 32 26 86z"/>{head(80, 124, "bun")}{limb("M90 170l34 30 40-8")}
</g>
<path fill="#bfdbfe" {INK} d="M118 204h154v12H118z"/>{limb("M134 216v74M254 216v74", 5)}
<path fill="#fff" {INK} d="M150 204h48v-7h-48zM196 200l22-62h46l-22 62z"/>
<rect class="bar blue" x="224" y="158" width="26" height="5" rx="2"/><rect class="bar blue" style="animation-delay:.4s" x="219" y="172" width="22" height="5" rx="2"/>
{sparks(232, 112)}
"""

# Scoring: going through the pages with a magnifying glass.
SEARCH = f"""{GROUND}
<rect x="170" y="84" width="104" height="146" rx="6" fill="#fff" {INK}/>
<path class="rule" d="M188 112h68M188 134h68M188 156h46M188 178h68M188 200h38"/>
{limb("M222 230v60", 4)}
{standing(86, "tail", "blue", ["M70 142l-14 42", "M102 142l30 24 22-12"])}
<g class="scan"><g transform="translate(0 -20)">
  <circle cx="198" cy="140" r="30" fill="#bfdbfe" fill-opacity=".55" stroke="#1d4ed8" stroke-width="7"/>
  {limb("M176 162l-22 16", 9)}
</g></g>
"""

# Results: lifting a trophy on the top step.
TROPHY = f"""{GROUND}
{block(46, 252, 70, 38)}{block(116, 232, 70, 58, "#bfdbfe")}{block(186, 266, 70, 24)}
<g transform="translate(36 40) scale(.77)">{standing(150, "short", "blue", ["M134 142l-30 30 4 26", "M166 142l36-30 4-38"])}</g>
<g class="float">
  <path fill="#bfdbfe" {INK} d="M174 62h44v18c0 14-10 24-22 24s-22-10-22-24zM190 104h12v12h-12zM182 116h28v7h-28z"/>
  {limb("M174 68h-9c0 14 7 20 15 21M218 68h9c0 14-7 20-15 21", 3)}
</g>
{sparks(196, 46)}
"""


def image(drawing, width, height, description, css_class):
    # Wrap a drawing as an <img>, so its animation styles stay inside the picture.
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">'
        f'{STYLE}<g class="enter">{drawing}</g></svg>'
    )
    data = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return f'<img class="{css_class}" src="data:image/svg+xml;base64,{data}" alt="{description}">'
