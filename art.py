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

# An interviewer and a candidate talking across a desk.
SCENE = """
<circle class="tint" cx="260" cy="200" r="170"/>
<g class="nod">
  <circle class="skin" cx="120" cy="190" r="34"/>
  <path class="ink" d="M86 188c-4-52 70-54 69-4-18-4-34-12-42-24-6 14-16 24-27 28z"/>
</g>
<path class="blue" d="M62 318c0-60 26-86 58-86s58 26 58 86z"/>
<g class="nod" style="animation-delay:-2s">
  <circle class="skin" cx="400" cy="190" r="34"/>
  <path class="ink" d="M366 186c-6-48 74-56 70 6l-8 26-6-34c-22 2-40-6-48-16z"/>
</g>
<path class="sky" d="M342 318c0-60 26-86 58-86s58 26 58 86z"/>
<rect class="ink" x="30" y="314" width="460" height="12" rx="6"/>
<path class="ink" d="M64 326h12v54H64zM444 326h12v54h-12z"/>
<path class="paper" d="M222 314l10-44h76l10 44z"/>
<circle class="tint" cx="270" cy="292" r="8"/>
<g class="pop">
  <path class="paper" d="M60 46h210a12 12 0 0 1 12 12v58a12 12 0 0 1-12 12H140l-26 24 4-24H60a12 12 0 0 1-12-12V58a12 12 0 0 1 12-12z"/>
  <path class="rule" d="M72 74h180M72 100h128"/>
</g>
<g class="pop" style="animation-delay:2s">
  <path class="paper" d="M308 72h148a12 12 0 0 1 12 12v48a12 12 0 0 1-12 12h-48l8 22-34-22h-74a12 12 0 0 1-12-12V84a12 12 0 0 1 12-12z"/>
  <g class="blue">
    <rect class="wave" x="326" y="90" width="9" height="36" rx="4"/>
    <rect class="wave" style="animation-delay:.2s" x="346" y="90" width="9" height="36" rx="4"/>
    <rect class="wave" style="animation-delay:.4s" x="366" y="90" width="9" height="36" rx="4"/>
    <rect class="wave" style="animation-delay:.6s" x="386" y="90" width="9" height="36" rx="4"/>
    <rect class="wave" style="animation-delay:.8s" x="406" y="90" width="9" height="36" rx="4"/>
    <rect class="wave" style="animation-delay:1s" x="426" y="90" width="9" height="36" rx="4"/>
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

# Name: a waving hand.
WAVE = """
<circle class="tint" cx="100" cy="100" r="92"/>
<g class="swing">
  <path class="skin" d="M76 150c-16-18-30-42-22-48 7-5 15 8 24 18V62c0-11 15-11 15 0v34V48c0-11 15-11 15 0v48-40c0-11 15-11 15 0v44-26c0-11 15-11 15 0v48c0 24-16 40-36 40-12 0-20-5-26-12z"/>
  <rect class="blue" x="78" y="158" width="52" height="22" rx="5"/>
</g>
<g class="blink"><path class="line" style="stroke:#60a5fa" d="M38 58 26 46M52 44l-4-16M164 62l12-10"/></g>
"""

# Role: a briefcase and the target it is aimed at.
TARGET = """
<circle class="tint" cx="100" cy="100" r="92"/>
<circle class="paper" cx="100" cy="92" r="56"/>
<circle class="blue" cx="100" cy="92" r="36"/>
<circle class="paper" cx="100" cy="92" r="18"/>
<circle class="sky pop" cx="100" cy="92" r="8"/>
<g class="float">
  <path class="line" d="M124 134v-8h24v8"/>
  <rect class="ink" x="108" y="134" width="56" height="38" rx="7"/>
  <rect class="sky" x="130" y="148" width="12" height="8" rx="2"/>
</g>
"""

# Resume: a file rising into a tray.
UPLOAD = """
<circle class="tint" cx="100" cy="100" r="92"/>
<g class="float">
  <path class="paper" d="M70 40h42l22 22v66H70z"/>
  <path class="rule" d="M82 76h38M82 92h38M82 108h24"/>
  <path class="blue" d="M112 40l22 22h-22z"/>
