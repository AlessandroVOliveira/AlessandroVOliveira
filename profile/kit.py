"""Shared design tokens and SVG helpers for the profile generators.

Each asset is written twice, <name>-light.svg and <name>-dark.svg, and the README
picks one with <picture> + prefers-color-scheme, following the reader's GitHub theme.

SVGs shown through <img> cannot load web fonts or scripts, so everything uses
system font stacks and CSS animation only.
"""
from html import escape
from pathlib import Path

OUT = Path(__file__).parent

# Palette inspired by the pampa: grass, river, sunset, wine, wheat, dusk.
# Each accent is (ink, tint): ink for strokes and text, tint as a quiet background.
THEMES = {
    "light": {
        "name": "light",
        "text": "#1d1f1c",
        "muted": "#5f625b",
        "line": "#d9dcd5",
        "track": "#eceee9",
        "grass": ("#3f7a3a", "#e1eedb"),
        "river": ("#2f6390", "#dde8f3"),
        "sunset": ("#b6542f", "#f7e2d6"),
        "wine": ("#86344f", "#f3dfe6"),
        "wheat": ("#8a6410", "#f5eacb"),
        "dusk": ("#5a4f9a", "#e6e3f5"),
    },
    "dark": {
        "name": "dark",
        "text": "#eceee8",
        "muted": "#a3a69e",
        "line": "#30353a",
        "track": "#1f2429",
        "grass": ("#8fc583", "#1f2d1e"),
        "river": ("#86b4dd", "#1b2836"),
        "sunset": ("#e5946f", "#36241c"),
        "wine": ("#d68ea6", "#33212a"),
        "wheat": ("#d9b45e", "#322a17"),
        "dusk": ("#a99ee6", "#252238"),
    },
}

# Colours for the terminal-style section headings.
SHELL = {
    "light": {"user": "#3f7a3a", "host": "#2f6390", "path": "#5a4f9a", "cmd": "#1d1f1c",
              "arg": "#8a6410", "flag": "#86344f", "muted": "#7a7d76"},
    "dark": {"user": "#9fd291", "host": "#86b4dd", "path": "#a99ee6", "cmd": "#f4f5f0",
             "arg": "#e2c072", "flag": "#e29ab2", "muted": "#8d9089"},
}

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'Cascadia Mono',Consolas,Menlo,monospace"
MONO_ADVANCE = .602  # width of one monospace glyph, in ems

RADIUS = 12
GAP = 6  # transparent strip below each card so wrapped rows never touch


def text(x, y, content, size, fill, *, font=SANS, weight=400, anchor="start", spacing=None, cls=None):
    extra = (f' letter-spacing="{spacing}"' if spacing else "") + (f' class="{cls}"' if cls else "")
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}"{extra} xml:space="preserve">{escape(str(content))}</text>')


def outline(width, height, t):
    """Hairline card border with no fill, so the card sits on GitHub's own background."""
    return (f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="{RADIUS}" '
            f'fill="none" stroke="{t["line"]}"/>')


def clip(width, height, ident="c"):
    return (f'<clipPath id="{ident}"><rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" '
            f'rx="{RADIUS}"/></clipPath>')


def animate(rules, keyframes=""):
    """Motion only for readers who have not asked to reduce it. The static drawing is
    always the finished state, so nothing is lost without animation."""
    return f"<style>@media (prefers-reduced-motion: no-preference){{{rules}}}{keyframes}</style>"


def typing(x, y, parts, size, cursor_fill, *, cycle=9.0, pace=.09, start=.6):
    """A command typed out, held, erased, forever, with a block cursor following it.

    It loops because GitHub keeps README images hidden until the page settles and SVG
    animation runs regardless, so a one-shot animation would often be missed.
    textLength pins the width, so each step reveals exactly one glyph in any mono font.
    """
    count = sum(len(c) for c, _, _ in parts)
    width = count * size * MONO_ADVANCE
    typed = start + count * pace
    erase = cycle - .9
    pct = lambda s: f"{s / cycle * 100:.2f}%"
    hidden, shown = "inset(-30% 100% -30% 0)", "inset(-30% 0 -30% 0)"
    steps = f"animation-timing-function:steps({count})"
    rules = (f".cmd{{animation:type {cycle}s linear infinite}}"
             f".caret{{animation:caret {cycle}s linear infinite,blink 1s steps(1) infinite}}")
    frames = (f"@keyframes type{{0%,{pct(start)}{{clip-path:{hidden};{steps}}}{pct(typed)},{pct(erase)}"
              f"{{clip-path:{shown};{steps}}}{pct(erase + .5)},100%{{clip-path:{hidden}}}}}"
              f"@keyframes caret{{0%,{pct(start)}{{transform:translateX(0);{steps}}}{pct(typed)},{pct(erase)}"
              f"{{transform:translateX({width:.1f}px);{steps}}}{pct(erase + .5)},100%{{transform:translateX(0)}}}}"
              "@keyframes blink{60%{opacity:0}}")
    spans = "".join(f'<tspan fill="{fill}" font-weight="{weight}">{escape(c)}</tspan>' for c, fill, weight in parts)
    return (animate(rules, frames)
            + f'<text class="cmd" x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" '
              f'textLength="{width:.1f}" xml:space="preserve">{spans}</text>'
            + f'<rect class="caret" x="{x + 2:.1f}" y="{y - size * .86:.1f}" width="{size * .52:.1f}" '
              f'height="{size * 1.08:.1f}" rx="1.5" fill="{cursor_fill}" transform="translate({width:.1f} 0)"/>')


def wrap(content, limit):
    lines, line = [], ""
    for word in content.split():
        test = f"{line} {word}".strip()
        if line and len(test) > limit:
            lines.append(line)
            line = word
        else:
            line = test
    return [*lines, line]


def blend(a, b, amount):
    """Mix two #rrggbb colours: 0 gives a, 1 gives b."""
    pa, pb = ([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (a, b))
    return "#" + "".join(f"{round(x + (y - x) * amount):02x}" for x, y in zip(pa, pb))


def save(name, width, height, title, draw):
    """Write draw(theme) to <name>-light.svg and <name>-dark.svg."""
    for theme in THEMES.values():
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
               f'width="{width}" height="{height}" role="img">\n<title>{escape(title)}</title>\n'
               f'{draw(theme)}\n</svg>\n')
        (OUT / f"{name}-{theme['name']}.svg").write_text(svg, encoding="utf-8")
