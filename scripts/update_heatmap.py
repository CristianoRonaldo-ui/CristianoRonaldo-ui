"""Fetch public contributions and draw contrib-heatmap.svg and stats.svg (standard library only)."""
import json
import re
import urllib.request
from datetime import date
from pathlib import Path

USER = "CristianoRonaldo-ui"
ROOT = Path(__file__).resolve().parent.parent
COLORS = ["#161b22", "#0e4429", "#006d32", "#26a641", "#69f0a0"]


def fetch():
    req = urllib.request.Request(
        f"https://github.com/users/{USER}/contributions", headers={"User-Agent": "profile-readme"})
    html = urllib.request.urlopen(req, timeout=30).read().decode()
    tips = dict(re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>([^<]*)', html))
    days = []
    for tag in re.findall(r'<td[^>]*data-date=[^>]*>', html):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', tag))
        n = re.match(r"([\d,]+) contribution", tips.get(a["id"], ""))
        days.append({"date": a["data-date"], "level": int(a["data-level"]),
                     "count": int(n[1].replace(",", "")) if n else 0})
    days.sort(key=lambda d: d["date"])
    # Fail loudly rather than publish an empty graph if GitHub changes its page.
    if len(days) < 360 or any(d["level"] and not d["count"] for d in days):
        raise SystemExit("Could not parse the GitHub contributions page")
    return days


def span(run):
    if not run:
        return "no active streak"
    a, b = (date.fromisoformat(d["date"]) for d in (run[0], run[-1]))
    return f"{a:%b} {a.day} - {b:%b} {b.day}"


def stats(days):
    runs, run = [[]], []
    for d in days:
        run = run + [d] if d["count"] else []
        runs.append(run)
    longest = max(runs, key=len)
    # Today may simply not have a contribution yet, so it does not end a streak.
    current = runs[-1] or runs[-2]
    active = [d for d in days if d["count"]]
    total = sum(d["count"] for d in days)
    best = max(days, key=lambda d: d["count"])
    best_date = date.fromisoformat(best["date"])
    months = {}
    for d in days:
        months[d["date"][:7]] = months.get(d["date"][:7], 0) + d["count"]
    return {
        "total": total,
        "current_streak": len(current), "current_span": span(current),
        "longest_streak": len(longest), "longest_span": span(longest),
        "active_days": len(active), "days": len(days),
        "best_day": best["count"], "best_date": f"{best_date:%b} {best_date.day}",
        "average": round(total / max(len(active), 1), 1),
        "months": months,
    }


FONT = "font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"


def render_heatmap(days, s):
    W, H, X, Y, STEP, CELL = 860, 166, 44, 26, 15, 12
    first = date.fromisoformat(days[0]["date"])
    offset = (first.weekday() + 1) % 7  # weeks start on Sunday
    cells, months, last_x = [], [], -99
    for i, d in enumerate(days):
        day = date.fromisoformat(d["date"])
        col, row = divmod(i + offset, 7)
        x = X + col * STEP
        if day.day <= 7 and row == 0 and x - last_x > 30:
            months.append(f'<text x="{x}" y="{Y - 8}">{day:%b}</text>')
            last_x = x
        cells.append(
            f'<rect class="c" x="{x}" y="{Y + row * STEP}" width="{CELL}" height="{CELL}" rx="2.5" '
            f'fill="{COLORS[d["level"]]}" style="animation-delay:{(col + row) * 0.025:.3f}s"/>')
    names = "".join(f'<text x="14" y="{Y + r * STEP + 10}">{n}</text>'
                    for r, n in ((1, "Mon"), (3, "Wed"), (5, "Fri")))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{s["total"]} GitHub contributions in the last year">
<style>
text{{{FONT};font-size:11px;fill:#8b949e}}
.c{{animation:in .4s ease-out both}}
@keyframes in{{from{{opacity:0;transform:translate(-8px,-8px)}}to{{opacity:1;transform:none}}}}
@media (prefers-reduced-motion:reduce){{.c{{animation:none}}}}
</style>
<rect width="{W}" height="{H}" fill="#0d1117"/>
{"".join(months)}{names}
{"".join(cells)}
<text x="{X}" y="{H - 14}" style="font-size:13px;font-weight:600;fill:#e6edf3">{s["total"]:,} contributions in the last year</text>
</svg>
'''


def render_stats(s):
    W, H = 430, 430
    tiles = [
        ("current streak", s["current_streak"], "days", s["current_span"]),
        ("longest streak", s["longest_streak"], "days", s["longest_span"]),
        ("contributions", f'{s["total"]:,}', "", "in the last year"),
        ("active days", s["active_days"], f'/ {s["days"]}', "with contributions"),
        ("best day", s["best_day"], "", s["best_date"]),
        ("avg / active day", s["average"], "", "contributions"),
    ]
    out = []
    for i, (label, value, unit, note) in enumerate(tiles):
        x, y = 24 + i % 2 * 205, 58 + i // 2 * 76
        color = "#39d353" if i == 0 else "#e6edf3"
        out.append(
            f'<g class="t" style="animation-delay:{0.3 + i * 0.15:.2f}s">'
            f'<text x="{x}" y="{y}">{label}</text>'
            f'<text x="{x}" y="{y + 27}" style="font-size:25px;font-weight:700;fill:{color}">{value}'
            f'<tspan dx="7" style="font-size:11px;font-weight:400;fill:#8b949e">{unit}</tspan></text>'
            f'<text x="{x}" y="{y + 43}" style="font-size:10px">{note}</text></g>')
    months = list(s["months"].items())
    top, base, tall = max(s["months"].values()) or 1, 404, 88
    step = (W - 48) / len(months)
    for i, (month, n) in enumerate(months):
        x, h = 24 + i * step, max(n / top * tall, 2)
        mid = x + (step - 7) / 2
        fill = "#39d353" if n == top else "#26a641" if n else "#21262d"
        out.append(
            f'<rect class="b" x="{x:.1f}" y="{base - h:.1f}" width="{step - 7:.1f}" height="{h:.1f}" rx="2" '
            f'fill="{fill}" style="transform-origin:0 {base}px;animation-delay:{1 + i * 0.06:.2f}s"/>'
            f'<text x="{mid:.1f}" y="{base + 14}" text-anchor="middle" style="font-size:10px">'
            f'{date.fromisoformat(month + "-01"):%b}</text>')
        if n:
            out.append(f'<text class="t" x="{mid:.1f}" y="{base - h - 5:.1f}" text-anchor="middle" '
                       f'style="font-size:10px;animation-delay:{1.4 + i * 0.06:.2f}s">{n}</text>')
    dots = "".join(f'<circle cx="{16 + i * 13}" cy="15" r="4" fill="{c}"/>'
                   for i, c in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="GitHub activity: {s["total"]} contributions, longest streak {s["longest_streak"]} days">
<style>
text{{{FONT};font-size:11px;fill:#8b949e}}
.t{{animation:show .5s ease-out both}}
.b{{animation:grow .6s ease-out both}}
@keyframes show{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes grow{{from{{transform:scaleY(0)}}to{{transform:none}}}}
@media (prefers-reduced-motion:reduce){{.t,.b{{animation:none}}}}
</style>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" fill="#0d1117" stroke="#21262d"/>
<path d="M0 30H{W}" stroke="#21262d"/>{dots}
<text x="{W / 2}" y="19" text-anchor="middle">activity.log</text>
<text x="24" y="288">contributions / month</text>
{"".join(out)}
</svg>
'''


if __name__ == "__main__":
    days = fetch()
    s = stats(days)
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data/contributions.json").write_text(json.dumps({"stats": s, "days": days}, indent=1) + "\n")
    (ROOT / "contrib-heatmap.svg").write_text(render_heatmap(days, s), encoding="utf-8")
    (ROOT / "stats.svg").write_text(render_stats(s), encoding="utf-8")
    print(s)
