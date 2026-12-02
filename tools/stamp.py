"""Stamp the game with a version id so open games can notice an update.

Run from the repo root after changing beta/index.html (or game/index.html):  python3 tools/stamp.py
For each of beta/ and game/ it writes a 12-character hash of index.html into
  - the line  const BUILD="...";  inside index.html, and
  - version.txt next to it.
The hash is taken with BUILD blanked, so running it twice changes nothing.
tools/promote.py runs this by itself.
"""
import hashlib, pathlib, re, sys

root = pathlib.Path(__file__).resolve().parent.parent
pat = re.compile(r'const BUILD="[0-9a-f]*";')
for d in ("beta", "game"):
    f = root / d / "index.html"
    html = f.read_text(encoding="utf8")
    if len(pat.findall(html)) != 1:
        print(d + "/index.html has no BUILD line; skipped.")
        continue
    blank = pat.sub('const BUILD="";', html)
    h = hashlib.sha256(blank.encode("utf8")).hexdigest()[:12]
    new = pat.sub('const BUILD="%s";' % h, html)
    if new != html:
        f.write_text(new, encoding="utf8")
    (root / d / "version.txt").write_text(h + "\n", encoding="utf8")
    print(d, h)
