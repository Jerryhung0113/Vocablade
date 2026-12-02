"""Put the test version live: copy beta/ (test) over game/ (live).

Run from the repo root:  python3 tools/promote.py
Only the program files are copied. Art stays in game/art/ (the test version already uses it from there).
"""
import shutil, pathlib, sys

root = pathlib.Path(__file__).resolve().parent.parent
beta, game = root / "beta", root / "game"
files = ["index.html", "version.txt", "sw.js", "manifest.webmanifest", "icon-192.png", "icon-512.png"]
dirs = ["vendor"]

import subprocess
subprocess.run([sys.executable, str(root / "tools" / "stamp.py")], check=True)  # version id for the new-version notice
html = (beta / "index.html").read_text(encoding="utf8")
if "const BETA=" not in html:
    sys.exit("beta/index.html is missing the BETA switch; not copying.")
for f in files:
    shutil.copy2(beta / f, game / f)
for d in dirs:
    if (game / d).exists():
        shutil.rmtree(game / d)
    shutil.copytree(beta / d, game / d)
print("Copied beta/ to game/:", ", ".join(files + [d + "/" for d in dirs]))
