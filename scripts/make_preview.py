"""Build preview.html (self-contained) from README.md's three SVGs."""
import base64
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
body = (ROOT / "README.md").read_text(encoding="utf-8")
body = re.sub(r'src="\./([^"]+)"', lambda m: 'src="data:image/svg+xml;base64,'
              + base64.b64encode((ROOT / m[1]).read_bytes()).decode() + '"', body)
body = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', body)
(ROOT / "preview.html").write_text(f'''<!DOCTYPE html><meta charset="utf-8"><title>README preview</title>
<style>body{{background:#0d1117;color:#e6edf3;font:16px -apple-system,sans-serif;margin:24px}}main{{width:846px;margin:auto}}p{{margin:16px 0}}img{{max-width:100%;vertical-align:top}}a{{color:#4493f8}}</style>
<main>{body}</main>
''', encoding="utf-8")
