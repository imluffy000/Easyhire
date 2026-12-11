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

def image(drawing, width, height, description, css_class):
    # Wrap a drawing as an <img>, so its animation styles stay inside the picture.
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">'
        f'{STYLE}<g class="enter">{drawing}</g></svg>'
    )
    data = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return f'<img class="{css_class}" src="data:image/svg+xml;base64,{data}" alt="{description}">'
