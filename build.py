"""Builds index.html from template.html + art.js + content/*.json + plan.json.
Run: python3 build.py   (from this folder)"""
import json, pathlib, sys

here = pathlib.Path(__file__).parent
units = [json.loads((here / f"content/u{i}.json").read_text(encoding="utf-8")) for i in range(1, 7)]
extra = json.loads((here / "plan.json").read_text(encoding="utf-8"))

# sanity checks
topics = {t["id"] for u in units for t in u["topics"]}
errs = []
for u in units:
    for q in u["quiz"] + [c for t in u["topics"] for c in t.get("check", [])]:
        if not 0 <= q["answer"] < len(q["options"]):
            errs.append(f"{u['id']}: bad answer index in: {q['q'][:40]}")
        if q.get("topic") and q["topic"] not in topics:
            errs.append(f"{u['id']}: unknown topic {q['topic']}")
for s in extra["plan"]:
    for t in s["topics"]:
        if t not in topics:
            errs.append(f"plan {s['id']}: unknown topic {t}")
# each word card must be a word that really appears in that unit
words = json.loads((here / "words.json").read_text(encoding="utf-8"))
for u in units:
    text = json.dumps(u, ensure_ascii=False)
    seen = [w["w"] for w in words[u["id"]]]
    if len(seen) != len(set(seen)):
        errs.append(f"{u['id']}: duplicate word")
    for w in words[u["id"]]:
        if w["stem"] not in text:
            errs.append(f"{u['id']}: word not in unit: {w['w']}")
        w.pop("stem")
art = (here / "art.js").read_text(encoding="utf-8")
for k in [u["id"] for u in units] + sorted(topics):
    if f"\n{k}:" not in art:
        errs.append(f"no drawing for {k}")
videos = json.loads((here / "videos.json").read_text(encoding="utf-8"))
for k in sorted(topics):
    if k not in videos or not (here / f"video/{k}.mp4").exists() or not (here / f"video/{k}.webp").exists():
        errs.append(f"no video for {k}")
if errs:
    print("\n".join(errs)); sys.exit(1)

data = {"units": units, "words": words, "videos": videos, **extra}
js = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
html = (here / "template.html").read_text(encoding="utf-8").replace("/*ART*/", art).replace("/*DATA*/null", js)
(here / "index.html").write_text(html, encoding="utf-8", newline="\n")
print("ok", len(html) // 1024, "KB")
