"""Build the 成語詩詞 question pack from the source lists in data/zh/ and put it into beta/index.html.

Run from the repo root:  python3 tools/zhpack.py          (builds, checks, writes)
                         python3 tools/zhpack.py --check  (builds and checks only)

Sources (all hand-written, in data/zh/):
  idioms1.txt … idioms5.txt   成語|意思|常見誤解(可省略)      file number = difficulty level 1-5
  synonyms.txt                near-synonym idioms, one group per line (never used as each other's wrong options)
  sound_groups.txt            same- or similar-sounding characters, one group per line (wrong options for 填字)
  fill_manual.txt             成語|第幾個字|三個錯字|意思      hand-picked 易錯字 questions
  poems.txt                   作者|詩名|句/句/…               classical poems, public domain

Output:
  three constants in beta/index.html:  ZLV (idioms by level), ZCOL (成語填字), ZGRAM (詩詞)
  data/zh_idioms.csv, data/zh_fill.csv, data/zh_poems.csv for proofreading
The build is deterministic (fixed random seed), so running it twice gives the same questions.
"""
import csv, glob, pathlib, random, re, sys, collections

root = pathlib.Path(__file__).resolve().parent.parent
src = root / "data" / "zh"
TOTAL = 5000          # idioms + 填字 + 詩詞
rng = random.Random(20261203)
PUNCT = "，、。；？！・"

def rows(name):
    for l in (src / name).read_text(encoding="utf8").split("\n"):
        l = l.strip()
        if l and not l.startswith("#"):
            yield l

def bare(s):
    return "".join(c for c in s if c not in PUNCT and not c.isspace())

# ---------- 1. idioms ----------
idioms, seen = [], {}
for f in sorted(glob.glob(str(src / "idioms*.txt"))):
    lv = int(re.search(r"idioms(\d)", f).group(1))
    for l in rows(pathlib.Path(f).name):
        if "|" not in l:
            continue
        p = [x.strip() for x in l.split("|")]
        if not p[1] or p[1].startswith("..."):
            continue
        if p[0] in seen:
            continue
        seen[p[0]] = len(idioms)
        idioms.append({"w": p[0], "m": p[1], "lv": lv, "trap": p[2] if len(p) > 2 else ""})

# groups: manual synonym sets + identical or very similar meanings
parent = list(range(len(idioms)))
def find(a):
    while parent[a] != a:
        parent[a] = parent[parent[a]]
        a = parent[a]
    return a
def union(a, b):
    a, b = find(a), find(b)
    if a != b:
        parent[b] = a
for l in rows("synonyms.txt"):
    ids = [seen[w] for w in l.split() if w in seen]
    for i in ids[1:]:
        union(ids[0], i)
def grams(s):
    s = bare(s)
    return {s[i:i + 2] for i in range(len(s) - 1)}
gl = [grams(x["m"]) for x in idioms]
inv = collections.defaultdict(list)
for i, g in enumerate(gl):
    for b in g:
        inv[b].append(i)
for i, g in enumerate(gl):
    cand = collections.Counter()
    for b in g:
        for j in inv[b]:
            if j > i:
                cand[j] += 1
    for j, n in cand.items():
        if n / len(g | gl[j]) >= 0.5:
            union(i, j)
size = collections.Counter(find(i) for i in range(len(idioms)))
gid, nxt = {}, 1
for i, x in enumerate(idioms):
    r = find(i)
    if size[r] > 1:
        if r not in gid:
            gid[r] = nxt; nxt += 1
        x["g"] = gid[r]
    else:
        x["g"] = ""

# ---------- 2. 成語填字 ----------
groups, gof = [], {}
for l in rows("sound_groups.txt"):
    cs = [c for c in l if not c.isspace()]
    groups.append(cs)
    for c in cs:
        gof.setdefault(c, len(groups) - 1)
# Characters that are accepted variants of each other in some idioms: never offered against each other.
VAR = ["唇脣", "嘆歎", "跡蹟迹", "布佈", "周週", "采彩採", "畫劃", "沉沈", "遊游", "回迴", "裡裏里", "台臺", "占佔", "汙污",
       "只祇", "並併", "雕鵰彫凋", "志誌", "升昇陞", "注註", "幸倖", "厲礪", "辭詞", "做作", "連聯", "惟唯維", "于於",
       "象像相", "記紀", "鍾鐘", "秘祕", "分份", "托託", "渡度", "泄洩", "蕩盪", "捲卷", "闢辟僻", "梁樑", "飢饑",
       "凌淩陵", "鑑鑒監", "泛氾", "欲慾", "閒閑", "譁嘩", "嚥咽", "妝粧", "煉鍊練", "扎紮", "名明", "倒到", "須需",
       "座坐", "歷曆", "以已", "複復覆", "髮發", "乾幹干", "後后", "面麵", "鬥斗", "衝沖", "儘盡", "繫係系", "製制",
       "徵征", "嘗嚐", "修脩", "彷仿", "姦奸", "身生", "事是", "其奇", "成誠", "意義", "致至", "及即", "無毋",
       "決絕", "直值", "震振", "彩才", "形型", "反返", "原源元", "費廢", "弦絃", "燭觸"]
