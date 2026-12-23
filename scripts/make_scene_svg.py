"""Write scene.svg, a looping pixel-art scene: a boy with glasses dribbles a ball to a snowman
while a footballer in a red number 7 shirt pretends to hide behind it.

Edit the sprites or colours, then run: python scripts/make_scene_svg.py
"""
import random
from pathlib import Path

COLORS = {
    "h": "#59636e", "k": "#0d1117", "w": "#f0f6fc",
    "b": "#b6c8e0", "t": "#6e7681", "r": "#f85149", "o": "#f0883e", "e": "#0d1117",
    "f": "#f0b98d", "a": "#e5383b", "A": "#ae2b2d", "c": "#8a4b32", "j": "#4a72b0",
    "n": "#46301f", "l": "#76553a", "s": "#e8ab7a", "m": "#da291c", "M": "#a81e14",
}
BOY = [
    "...hh.hhh.....",
    "..hhhhhhhhhh..",
    ".hhhhhhhhhhhh.",
    ".hhhfhhffhfhh.",
    ".hfffffffffff.",
    ".fkkkkkfkkkkk.",
    "fkkwwwkkkwwwkf",
    "ffkwwwkfkwwwkf",
    ".fkkkkkfkkkkk.",
    ".ffffffffffff.",
    ".fffcwwwwcfff.",
    ".ffffccccffff.",
    "AAaaaaaaaaaaAA",
    "AAaaawaawaaaAA",
    "ffaaaaaaaaaaff",
]
EYES = ["....e.....e...", "....e.....e..."]
STAND = ["...jjj..jjj...", "..wwww..wwww.."]
LEGS_A = ["..wwww..jjj...", "........wwww.."]
LEGS_B = ["...jjj..wwww..", "..wwww........"]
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
PLAYER = [
    "...nln.nln..",
    "..nlnnlnnln.",
    "..lnnlnnlnn.",
    "..nnlnlsnnn.",
    "..nssnssssn.",
    "..sssssssss.",
    "..sssssssss.",
    "..sswwwwsss.",
    "...sssssss..",
    "..mmmmmmmM..",
    "..mmwwwwmM..",
    "..mmmmmwmM..",
    "..mmmmwmmM..",
    "..mmmmwmmM..",
    "..wwwwwwww..",
    "..www..www..",
    "..ss....ss..",
    ".mmm...mmm..",
]
PLAYER_EYES = ["...k...k...."]
ARMS_DOWN = ["mm........MM", "mm........MM", "ss........ss", "ss........ss"]
ARMS_OUT = ["ssmmm........MMMss", "ssmmm........MMMss"]
BALL_A = [".whww.", "wwwwwh", "wwhhww", "wwhhww", "hwwwww", ".wwhw."]
BALL_B = [".wwhw.", "hwwwww", "wwhhww", "wwhhww", "wwwwwh", ".whww."]
HEART = [".rr.rr.", "rrrrrrr", "rrrrrrr", ".rrrrr.", "..rrr..", "...r..."]

W, H, P = 860, 150, 6  # size, and pixels per sprite cell
GROUND = 132
PLAYER_X = 736  # resting place, half behind the snowman
START, STOP = 60, 560  # where the boy walks from and to
SNOW_SPEED = 1.5  # higher is faster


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


def pine(x, rows, p, color, snow=None):
    """Draw a jagged pine centred on x: a bare spike on top, then uneven branches that stick out."""
    rng, out, top = random.Random(x), [], GROUND - (rows + 2) * p
    for r in range(rows):
        y, reach = top + r * p, max(r - 2, 0) * 0.36
        # Every third row is a long branch; the rows between are cut back towards the trunk.
        long = r > 3 and r % 3 == 0
        left, right = (round(reach + rng.choice([1, 2, 3])) if long else round(reach * 0.55) for _ in "lr")
        out.append(f'<rect x="{x - left * p}" y="{y}" width="{(left + right + 1) * p}" height="{p}" fill="{color}"/>')
        if long:  # tips droop by one cell, with a little snow on top
            for tip in (x - left * p, x + right * p):
                out.append(f'<rect x="{tip}" y="{y + p}" width="{p}" height="{p}" fill="{color}"/>')
                if snow and rng.random() < 0.7:
                    out.append(f'<rect x="{tip}" y="{y}" width="{p}" height="{p}" fill="{snow}"/>')
    out.append(f'<rect x="{x}" y="{GROUND - 2 * p}" width="{p}" height="{2 * p}" fill="{color}"/>')
    return "".join(out)


