"""Build static reading pages.  py -3.12 build.py
Each article = src/<name>.py with ARTICLE + DICT (dictionaries are merged). Hero art: src/hero/<name>.svg"""
import glob, importlib.util, os, re, html as H
ROOT = os.path.dirname(os.path.abspath(__file__))
TOKEN = re.compile(r"[A-Za-z]+(?:[-'’/][A-Za-z]+)*|\d[\d,.]*|[^A-Za-z\d]+")

def load(p):
    s = importlib.util.spec_from_file_location("a_" + os.path.basename(p)[:-3], p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m

def wrap(text, D, missing):
    parts = re.split(r"(\[\[.*?\]\])", text)
    if len(parts) > 1:
        return "".join(f'<mark class="g">{wrap(p[2:-2], D, missing)}</mark>' if p.startswith("[[") else wrap(p, D, missing) for p in parts)
    out = []
    for t in TOKEN.findall(text):
        k = t.lower().replace("’", "'")
        if re.match(r"[A-Za-z]", t):
            if k in D: out.append(f'<span class="w" data-t="{H.escape(D[k], True)}">{H.escape(t)}</span>')
            else: missing.add(k); out.append(H.escape(t))
        else: out.append(H.escape(t))
    return "".join(out)

rd = lambda *p: open(os.path.join(ROOT, *p), encoding="utf-8").read()
CSS, PAGE, LIB = rd("src", "site.css"), rd("src", "page.html"), rd("src", "library.html")
MODS = [load(p) for p in sorted(glob.glob(os.path.join(ROOT, "src", "*.py")))]
ALL = {}
for m in MODS: ALL.update(m.DICT)
cards = []
for m in sorted(MODS, key=lambda m: m.ARTICLE.get("order", 0)):
    A, missing = m.ARTICLE, set()
    paras = "".join(f"<p>{wrap(t, ALL, missing)}</p>" for t in A["paras"])
    sp = "".join(f'<li>{wrap(q, ALL, missing)}<div class="rec"><button class="recbtn">🎙 Record my answer</button><audio controls hidden></audio></div></li>' for q in A["speaking"])
    src = " · ".join(f'<a href="{u}" target="_blank" rel="noopener">{n}</a>' for n, u in A["sources"])
    tl = "".join(f"<div><b>{H.escape(a)}</b>{H.escape(b)}</div>" for a, b in A["timeline"])
    hero = rd("src", "hero", A["hero"] + ".svg")
    rep = {"__CSS__": CSS, "__TITLE__": H.escape(A["title"]), "__TAG__": A["tag"], "__BODY__": "t-" + A["theme"], "__H1__": A["h1"], "__LEDE__": H.escape(A["intro"]),
           "__LEVEL__": A["level"], "__WORDS__": str(len(" ".join(A["paras"]).split())), "__HERO__": hero, "__TIMELINE__": tl, "__RULES__": A.get("rules", ""),
           "__CARDLABEL__": H.escape(A["cardlabel"]), "__PARAS__": paras, "__SPEAK__": sp, "__SOURCES__": src}
    html = PAGE
    for k, v in rep.items(): html = html.replace(k, v)
    d = os.path.join(ROOT, "articles", A["slug"]); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(html)
    cards.append(f'<a class="card" href="articles/{A["slug"]}/index.html"><span class="lv">{A["level"]}</span><h2>{H.escape(A["title"])}</h2><p>{H.escape(A["intro"])}</p><small>{A["tag"]} · {A["date"]}</small></a>')
    print(A["slug"], "missing:", sorted(missing))
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(LIB.replace("__CSS__", CSS).replace("__CARDS__", "\n".join(reversed(cards))))