var = collections.defaultdict(set)
for v in VAR:
    for c in v:
        var[c] |= set(v)
freq = collections.Counter(c for x in idioms for c in x["w"])
allw = set(seen)
fills, fkeys = [], set()
def add_fill(w, pos, wrong, mean, hand):
    q = w[:pos] + "___" + w[pos + 1:]
    if q in fkeys:
        return False
    fkeys.add(q)
    fills.append({"q": q, "a": w[pos], "d": list(wrong), "e": w + "：" + mean, "hand": hand})
    return True
manual_words = set()
for l in rows("fill_manual.txt"):
    w, pos, wrong, mean = [x.strip() for x in l.split("|")]
    add_fill(w, int(pos) - 1, wrong, mean, True)
    manual_words.add(w)
auto = []
for x in idioms:
    w = x["w"]
    if w in manual_words or any(c in PUNCT for c in w):
        continue
    best = None
    for pos, c in enumerate(w):
        if c not in gof or w.count(c) > 1:
            continue
        cand = [d for d in groups[gof[c]] if d != c and d not in var[c] and (w[:pos] + d + w[pos + 1:]) not in allw]
        if len(cand) < 3:
            continue
        key = (freq[c], rng.random())
        if best is None or key < best[0]:
            best = (key, pos, cand)
    if best:
        auto.append((best[0][0], x, best[1], best[2]))

# ---------- 3. 詩詞 ----------
poems = []
for l in rows("poems.txt"):
    a, t, body = [x.strip() for x in l.split("|")]
    segs = [[s.strip() for s in seg.split("/") if s.strip()] for seg in body.split("//")]
    poems.append({"a": a, "t": t, "segs": segs})
ANON = {"詩經", "漢樂府", "北朝民歌"}
line_count = collections.Counter(s for p in poems for seg in p["segs"] for s in seg)
pool = []   # (line, poem index)
for pi, p in enumerate(poems):
    for seg in p["segs"]:
        for s in seg:
            pool.append((s, pi))
def regular(seg):
    return len({len(s) for s in seg}) == 1 and not any(c in s for s in seg for c in PUNCT)
def wrong_lines(ans, avoid, pi):
    n = len(bare(ans)); out = []
    same = [s for s, j in pool if j == pi and s not in avoid and len(bare(s)) == n]
    rng.shuffle(same)
    if same:
        out.append(same[0])
    for tol in (0, 1, 2, 3):
        other = [s for s, j in pool if j != pi and s not in avoid and s not in out and abs(len(bare(s)) - n) <= tol
                 and (("，" in s) == ("，" in ans) or tol > 0)]
        other = list(dict.fromkeys(other)); rng.shuffle(other)
        for s in other:
            if len(out) >= 3:
                break
            out.append(s)
        if len(out) >= 3:
            break
    return out[:3]
full_names = [p["a"] + "〈" + p["t"] + "〉" for p in poems]
# As an answer option the title is shown without a first-line hint such as （黃河遠上白雲間）, which would give the answer away; （其一） stays.
src_names = [p["a"] + "〈" + re.sub(r"（[^）]{4,}）", "", p["t"]) + "〉" for p in poems]
authors = sorted({p["a"] for p in poems if p["a"] not in ANON})
pq, pkeys = [], set()
def add_poem(q, a, d, e, kind):
    if q in pkeys or len(d) != 3 or a in d or len(set(d)) != 3:
        return
    pkeys.add(q)
    pq.append({"q": q, "a": a, "d": d, "e": e, "kind": kind})
for pi, p in enumerate(poems):
    name = full_names[pi]
    for seg in p["segs"]:
        reg = regular(seg)
        for i in range(len(seg) - 1):
            x, y = seg[i], seg[i + 1]
            if x == y:
                continue
            inside = (i % 2 == 0) if reg else True
            if line_count[x] == 1:
                if inside:
                    add_poem(x + "，___", y, wrong_lines(y, {x, y}, pi), name, "next")
            if reg and inside and line_count[y] == 1:
                add_poem("___，" + y, x, wrong_lines(x, {x, y}, pi), name, "prev")
    first = p["segs"][0]
    nlines = sum(len(s) for s in p["segs"])
    # where the lines come from
    q = "「" + first[0] + "，" + first[1] + "」出自哪一篇作品？"
    shown = src_names[pi]
    same_author = sorted({n for j, n in enumerate(src_names) if poems[j]["a"] == p["a"] and n != shown})
    others = sorted({n for j, n in enumerate(src_names) if poems[j]["a"] != p["a"] and n != shown})
    rng.shuffle(same_author); rng.shuffle(others)
    d = (same_author[:1] + others)[:3]
    add_poem(q, shown, d, name, "source")
    # who wrote it
    if p["a"] not in ANON and nlines > 2:
        last = p["segs"][-1]
        if regular(p["segs"][0]) and len(p["segs"]) == 1 and len(first) >= 6:
            c = (first[4], first[5])
        else:
            c = (last[-2], last[-1])
        q = "「" + c[0] + "，" + c[1] + "」的作者是？"
        near = [a for a in authors if a != p["a"] and a[0] == p["a"][0]]
        far = [a for a in authors if a != p["a"] and a[0] != p["a"][0]]
        rng.shuffle(near); rng.shuffle(far)
        add_poem(q, p["a"], (near[:2] + far)[:3], name, "author")

