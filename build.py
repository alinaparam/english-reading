"""Build static reading pages.  py -3.12 build.py
Each article = src/<name>.py with ARTICLE + DICT (dictionaries are merged). Hero art: src/hero/<name>.svg"""
import glob, importlib.util, os, re, json, html as H
ROOT = os.path.dirname(os.path.abspath(__file__))
TOKEN = re.compile(r"[A-Za-z]+(?:[-'’/][A-Za-z]+)*|\d[\d,.]*|[^A-Za-z\d]+")

def load(p):
    s = importlib.util.spec_from_file_location("a_" + os.path.basename(p)[:-3], p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m

def wrap(text, D, missing):
    parts = re.split(r"(\[\[.*?\]\]|\{\{.*?\}\})", text)
    if len(parts) > 1:
        return "".join(f'<mark class="g">{wrap(p[2:-2], D, missing)}</mark>' if p.startswith("[[") else f'<span class="nw">{wrap(p[2:-2], D, missing)}</span>' if p.startswith("{{") else wrap(p, D, missing) for p in parts)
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
    paras = "".join(f"<p>{wrap(t, ALL, missing)}</p>" for t in A["paras"] if not t.startswith("FIG:"))
    TIMED = rd("src", "timed.html")
    if A.get("timed"):
        sp = "".join(f'<li class="tq" data-i="{i}" data-q="{H.escape(q, True)}">{wrap(q, ALL, missing)}<div class="tbar"><button class="tgo">▶ Start · {A["timed"]} s</button><span class="tcount">{A["timed"] // 60}:{A["timed"] % 60:02d}</span><div class="tprog"><i></i></div></div><div class="tst"></div><div class="tpb"></div><button class="tsend" hidden>📩 Send this answer</button></li>' for i, q in enumerate(A["speaking"]))
    else:
        sp = "".join(f'<li>{wrap(q, ALL, missing)}<div class="rec"><button class="recbtn">🎙 Record my answer</button><audio controls hidden></audio></div></li>' for q in A["speaking"])
    src = " · ".join(f'<a href="{u}" target="_blank" rel="noopener">{n}</a>' for n, u in A["sources"])
    tl = "".join(f"<div><b>{H.escape(a)}</b>{H.escape(b)}</div>" for a, b in A.get("timeline", []))
    hero = rd("src", "hero", A["hero"] + ".svg")
    rep = {"__CSS__": CSS, "__TITLE__": H.escape(A["title"]), "__TAG__": A["tag"], "__BODY__": "t-" + A["theme"], "__H1__": A["h1"], "__LEDE__": H.escape(A["intro"]),
           "__LEVEL__": A["level"], "__WORDS__": str(len(" ".join(A["paras"]).split())), "__HERO__": hero, "__TIMELINE__": tl, "__RULES__": A.get("rules", ""), "__SCHEDULE__": A.get("schedule", ""), "__TIMEDJS__": TIMED.replace("__SECS__", str(A.get("timed", 90))) if A.get("timed") else rd("src", "plain.html"),
           "__CARDLABEL__": H.escape(A["cardlabel"]), "__PARAS__": paras, "__SPEAK__": sp, "__SOURCES__": src}
    html = PAGE
    figs = ""
    pp = ""
    for t in A["paras"]:
        if t.startswith("FIG:"):
            f, cap = t[4:].split("|", 1); pp += f'<figure><img src="img/{f}" alt="" loading="lazy"><figcaption>{H.escape(cap)}</figcaption></figure>'
        else: pp += f"<p>{wrap(t, ALL, missing)}</p>"
    rep["__PARAS__"] = pp
    rep["__WORDS__"] = str(len(" ".join(t for t in A["paras"] if not t.startswith("FIG:")).split()))
    pj = os.path.join(ROOT, "articles", A["slug"], "audio", "phrases.json"); sh = ""; shjs = ""
    if os.path.exists(pj):
        P = json.load(open(pj, encoding="utf-8")); phc = ""
        for n, it in enumerate(P, 1):
            phc += (f'<div class="ph" data-src="audio/{it["file"]}"><div class="phn">{n}</div><div class="phb"><p>{H.escape(it["text"])}</p>'
                    f'<div class="phc"><button class="phplay">▶ Play</button><input class="phsk" type="range" min="0" max="1000" value="0"><span class="phtm">0:00 / {int(it["dur"]) // 60}:{int(it["dur"]) % 60:02d}</span>'
                    f'<button class="phloop" title="Repeat this phrase">↻ Loop</button><span class="phcnt"></span></div></div></div>')
        sh = (f'<section class="shadow win" id="shadow"><div class="bar"><i></i><i></i><i></i><span>shadowing.app</span></div><h2>Shadowing · {len(P)} long phrases</h2><p class="sub">{H.escape(A.get("shadowsub", ""))}</p>'
              f'<div class="speeds"><span>Speed:</span><button data-r="0.85">0.85×</button><button data-r="1" class="on">1× fast</button><button data-r="1.15">1.15×</button></div>'
              f'<div class="phs">{phc}</div></section>')
        shjs = rd("src", "shadowjs.html")
    rep["__SHADOW__"] = sh; rep["__SHADOWJS__"] = shjs
    tr = ""
    if A.get("translate"):
        its = "".join(f'<div class="it"><div class="no">SENTENCE {n}<span class="tg">{H.escape(tg)}</span></div><div class="ru">{H.escape(ru)}</div><button class="ghost show">Show answer</button><div class="en">{H.escape(en)}</div></div>' for n, (ru, tg, en) in enumerate(A["translate"], 1))
        tr = (f'<section class="box win trl" id="translate"><div class="bar"><i></i><i></i><i></i><span>translate.app</span></div><h2>Translate out loud · {len(A["translate"])} sentences</h2>'
              f'<p class="sub" style="margin:0 32px 12px">Read the Russian sentence, say it in English out loud, then open the answer and compare.</p><div class="tools2"><button class="ghost" id="trall">Show all answers</button></div>{its}</section>')
    rep["__TRANSL__"] = tr
    for k, v in rep.items(): html = html.replace(k, v)
    d = os.path.join(ROOT, "articles", A["slug"]); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(html)
    cards.append(f'<a class="card" href="articles/{A["slug"]}/index.html"><span class="lv">{A["level"]}</span><h2>{H.escape(A["title"])}</h2><p>{H.escape(A["intro"])}</p><small>{A["tag"]} · {A["date"]}</small></a>')
    print(A["slug"], "missing:", sorted(missing))

# translation tasks: src/tr/*.py (TR dict) -> articles/<slug>/index.html
import json, itertools
TRT = rd("src", "translate.html")
def count(p):
    n = 1
    for g in re.findall(r"\{([^}]*)\}", p): n *= len(g.split("|"))
    return n
for p in sorted(glob.glob(os.path.join(ROOT, "src", "tr", "*.py"))):
    T = load(p).TR
    for i, it in enumerate(T["items"]):
        tot = sum(count(x) for x in it["pats"] + it.get("alt", []))
        if tot > 15000: print("WARNING too many variants", T["slug"], i + 1, tot)
    data = json.dumps({k: T[k] for k in ("slug", "words", "structs")} | {"items": [{k: (v if k != "must" else [list(x) for x in v]) for k, v in it.items()} for it in T["items"]]}, ensure_ascii=False).replace("</", "<\/")
    html = TRT
    for k, v in {"__CSS__": CSS, "__TITLE__": H.escape(T["title"]), "__TAG__": T["tag"], "__LEDE__": H.escape(T["intro"]), "__LEVEL__": T["level"], "__COUNT__": str(len(T["items"])),
                 "__FULL__": H.escape(" ".join(it["ru"] for it in T["items"])), "__DATA__": data}.items(): html = html.replace(k, v)
    d = os.path.join(ROOT, "articles", T["slug"]); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(html)
    cards.append(f'<a class="card" href="articles/{T["slug"]}/index.html"><span class="lv">{T["level"]}</span><h2>{H.escape(T["title"])}</h2><p>{H.escape(T["intro"])}</p><small>{T["tag"]} · {T["date"]}</small></a>')
    print(T["slug"], "built,", len(T["items"]), "sentences")
cards.append('<a class="card" href="articles/word-lab/index.html"><span class="lv">C1</span><h2>Words in context</h2><p>Drag your 31 dictionary words into a story, then translate 20 sentences out loud.</p><small>WORD LAB · 13 December 2026</small></a>')
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(LIB.replace("__CSS__", CSS).replace("__CARDS__", "\n".join(reversed(cards))))