</g>
<path class="line" style="stroke:#1d4ed8;stroke-width:10" d="M48 128v32h104v-32"/>
<path class="line draw" style="stroke:#60a5fa" d="M100 156v-26m-12 12 12-12 12 12"/>
"""

# Choosing a mode: speak or type.
CHOICE = """
<circle class="tint" cx="100" cy="100" r="92"/>
<g class="float">
  <circle class="paper" cx="60" cy="88" r="34"/>
  <rect class="blue" x="52" y="66" width="16" height="30" rx="8"/>
  <path class="line" d="M46 88a14 14 0 0 0 28 0M60 104v8"/>
</g>
<g class="float" style="animation-delay:-1.5s">
  <circle class="paper" cx="140" cy="116" r="34"/>
  <rect class="ink" x="118" y="104" width="44" height="26" rx="5"/>
  <path class="line" style="stroke:#fff;stroke-width:4" d="M126 112h2m8 0h2m8 0h2m8 0h2M130 122h20"/>
</g>
"""

# Video: a webcam that is recording.
WEBCAM = """
<circle class="tint" cx="100" cy="100" r="92"/>
<circle class="paper" cx="100" cy="86" r="52"/>
<circle class="ink" cx="100" cy="86" r="34"/>
<circle class="blue" cx="100" cy="86" r="18"/>
<circle class="paper nod" cx="108" cy="78" r="6"/>
<circle class="sky blink" cx="136" cy="52" r="8"/>
<path class="ink" d="M88 138h24l8 24H80z"/>
<rect class="ink" x="60" y="160" width="80" height="8" rx="4"/>
"""

# Text mode: typing on a laptop.
TYPING = """
<circle class="tint" cx="100" cy="100" r="92"/>
<rect class="ink" x="44" y="50" width="112" height="82" rx="8"/>
<rect class="paper" x="52" y="58" width="96" height="66" rx="3"/>
<rect class="bar blue" x="62" y="70" width="64" height="7" rx="3"/>
<rect class="bar blue" style="animation-delay:.4s" x="62" y="86" width="76" height="7" rx="3"/>
<rect class="bar sky" style="animation-delay:.8s" x="62" y="102" width="40" height="7" rx="3"/>
<rect class="blink ink" x="108" y="98" width="4" height="15"/>
<path class="ink" d="M28 136h144l-10 18H38z"/>
"""

# Scoring: a magnifying glass reading a page.
SEARCH = """
<circle class="tint" cx="100" cy="100" r="92"/>
<rect class="paper" x="48" y="38" width="86" height="120" rx="8"/>
<path class="rule" d="M62 62h56M62 80h56M62 98h40M62 116h56M62 134h30"/>
<g class="scan"><g transform="translate(0,-24)">
  <circle cx="118" cy="100" r="28" fill="#e8effc" fill-opacity=".7" stroke="#1d4ed8" stroke-width="9"/>
  <path class="line" style="stroke-width:12" d="m140 122 24 24"/>
</g></g>
"""

# Results: a trophy.
TROPHY = """
<circle class="tint" cx="100" cy="100" r="92"/>
<g class="float">
  <path class="line" style="stroke:#60a5fa;stroke-width:8" d="M66 60H46c0 26 12 36 28 38M134 60h20c0 26-12 36-28 38"/>
  <path class="sky" d="M64 46h72v34c0 24-16 40-36 40S64 104 64 80z"/>
  <path class="line draw" style="stroke:#fff" d="m84 80 12 12 22-24"/>
</g>
<path class="ink" d="M92 124h16v22H92zM70 146h60v14H70z"/>
<g class="blink"><circle class="blue" cx="44" cy="38" r="6"/><circle class="blue" cx="162" cy="34" r="4"/></g>
"""


def image(drawing, width, height, description, css_class):
    # Wrap a drawing as an <img>, so its animation styles stay inside the picture.
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">'
        f'{STYLE}<g class="enter">{drawing}</g></svg>'
    )
    data = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return f'<img class="{css_class}" src="data:image/svg+xml;base64,{data}" alt="{description}">'