# ---------- 4. sizes: fill the pack up to TOTAL with 填字 ----------
need = TOTAL - len(idioms) - len(pq) - len(fills)
auto.sort(key=lambda t: t[0])
for _, x, pos, cand in auto:
    if need <= 0:
        break
    c2 = cand[:]; rng.shuffle(c2)
    if add_fill(x["w"], pos, c2[:3], x["m"], False):
        need -= 1

# ---------- 5. checks ----------
errs = []
def chk(cond, msg):
    if not cond:
        errs.append(msg)
ws = [x["w"] for x in idioms]
chk(len(ws) == len(set(ws)), "duplicate idiom")
for x in idioms:
    for k in ("w", "m", "trap"):
        chk(not re.search(r"[|;,\"\\]", x[k]), "bad character in idiom " + x["w"])
    chk(x["trap"] != x["m"], "trap equals meaning " + x["w"])
allq = [("fill", f) for f in fills] + [("poem", f) for f in pq]
keys = [f["q"] for _, f in allq]
dup = [k for k, n in collections.Counter(keys).items() if n > 1]
chk(not dup, "duplicate question: " + "、".join(dup[:5]))
for kind, f in allq:
    chk(len(f["d"]) == 3 and len(set(f["d"])) == 3 and f["a"] not in f["d"], "options wrong in " + f["q"])
    chk(all(o and o != f["a"] for o in f["d"]), "empty option in " + f["q"])
    for s in [f["q"], f["a"], f["e"]] + f["d"]:
        chk(not re.search(r"[|,\"\\]", s), "bad character in " + f["q"])
    if kind == "fill":
        w = f["q"].replace("___", f["a"])
        for o in f["d"]:
            chk(f["q"].replace("___", o) not in allw, "wrong option makes a real idiom: " + w + " / " + o)
# the same line may not be the answer of two different "next line" questions with the same prompt (covered by unique keys)
by = collections.Counter(x["lv"] for x in idioms)
kinds = collections.Counter(f["kind"] for f in pq)
print("成語釋義", len(idioms), dict(sorted(by.items())), "　近義分組", nxt - 1, "組　有陷阱選項", sum(1 for x in idioms if x["trap"]))
print("成語填字", len(fills), "（手工", sum(1 for f in fills if f["hand"]), "）")
print("詩詞", len(pq), dict(kinds), "　作品", len(poems), "　七言題", sum(1 for f in pq if len(f["a"]) == 7))
print("可用的自動填字", len(auto))
print("合計", len(idioms) + len(fills) + len(pq))
if errs:
    print("\n".join(sorted(set(errs))[:40]))
    sys.exit("檢查沒過，共 %d 個問題" % len(set(errs)))
print("檢查通過：沒有重複的成語或題目，每題一個正解三個錯誤選項。")
if "--check" in sys.argv:
    sys.exit(0)

# ---------- 6. write ----------
def js(name, items):
    return "const " + name + "=[" + ",".join('"' + s + '"' for s in items) + "];"
zlv = [";".join("|".join([x["w"], x["m"], str(x["g"]), x["trap"]]) for x in idioms if x["lv"] == lv) for lv in range(1, 6)]
line = lambda f: "|".join([f["q"], f["a"], ",".join(f["d"]), f["e"]])
block = "\n".join(["/*ZH-PACK-START (made by tools/zhpack.py, do not edit by hand)*/", js("ZLV", zlv), js("ZCOL", [line(f) for f in fills]),
                   js("ZGRAM", [line(f) for f in pq]), "/*ZH-PACK-END*/"])
html_path = root / "beta" / "index.html"
html = html_path.read_text(encoding="utf8")
pat = re.compile(r"/\*ZH-PACK-START.*?/\*ZH-PACK-END\*/", re.S)
if pat.search(html):
    html = pat.sub(lambda m: block, html)
else:
    anchor = "\nconst VT="
    if html.count(anchor) != 1:
        sys.exit("cannot find where to put the pack in beta/index.html")
    html = html.replace(anchor, "\n" + block + anchor)
html_path.write_text(html, encoding="utf8")
def out(name, head, data):
    with open(root / "data" / name, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh); w.writerow(head); w.writerows(data)
out("zh_idioms.csv", ["成語", "意思", "難度等級", "近義組", "常見誤解"], [[x["w"], x["m"], x["lv"], x["g"], x["trap"]] for x in idioms])
out("zh_fill.csv", ["題目", "正解", "干擾選項", "說明"], [[f["q"], f["a"], ",".join(f["d"]), f["e"]] for f in fills])
out("zh_poems.csv", ["題目", "正解", "干擾選項", "出處", "題型"], [[f["q"], f["a"], ",".join(f["d"]), f["e"], f["kind"]] for f in pq])
print("已寫入 beta/index.html 和 data/zh_*.csv")
