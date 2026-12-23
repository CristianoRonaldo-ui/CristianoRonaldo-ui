"""Write scene.svg, a looping pixel-art scene: a robot with glasses visits a snowman.

Edit the sprites or colours, then run: python scripts/make_scene_svg.py
"""
import random
from pathlib import Path

COLORS = {
    "h": "#59636e", "g": "#39d353", "d": "#26a641", "k": "#0d1117", "w": "#f0f6fc",
    "b": "#b6c8e0", "t": "#6e7681", "r": "#f85149", "o": "#f0883e", "e": "#0d1117",
}
ROBOT = [
    "...hh.hhh.....",
    "..hhhhhhhhhh..",
    ".hhhhhhhhhhhh.",
    ".hhhghhggghgg.",
    ".hggggggggggg.",
    ".gkkkkkgkkkkk.",
    ".kkwwwkkkwwwk.",
    "dgkwwwkgkwwwkg",
    "dgkkkkkgkkkkkg",
    ".dggggggggggg.",
    ".dgggkggggkgg.",
    ".dggggkkkkggg.",
]
EYES = ["....e.....e...", "....e.....e..."]
LEGS_A = ["..dg.dg.dg.dg.", "..dg....dg...."]
LEGS_B = ["..dg.dg.dg.dg.", ".....dg....dg."]
SNOWMAN = [
    ".....ttttt....",
    ".....ttttt....",
    ".....rrrrr....",
    "...ttttttttt..",
    "....wwwwwwb...",
    "....wkwwkwb...",
    ".ooowwwwwwb...",
    "....wwwwwbb...",
    "...rrrrrrrrr..",
    "...wwwwwwrrb..",
    "..wwwwkwwrrwb.",
    "..wwwwwwwwwwb.",
    "..wwwwkwwwwwb.",
    "..wwwwwwwwwbb.",
    "...wwwwwwwbb..",
]
HEART = [".rr.rr.", "rrrrrrr", "rrrrrrr", ".rrrrr.", "..rrr..", "...r..."]

W, H, P = 860, 150, 6  # size, and pixels per sprite cell
GROUND = 132
START, STOP = 60, 560  # where the robot walks from and to


def sprite(rows, x=0, y=0, p=P):
    """Draw rows of colour letters, merging equal neighbours into one rectangle."""
    out = []
    for r, row in enumerate(rows):
        c = 0
        while c < len(row):
            end = c
            while end < len(row) and row[end] == row[c]:
                end += 1
            if row[c] != ".":
                out.append(f'<rect x="{x + c * p}" y="{y + r * p}" width="{(end - c) * p}" '
                           f'height="{p}" fill="{COLORS[row[c]]}"/>')
            c = end
    return "".join(out)


random.seed(7)
snow = "".join(
    f'<rect class="s" x="{random.randrange(10, W - 10)}" y="-6" width="{size}" height="{size}" fill="#6e7681" '
    f'style="animation-duration:{random.uniform(6, 11):.1f}s;animation-delay:-{random.uniform(0, 11):.1f}s"/>'
    for size in random.choices([3, 4], k=34))
top = GROUND - (len(ROBOT) + 2) * P
robot = (
    f'<g class="walk"><g class="hop"><g class="turn">{sprite(ROBOT, 0, top)}'
    f'<g class="eyes">{sprite(EYES, 0, top + 6 * P)}</g>'
    f'<g class="moving"><g class="a">{sprite(LEGS_A, 0, GROUND - 2 * P)}</g>'
    f'<g class="b">{sprite(LEGS_B, 0, GROUND - 2 * P)}</g></g>'
    f'<g class="still">{sprite(LEGS_A[:1] * 2, 0, GROUND - 2 * P)}</g></g></g></g>')
snowman = (f'<g class="man">{sprite(SNOWMAN[4:], 672, GROUND - 11 * P)}'
           f'<g class="hat">{sprite(SNOWMAN[:4], 672, GROUND - 15 * P)}</g></g>')
heart = f'<g class="heart">{sprite(HEART, 650, 14, 3)}</g>'
half = len(ROBOT[0]) * P / 2

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="A pixel robot with glasses walks through the snow to greet a snowman">
<style>
.walk{{transform:translateX({STOP}px);animation:walk 14s linear infinite}}
.turn{{transform-origin:{half}px 0;animation:turn 14s step-end infinite}}
.hop{{animation:hop 14s ease-in-out infinite}}
.a{{animation:legs .36s step-end infinite}}
.b{{opacity:0;animation:legs .36s step-end -.18s infinite}}
.moving{{animation:moving 14s step-end infinite}}
.still{{opacity:0;animation:still 14s step-end infinite}}
.eyes{{animation:blink 3.5s step-end infinite}}
.hat{{animation:hat 14s ease-in-out infinite}}
.heart{{opacity:0;animation:heart 14s ease-out infinite}}
.s{{animation:snow 8s linear infinite}}
@keyframes walk{{0%{{transform:translateX({START}px)}}38%,58%{{transform:translateX({STOP}px)}}96%,100%{{transform:translateX({START}px)}}}}
@keyframes turn{{0%{{transform:none}}58%{{transform:scaleX(-1)}}98%{{transform:none}}}}
@keyframes hop{{0%,41%,45%,49%,100%{{transform:none}}43%,47%{{transform:translateY(-18px)}}}}
@keyframes legs{{0%{{opacity:1}}50%{{opacity:0}}}}
@keyframes moving{{0%{{opacity:1}}38%{{opacity:0}}58%,96%{{opacity:1}}96.1%{{opacity:0}}}}
@keyframes still{{0%{{opacity:0}}38%{{opacity:1}}58%,96%{{opacity:0}}96.1%{{opacity:1}}}}
@keyframes blink{{0%{{opacity:1}}94%{{opacity:0}}}}
@keyframes hat{{0%,44%,50%,100%{{transform:none}}47%{{transform:translateY(-12px)}}}}
@keyframes heart{{0%,42%{{opacity:0;transform:translateY(14px)}}46%,53%{{opacity:1;transform:none}}58%,100%{{opacity:0;transform:translateY(-8px)}}}}
@keyframes snow{{to{{transform:translateY({GROUND + 6}px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.s{{display:none}}}}
</style>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" fill="#0d1117" stroke="#21262d"/>
<g shape-rendering="crispEdges">{snow}
<rect x="1" y="{GROUND}" width="{W - 2}" height="{H - GROUND - 1}" fill="#161b22"/>
<rect x="1" y="{GROUND}" width="{W - 2}" height="3" fill="#30363d"/>
{snowman}{heart}{robot}</g>
</svg>
'''
assert all(len(row) == 14 for row in ROBOT + EYES + LEGS_A + LEGS_B + SNOWMAN)
Path(__file__).resolve().parent.parent.joinpath("scene.svg").write_text(svg, encoding="utf-8")
