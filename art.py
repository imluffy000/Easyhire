"""Small animated illustrations for the landing page, drawn as SVG."""

import base64

# Shared colours and motion. Animations stop for people who ask for less movement.
STYLE = """<style>
.pine{fill:#1f5c4a}.tint{fill:#e6efea}.clay{fill:#9a4a22}.skin{fill:#c98f6b}.ink{fill:#1f2724}
.paper{fill:#fff;stroke:#dcd7cc;stroke-width:2}.rule{stroke:#dcd7cc;stroke-width:5;stroke-linecap:round}
.pop{animation:pop 6s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
.bar{animation:bar 4s ease-in-out infinite;transform-box:fill-box;transform-origin:bottom}
.wave{animation:wave 1.2s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
.nod{animation:nod 4s ease-in-out infinite}
.scan{animation:scan 3s ease-in-out infinite}
.draw{stroke-dasharray:60;animation:draw 4s ease-in-out infinite}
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
<path class="pine" d="M62 318c0-60 26-86 58-86s58 26 58 86z"/>
<g class="nod" style="animation-delay:-2s">
  <circle class="skin" cx="400" cy="190" r="34"/>
  <path class="ink" d="M366 186c-6-48 74-56 70 6l-8 26-6-34c-22 2-40-6-48-16z"/>
</g>
<path class="clay" d="M342 318c0-60 26-86 58-86s58 26 58 86z"/>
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
  <g class="pine">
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
<circle class="pine" cx="36" cy="24" r="6"/>
<path class="rule" d="M48 24h16M32 42h32M32 54h32M32 66h22"/>
<g class="scan"><rect class="clay" x="14" y="18" width="68" height="4" rx="2"/></g>
"""

# A microphone picking up speech.
VOICE = """
<circle class="tint" cx="48" cy="48" r="44"/>
<rect class="pine" x="39" y="20" width="18" height="36" rx="9"/>
<path fill="none" stroke="#1f2724" stroke-width="4" stroke-linecap="round" d="M31 46a17 17 0 0 0 34 0M48 64v12M38 76h20"/>
<g class="clay">
  <rect class="wave" x="12" y="34" width="5" height="28" rx="2"/>
  <rect class="wave" style="animation-delay:.3s" x="22" y="40" width="5" height="16" rx="2"/>
  <rect class="wave" style="animation-delay:.3s" x="69" y="40" width="5" height="16" rx="2"/>
  <rect class="wave" x="79" y="34" width="5" height="28" rx="2"/>
</g>
"""

# A scorecard filling in.
SCORE = """
<rect class="paper" x="10" y="10" width="76" height="76" rx="6"/>
<rect class="bar pine" x="22" y="50" width="12" height="26" rx="2"/>
<rect class="bar pine" style="animation-delay:.3s" x="42" y="38" width="12" height="38" rx="2"/>
<rect class="bar clay" style="animation-delay:.6s" x="62" y="26" width="12" height="50" rx="2"/>
<path class="draw" fill="none" stroke="#1f5c4a" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" d="M22 28l8 8 16-17"/>
"""


def image(drawing, width, height, description, css_class):
    # Wrap a drawing as an <img>, so its animation styles stay inside the picture.
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">'
        f"{STYLE}{drawing}</svg>"
    )
    data = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return f'<img class="{css_class}" src="data:image/svg+xml;base64,{data}" alt="{description}">'
