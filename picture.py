# Copyright 2026 emkay-voice
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""The upright frame as it is: seven numbered columns of six holes, your
red discs and Emkay's yellow, the last disc ringed and four in a row drawn
through when there is one. One plain SVG - 800 x 500 lying, 480 x 960
standing - no scripts, no filters."""
from xml.sax.saxutils import escape

from .engine import COLS, EMKAY, ROWS, YOU

BG = "#12161c"
FONT = "font-family=\"DejaVu Sans, Arial, sans-serif\""
GOLD = "#ffd23f"
COLOUR = {YOU: ("#e63946", "#a4161a"), EMKAY: ("#ffd23f", "#c99a06")}


def _disc(x, y, r, side):
    fill, rim = COLOUR[side]
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{rim}" stroke-width="{r * 0.12:.1f}"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 0.62:.1f}" fill="none" stroke="{rim}" stroke-opacity="0.55" '
            f'stroke-width="{r * 0.08:.1f}"/>')


def board(g, x0, y0, cell):
    w, h = COLS * cell, ROWS * cell
    centre = lambda i: (x0 + (i // ROWS + 0.5) * cell, y0 + (ROWS - 1 - i % ROWS + 0.5) * cell)
    out = []
    for c in range(COLS):
        out.append(f'<text x="{x0 + (c + 0.5) * cell:.1f}" y="{y0 - 12:.1f}" text-anchor="middle" font-size="{cell * 0.42:.0f}" '
                   f'font-weight="bold" fill="#e9edf5" {FONT}>{c + 1}</text>')
    out.append(f'<rect x="{x0 - 8}" y="{y0 - 6}" width="{w + 16}" height="{h + 14}" rx="14" fill="#1f4fbf" stroke="#173a8c" stroke-width="4"/>')
    for i, p in enumerate(g["board"]):
        x, y = centre(i)
        if p == ".":
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{cell * 0.39:.1f}" fill="{BG}"/>')
        else:
            out.append(_disc(x, y, cell * 0.39, p))
    last = g.get("last")
    if last:
        x, y = centre(last["cell"])
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{cell * 0.46:.1f}" fill="none" stroke="#ffffff" stroke-width="3.5"/>')
    if g.get("line"):
        (ax, ay), (bx, by) = centre(g["line"][0]), centre(g["line"][-1])
        out.append(f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="#ffffff" stroke-width="{cell * 0.14:.1f}" '
                   f'stroke-linecap="round" stroke-opacity="0.9"/>')
    out.append(f'<rect x="{x0 - 20}" y="{y0 + h + 6}" width="{w + 40}" height="12" rx="6" fill="#173a8c"/>')
    return "".join(out)


def _player(g, side, x, y, w, name):
    return (_disc(x + 18, y, 16, side) +
            f'<text x="{x + 46}" y="{y + 8}" font-size="24" font-weight="bold" fill="#e9edf5" {FONT}>{escape(name)}</text>'
            f'<text x="{x + w}" y="{y + 9}" text-anchor="end" font-size="30" font-weight="bold" fill="#e9edf5" {FONT}>'
            f'{g["board"].count(side)}</text>')


def _banner(g, words, x, y, w):
    p = words.get("panel", {})
    if g.get("over"):
        text, colour = p.get(g["over"], ""), GOLD if g["over"] == "won" else "#e9edf5"
    else:
        text, colour = p.get("your_turn", ""), "#a9b7d0"
    return (f'<text x="{x + w / 2}" y="{y}" text-anchor="middle" font-size="26" font-weight="bold" fill="{colour}" '
            f'{FONT}>{escape(text)}</text>')


def compose(g, words, title="FOUR IN A ROW", portrait=False):
    p = words.get("panel", {})
    if portrait:
        W, H = 480, 960
        head = (f'<text x="{W / 2}" y="58" text-anchor="middle" font-size="30" font-weight="bold" letter-spacing="3" '
                f'fill="{GOLD}" {FONT}>{escape(title.upper())}</text>')
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
                 f'<rect width="{W}" height="{H}" fill="{BG}"/>', head,
                 _player(g, EMKAY, 34, 130, W - 68, p.get("emkay", "Emkay")),
                 board(g, 30, 290, 60),
                 _player(g, YOU, 34, 760, W - 68, p.get("you", "You")),
                 _banner(g, words, 0, 900, W), "</svg>"]
    else:
        W, H = 800, 500
        head = (f'<text x="526" y="64" font-size="{30 if len(title) < 13 else 24}" font-weight="bold" letter-spacing="3" '
                f'fill="{GOLD}" {FONT}>{escape(title.upper())}</text>')
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
                 f'<rect width="{W}" height="{H}" fill="{BG}"/>', board(g, 32, 66, 64), head,
                 _player(g, EMKAY, 526, 150, 250, p.get("emkay", "Emkay")),
                 _player(g, YOU, 526, 290, 250, p.get("you", "You")),
                 _banner(g, words, 526, 452, 250), "</svg>"]
    return "".join(parts)