# (centre, height in rows) of each tree
FAR = [(14, 20), (44, 27), (72, 22), (100, 18), (134, 26), (164, 21), (196, 28), (226, 19), (262, 24), (290, 20),
       (322, 27), (352, 22), (384, 18), (412, 26), (446, 21), (476, 28), (508, 20), (540, 25), (570, 19), (602, 27),
       (634, 22), (664, 26), (698, 19), (728, 24), (760, 28), (792, 21), (820, 26), (846, 20)]
NEAR = [(32, 24), (86, 19), (178, 27), (246, 20), (338, 24), (398, 18), (462, 26), (556, 21), (618, 27), (806, 20), (838, 25)]
trees = ("".join(pine(x, n, 2, "#17212d") for x, n in FAR)
         + "".join(pine(x, n, 3, "#1f3038", "#3d5468") for x, n in NEAR))
random.seed(7)
snow = "".join(
    f'<rect class="s" x="{random.randrange(10, W - 10)}" y="-6" width="{size}" height="{size}" fill="#6e7681" '
    f'style="animation-duration:{random.uniform(6, 11) / SNOW_SPEED:.2f}s;animation-delay:-{random.uniform(0, 11) / SNOW_SPEED:.2f}s"/>'
    for size in random.choices([3, 4], k=34))
top = GROUND - (len(BOY) + 2) * P
ball_y = GROUND - 6 * 4
ball = (
    f'<g class="side"><g class="moving"><g class="dribble"><g class="a">{sprite(BALL_A, 0, ball_y, 4)}</g>'
    f'<g class="b">{sprite(BALL_B, 0, ball_y, 4)}</g></g></g>'
    f'<g class="still">{sprite(BALL_A, 0, ball_y, 4)}</g></g>')
boy = (
    f'<g class="walk"><g class="hop"><g class="turn">{sprite(BOY, 0, top)}'
    f'<g class="eyes">{sprite(EYES, 0, top + 6 * P)}</g>'
    f'<g class="moving"><g class="a">{sprite(LEGS_A, 0, GROUND - 2 * P)}</g>'
    f'<g class="b">{sprite(LEGS_B, 0, GROUND - 2 * P)}</g></g>'
    f'<g class="still">{sprite(STAND, 0, GROUND - 2 * P)}</g></g></g>{ball}</g>')
snowman = (f'<g class="man">{sprite(SNOWMAN[4:], 672, GROUND - 11 * P)}'
           f'<g class="hat">{sprite(SNOWMAN[:4], 672, GROUND - 15 * P)}</g></g>')
ptop = GROUND - len(PLAYER) * P
player = (
    f'<g class="peek"><g class="siu"><g class="down">{sprite(ARMS_DOWN, PLAYER_X, ptop + 9 * P)}</g>'
    f'<g class="out">{sprite(ARMS_OUT, PLAYER_X - 3 * P, ptop + 9 * P)}</g>'
    f'{sprite(PLAYER, PLAYER_X, ptop)}'
    f'<g class="eyes">{sprite(PLAYER_EYES, PLAYER_X, ptop + 5 * P)}</g></g></g>')
