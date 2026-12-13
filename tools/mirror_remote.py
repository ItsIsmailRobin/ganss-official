"""Keep local copies of the pictures and data the driver loads from GANSS's other servers.

The driver reads its logo, keyboard pictures, switch picture, lighting presets and
guides from cp/static/config.driveall.cn. tools/patch_site.py points those URLs at
/remote/... on this site, and vercel.json forwards any file that is not stored here
to the original server. This script stores every file it can find in the driver's
code, so they keep working if those servers go away. Files already saved are kept.
"""
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
OUT = ROOT / "remote"
UA = {"User-Agent": "Mozilla/5.0 (GANSS community mirror)"}
HOSTS = {
    "cp": "https://cp.driveall.cn/",
    "static": "https://static.driveall.cn/static/",
    "config": "https://config.driveall.cn/",
}
LED_PRESETS = ["Amazing", "Lets_go", "AcrossTheRainbow", "HeartRhythm", "Cyberstreamer",
               "Spaceman", "Gorgeous", "VideohvieSta"]


def candidates(js: str) -> set[tuple[str, str]]:
    found = {("cp", "logo/ganss/logo.png"), ("static", "keyboards/kb_bg.png"),
             ("config", "suppliers/ganss/images/key_switch.png"),
             ("config", "markdown/AI_LED_GUIDE.md"), ("config", "markdown/AI_LIGHTING_GUIDE.md")}
    for img in set(re.findall(r'keyboardImg:"([^"]+)"', js)):
        found.add(("static", f"keyboards/{img}"))
    for outline in set(re.findall(r'keyboardOutline:"([^"]+)"', js)):
        found.add(("static", f"outline/{outline}"))
    presets = set(re.findall(r'const V=\[((?:"[A-Za-z_]+",?)+)\]', js))
    names = set(LED_PRESETS) | {n for p in presets for n in re.findall(r'"([A-Za-z_]+)"', p)}
    for key in set(re.findall(r'localforageKey:"([^"]+)"', js)):
        for name in names:
            found.add(("config", f"json/{key}/{name}.json"))
    for model in set(re.findall(r'/src/config/keyboards/ganss/\d+-\d+-([^"]+?)\.ts"', js)):
        for f in ("defaultGif.json", "defaultGif2.json"):
            found.add(("config", f"gif/{model}/{f}"))
    for ids in re.findall(r'gifEffectIds:\[([^\]]*)\]', js):
        for gid in re.findall(r'"?([\w-]+)"?', ids):
            found.add(("config", f"gif-lighting/{gid}.json"))
    return found


def fetch(url: str) -> bytes | None:
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return None
        except Exception:
            pass
        time.sleep(2 * (attempt + 1))
    return None


def main() -> int:
    js = "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in (ROOT / "assets").glob("*.js"))
    saved = have = missing = 0
    for host, path in sorted(candidates(js)):
        dest = OUT / host / path
        if dest.exists() and dest.stat().st_size:
            have += 1
            continue
        data = fetch(HOSTS[host] + urllib.parse.quote(path))
        # Some servers answer unknown paths with an HTML page; that is not the file.
        if not data or (not path.endswith((".html", ".md")) and data.lstrip()[:15].lower() == b"<!doctype html>"):
            missing += 1
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        saved += 1
        print(f"saved remote/{host}/{path} ({len(data)} B)")
    print(f"remote files: {saved} saved, {have} already here, {missing} not on the server")
    return 0


if __name__ == "__main__":
    sys.exit(main())
