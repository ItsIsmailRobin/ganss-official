"""Save a copy of the official GANSS web driver (ganss.driveall.cn) into this repo (favicon.ico is ours, so it is not fetched).
Follows every JS/CSS chunk name inside each file, plus language files and the keyboard picture."""
import os, re, sys, urllib.request, urllib.parse
BASE = "https://ganss.driveall.cn/"
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
seen, queue = set(), ["", "langs/en.json", "langs/zh-CN.json"]
def get(path):
    req = urllib.request.Request(urllib.parse.urljoin(BASE, path), headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()
while queue:
    p = queue.pop(0).lstrip("/")
    if p in seen: continue
    seen.add(p)
    try: data = get(p)
    except Exception as e:
        print("skip", p, e); continue
    if p and not p.endswith(".html") and data.lstrip()[:15].lower() == b"<!doctype html>":
        print("skip", p, "(server sent the app page, not the file)"); continue
    dest = os.path.join(OUT, p or "index.html")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, "wb").write(data)
    print("ok", p or "index.html", len(data))
    if p == "" or p.endswith((".js", ".css", ".html", ".json")):
        text = data.decode("utf-8", "ignore")
        for m in re.findall(r'["\'(`](/?(?:assets|langs|gif-lighting|markdown|images|img|fonts|wasm)/[^"\'`)\s$]+)', text):
            queue.append(m)
        for m in re.findall(r'["\'`]\./([\w\-.]+\.(?:js|css|wasm|png|svg|jpg|woff2?))["\'`]', text):
            queue.append("assets/" + m)
print("files:", len(seen))