heart = f'<g class="heart">{sprite(HEART, 650, 14, 3)}</g>'
half = len(BOY[0]) * P / 2

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="A pixel boy with glasses dribbles a ball through a snowy pine forest to greet a snowman, with a footballer in a red number 7 shirt hiding behind it">
<style>
.walk{{transform:translateX({STOP}px);animation:walk 14s linear infinite}}
.turn{{transform-origin:{half}px 0;animation:turn 14s step-end infinite}}
.hop{{animation:hop 14s ease-in-out infinite}}
.side{{transform:translateX(90px);animation:side 14s ease-in-out infinite}}
.dribble{{animation:dribble .72s ease-in-out infinite}}
.a{{animation:legs .36s step-end infinite}}
.b{{opacity:0;animation:legs .36s step-end -.18s infinite}}
.moving{{animation:moving 14s step-end infinite}}
.still{{opacity:0;animation:still 14s step-end infinite}}
.eyes{{animation:blink 3.5s step-end infinite}}
.hat{{animation:hat 14s ease-in-out infinite}}
.heart{{opacity:0;animation:heart 14s ease-out infinite}}
.peek{{animation:peek 14s ease-in-out infinite}}
.siu{{animation:siu 14s ease-in-out infinite}}
.down{{animation:down 14s step-end infinite}}
.out{{opacity:0;animation:out 14s step-end infinite}}
.s{{animation:snow 8s linear infinite}}
@keyframes walk{{0%{{transform:translateX({START}px)}}38%,58%{{transform:translateX({STOP}px)}}96%,100%{{transform:translateX({START}px)}}}}
@keyframes turn{{0%{{transform:none}}58%{{transform:scaleX(-1)}}98%{{transform:none}}}}
@keyframes hop{{0%,41%,45%,49%,100%{{transform:none}}43%,47%{{transform:translateY(-18px)}}}}
@keyframes side{{0%,55%{{transform:translateX(90px)}}58%,96%{{transform:translateX(-30px)}}99%,100%{{transform:translateX(90px)}}}}
@keyframes dribble{{0%,100%{{transform:translateX(-7px)}}50%{{transform:translateX(7px)}}}}
@keyframes legs{{0%{{opacity:1}}50%{{opacity:0}}}}
@keyframes moving{{0%{{opacity:1}}38%{{opacity:0}}58%,96%{{opacity:1}}96.1%{{opacity:0}}}}
@keyframes still{{0%{{opacity:0}}38%{{opacity:1}}58%,96%{{opacity:0}}96.1%{{opacity:1}}}}
@keyframes blink{{0%{{opacity:1}}94%{{opacity:0}}}}
@keyframes hat{{0%,44%,50%,100%{{transform:none}}47%{{transform:translateY(-12px)}}}}
@keyframes heart{{0%,42%{{opacity:0;transform:translateY(14px)}}46%,53%{{opacity:1;transform:none}}58%,100%{{opacity:0;transform:translateY(-8px)}}}}
@keyframes peek{{0%,30%{{transform:none}}34%,60%{{transform:translateX(-32px)}}66%,80%{{transform:translateX(18px)}}86%,100%{{transform:none}}}}
@keyframes siu{{0%,68%,75%,100%{{transform:none}}71.5%{{transform:translateY(-20px)}}}}
@keyframes down{{0%{{opacity:1}}69%{{opacity:0}}79%{{opacity:1}}}}
@keyframes out{{0%{{opacity:0}}69%{{opacity:1}}79%{{opacity:0}}}}
@keyframes snow{{to{{transform:translateY({GROUND + 6}px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.s{{display:none}}}}
</style>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" fill="#0d1117" stroke="#21262d"/>
<g shape-rendering="crispEdges">{trees}{snow}
<rect x="1" y="{GROUND}" width="{W - 2}" height="{H - GROUND - 1}" fill="#161b22"/>
<rect x="1" y="{GROUND}" width="{W - 2}" height="3" fill="#30363d"/>
{player}{snowman}{heart}{boy}</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" fill="none" stroke="#21262d"/>
</svg>
'''
assert all(len(row) == 12 for row in PLAYER + PLAYER_EYES + ARMS_DOWN)
assert all(len(row) == 14 for row in BOY + EYES + STAND + LEGS_A + LEGS_B + SNOWMAN)
Path(__file__).resolve().parent.parent.joinpath("scene.svg").write_text(svg, encoding="utf-8")
