"""Drawings for the homepage, dashboard and the two resume tools.

Same character, palette and 440x370 frame as the interview scenes.
"""

from auth_art import BLUE, BUTTER, DEEP, INK, LILAC, MINT, PEACH, SKY, STYLE, floor, leaves, star
from interview_art import HANGING, POINTING, _img, backdrop, bubble, figure, sheet


def _magnifier(x, y):
    return (
        f'<g class="float" style="animation-delay:-2s"><circle cx="{x}" cy="{y}" r="30" fill="{SKY}" fill-opacity=".7" stroke="{BLUE}" stroke-width="7"/>'
        f'<path class="l" style="stroke-width:9" d="M{x + 21} {y + 22}l22 24"/></g>'
    )


def _ticks(x, y, count=3):
    return "".join(
        f'<g transform="translate({x} {y + i * 40})"><circle class="o" r="14" fill="{MINT}"/>'
        f'<path class="l tick" style="stroke-width:2.6;animation-delay:{i * .5}s" d="M-6 0l4 5 8-9"/></g>'
        for i in range(count)
    )


def analyse():
    return (
        f'{backdrop(LILAC, MINT)}{floor()}<g class="float">{sheet(252, 72)}</g>'
        f'{figure(-84, (HANGING, POINTING), 4)}{_magnifier(366, 240)}'
        f'{_ticks(412, 110)}{star(220, 40, .9, BUTTER)}{star(54, 214, .8, SKY, -3)}'
    )


def tailor():
    blocks = "".join(
        f'<g class="float" style="animation-delay:{-i * 1.3:.1f}s">'
        f'<rect class="o" x="{x}" y="{y}" width="124" height="42" rx="10" fill="{fill}"/>'
        f'<rect x="{x + 14}" y="{y + 12}" width="72" height="6" rx="3" fill="{INK}"/>'
        f'<rect x="{x + 14}" y="{y + 25}" width="94" height="5" rx="2.5" fill="#fff"/></g>'
        for i, (x, y, fill) in enumerate(((284, 74, SKY), (262, 140, BUTTER), (290, 206, PEACH)))
    )
    arrows = f'<path class="l" d="M262 100c-22 6-26 24-18 40m-10-9 10 10 8-12" style="stroke:{BLUE}"/>'
    return (
        f'{backdrop(SKY, PEACH)}{floor()}{blocks}{arrows}'
        f'{figure(-78, (HANGING, POINTING), -3)}{star(110, 44, 1, BUTTER)}{star(404, 300, .8, LILAC, -3)}'
    )


def practise():
    # The interviewer is the same drawing style, recoloured and facing the candidate.
    other = figure(0, (HANGING,), 5, "calm").replace(f'fill="{BLUE}"', f'fill="{DEEP}"')
    return (
        f'{backdrop(PEACH, LILAC)}{floor()}'
        f'<g transform="translate(-96 0)">{figure(0, (HANGING, POINTING), -4, "open")}</g>'
        f'<g transform="translate(530 0) scale(-1 1)">{other}</g>'
        f'{bubble(62, 48, "Tell me why")}{bubble(256, 68, "Here is how")}'
        f'{star(220, 36, 1, BUTTER)}{star(222, 220, .8, MINT, -2)}'
    )


def journey():
    """Hero: a resume being checked, tailored and then talked about."""
    path = (
        f'<path class="l" stroke-dasharray="3 9" style="stroke:{BLUE};stroke-width:3" '
        'd="M70 120C120 40 190 40 222 80M318 70c50 6 80 46 78 96"/>'
    )
    check = f'<g class="float"><circle class="o" cx="62" cy="152" r="40" fill="#fff"/>{_ticks(62, 152, 1)}</g>'
    draft = (
        f'<g class="float" style="animation-delay:-1.5s"><g transform="translate(222 34) scale(.5)">{sheet(0, 0)}</g></g>'
    )
    talk = (
        f'<g class="float" style="animation-delay:-3s"><circle class="o" cx="392" cy="208" r="38" fill="#fff"/>'
        + "".join(
            f'<rect class="voice" style="animation-delay:{i * .15:.2f}s" x="{374 + i * 8}" y="195" width="4.5" height="26" rx="2" fill="{BLUE}"/>'
            for i in range(5)
        )
        + "</g>"
    )
    return (
        f'{backdrop(LILAC, PEACH)}{floor()}<g transform="translate(58 354)">{leaves(0, 0)}</g>'
        f'{path}{check}{draft}{talk}{figure(4, (HANGING, POINTING), -5, "open")}'
        f'{star(140, 60, 1, BUTTER)}{star(382, 54, 1.1, MINT, -2)}{star(398, 300, .8, SKY, -4)}'
    )


SCENES = {
    "journey": (journey, "The Easyhire character moving from a checked resume to a tailored one and an interview"),
    "analyse": (analyse, "The character examining a resume with a magnifying glass"),
    "tailor": (tailor, "The character rearranging the sections of a resume"),
    "practise": (practise, "Two characters talking through an interview"),
}


def svg(name):
    drawing, description = SCENES[name]
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 370" role="img" '
        f'aria-label="{description}">{STYLE}{drawing()}</svg>'
    )


def art(name, css="art-img"):
    return _img(svg(name), SCENES[name][1], css)
