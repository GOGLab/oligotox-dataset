"""
Build a single self-contained HTML file that runs with no server.

Opened as file:///..., a browser refuses both ES module imports and fetch() of
neighbouring files, so the multi-file version renders as an empty skeleton: the
dropdowns stay unpopulated because the script that fills them never runs.

This inlines everything into one document:
  - engine.js and app.js concatenated into one classic <script> (no modules)
  - model.json, report.json and selftest.json as <script type="application/json">

The page's own loader prefers those embedded blocks and falls back to fetch, so
the served version and the standalone one run identical code. The integrity
self-test runs in both, which is the check that inlining changed nothing.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WEB = ROOT / "docs" / "ml"
DIST = ROOT / "docs" / "ml"


def js_for_inline(src: str) -> str:
    """Strip module syntax so the file runs as a classic script."""
    # drop the import block in app.js
    src = re.sub(r"^import\s*\{[^}]*\}\s*from\s*['\"][^'\"]+['\"];\s*$",
                 "", src, flags=re.M | re.S)
    src = re.sub(r"^import\s+[^\n;]+;\s*$", "", src, flags=re.M)
    # `export function f` -> `function f`, `export const X` -> `const X`
    src = re.sub(r"^export\s+(?=(function|const|let|class)\b)", "", src, flags=re.M)
    if re.search(r"^\s*(import|export)\b", src, flags=re.M):
        leftover = [l for l in src.splitlines() if re.match(r"\s*(import|export)\b", l)]
        raise SystemExit("module syntax left after stripping:\n  " + "\n  ".join(leftover[:5]))
    return src


def embed_json(path: Path) -> str:
    """JSON safe to sit inside a <script> element."""
    txt = path.read_text(encoding="utf-8")
    json.loads(txt)  # refuse to ship anything that will not parse in the browser
    # only `</script` and HTML comment openers can terminate the element early
    return txt.replace("<", "\\u003c")


def main():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    engine = js_for_inline((WEB / "engine.js").read_text(encoding="utf-8"))
    app = js_for_inline((WEB / "app.js").read_text(encoding="utf-8"))

    blocks = []
    for name in ("model", "report", "selftest"):
        f = WEB / f"{name}.json"
        if not f.exists():
            continue
        blocks.append(
            f'<script type="application/json" id="data-{name}">{embed_json(f)}</script>')

    payload = "\n".join(blocks) + "\n<script>\n(function(){\n" + engine + "\n" + app + "\n})();\n</script>"

    needle = '<script type="module" src="app.js"></script>'
    if needle not in html:
        raise SystemExit(f"could not find {needle!r} in index.html")
    out = html.replace(needle, payload)

    # the standalone copy says so, so a stray file is never mistaken for the live page
    out = out.replace(
        '<div class="eyebrow">GOG Digital Lab &middot; OligoTox</div>',
        '<div class="eyebrow">GOG Digital Lab &middot; OligoTox &middot; offline copy</div>')

    DIST.mkdir(exist_ok=True)
    dest = DIST / "offline.html"
    dest.write_text(out, encoding="utf-8")
    kb = dest.stat().st_size / 1024
    print(f"wrote {dest}  ({kb:.0f} KB)")
    for tag in ("data-model", "data-report", "data-selftest"):
        print(f"  embedded {tag}: {'yes' if tag in out else 'no'}")
    if "type=\"module\"" in out:
        raise SystemExit("a module script survived; it would not run from file://")
    print("  no module scripts remain")


if __name__ == "__main__":
    sys.exit(main())
