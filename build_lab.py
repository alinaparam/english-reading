import json, re, html as H, os, sys
ROOT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ROOT, "labsrc"))
import data
W = json.load(open(r"C:/Users/avvbo/OneDrive/Рабочий стол/alina-english/words/words.json", encoding="utf-8"))["words"]
words = [{"w": x["en"], "d": x["ru"]} for x in W]
story = ""
used = []
for p in data.TEXT:
    def sub(m):
        used.append(m.group(1)); return f'<span class="gap" data-a="{H.escape(m.group(1), True)}"></span>'
    story += "<p>" + re.sub(r"\[\[(.*?)\]\]", sub, H.escape(p, quote=False).replace("“", "“").replace("”", "”")) + "</p>"
missing = [w["w"] for w in words if w["w"] not in used]; extra = [u for u in used if u not in [w["w"] for w in words]]
print("gaps", len(used), "missing", missing, "extra", extra, "dups", [u for u in set(used) if used.count(u) > 1])
sents = ""
for i, (ru, tag, en) in enumerate(data.SENTENCES):
    sents += (f'<div class="sent" data-i="{i}" data-q="{H.escape(ru, True)}"><div class="no">SENTENCE {i+1}<span class="tagc">{H.escape(tag)}</span></div><div class="ru">{H.escape(ru)}</div>'
              f'<div class="rec"><button class="go">● Record</button><span class="st"></span><span class="pb"></span><button class="send" hidden>📩 Send this answer</button><button class="ghost show">Show model answer</button></div>'
              f'<div class="ans">{H.escape(en)}</div></div>')
t = open(os.path.join(ROOT, "labsrc", "page.html"), encoding="utf-8").read()
for k, v in {"__N__": str(len(used)), "__STORYTITLE__": H.escape(data.STORY_TITLE), "__STORY__": story, "__SENTS__": sents, "__WORDS__": json.dumps(words, ensure_ascii=False)}.items(): t = t.replace(k, v)
d = os.path.join(ROOT, "articles", "word-lab"); os.makedirs(d, exist_ok=True)
open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(t)
print("ok")
