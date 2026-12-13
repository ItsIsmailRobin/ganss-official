"""Apply the mirror's small changes to the official index.html.

Swaps the favicon, adds search metadata and the corner disclaimer.
Safe to run more than once: earlier patches are replaced, not duplicated.
"""
import re
import sys
from pathlib import Path

SITE_URL = "https://ganss-official.vercel.app/"
REPO_URL = "https://github.com/ItsIsmailRobin/ganss-official"
TITLE = "GANSS Web Driver – Community Mirror"
DESCRIPTION = (
    "Unofficial community mirror of the GANSS web driver (ganss.driveall.cn). "
    "Works with every GANSS keyboard the official driver supports. Configure your keyboard in Chrome "
    "or Edge over USB: key remapping, RGB lighting, macros, advanced keys and screen. "
    "Not affiliated with GANSS."
)
KEYWORDS = (
    "GANSS, GANSS driver, GANSS web driver, GANSS software, GANSS keyboard driver, all GANSS models, "
    "GS3101T-PRO, GANSS magnetic keyboard, ganss.driveall.cn, driveall, WebHID keyboard driver, GANSS firmware"
)

HEAD_START, HEAD_END = "<!-- mirror:head -->", "<!-- /mirror:head -->"
BODY_START, BODY_END = "<!-- mirror:badge -->", "<!-- /mirror:badge -->"

HEAD = f"""{HEAD_START}
    <link rel="icon" type="image/svg+xml" href="/favicon.svg" />
    <link rel="alternate icon" href="/favicon.ico" />
    <meta name="description" content="{DESCRIPTION}" />
    <meta name="keywords" content="{KEYWORDS}" />
    <meta name="author" content="Revenger" />
    <meta name="robots" content="index, follow" />
    <link rel="canonical" href="{SITE_URL}" />
    <meta property="og:type" content="website" />
    <meta property="og:url" content="{SITE_URL}" />
    <meta property="og:title" content="{TITLE}" />
    <meta property="og:description" content="{DESCRIPTION}" />
    <meta name="twitter:card" content="summary" />
    <meta name="twitter:title" content="{TITLE}" />
    <meta name="twitter:description" content="{DESCRIPTION}" />
    <script type="application/ld+json">{{"@context":"https://schema.org","@type":"WebApplication","name":"{TITLE}","url":"{SITE_URL}","applicationCategory":"UtilitiesApplication","operatingSystem":"Windows, macOS, Linux, ChromeOS (Chrome or Edge)","description":"{DESCRIPTION}","author":{{"@type":"Person","name":"Revenger"}},"offers":{{"@type":"Offer","price":"0","priceCurrency":"USD"}}}}</script>
    {HEAD_END}"""

BADGE = f"""{BODY_START}
    <style>
      #mirror-badge{{position:fixed;right:12px;bottom:10px;z-index:2147483000;display:flex;align-items:center;gap:7px;
        padding:5px 12px;border-radius:999px;background:rgba(255,255,255,.86);color:#2c2c2c;
        border:0.5px solid rgba(0,0,0,.1);box-shadow:0 2px 10px rgba(0,0,0,.08);
        -webkit-backdrop-filter:blur(10px) saturate(140%);backdrop-filter:blur(10px) saturate(140%);
        font:500 11px/1.4 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;letter-spacing:.2px;white-space:nowrap;
        opacity:.9;transition:opacity .2s,border-color .2s;user-select:none;cursor:default}}
      html.dark #mirror-badge{{background:rgba(32,32,38,.82);color:#e9e9ee;border-color:rgba(255,255,255,.12);box-shadow:0 2px 10px rgba(0,0,0,.28)}}
      #mirror-badge:hover,#mirror-badge:focus-within{{opacity:1;border-color:rgba(255,106,10,.45)}}
      #mirror-badge .mb-dot{{width:6px;height:6px;border-radius:50%;background:#FF6A0A;flex:none}}
      #mirror-badge .mb-sep{{opacity:.4}}
      #mirror-badge a{{color:#FF6A0A;font-weight:600;text-decoration:none;cursor:pointer;border-radius:4px}}
      #mirror-badge a:hover{{text-decoration:underline;text-underline-offset:2px}}
      #mirror-badge a:focus-visible{{outline:2px solid #FF6A0A;outline-offset:2px}}
      #mirror-badge .mb-more{{max-width:0;overflow:hidden;opacity:0;transition:max-width .3s ease,opacity .2s}}
      #mirror-badge:hover .mb-more,#mirror-badge:focus-within .mb-more{{max-width:260px;opacity:.6}}
      @media print{{#mirror-badge{{display:none}}}}
      .n-layout-scroll-container.min-h-screen.auto-bg-600{{padding-bottom:64px}}
      @keyframes mirror-fade{{from{{opacity:0}}to{{opacity:1}}}}
      .n-spin-content>.n-layout,.n-layout-scroll-container.min-h-screen.auto-bg-600>*{{animation:mirror-fade .22s ease-out both}}
      @media (prefers-reduced-motion:reduce){{.n-spin-content>.n-layout,.n-layout-scroll-container.min-h-screen.auto-bg-600>*{{animation:none}}}}
    </style>
    <div id="mirror-badge" role="note"
      title="Unofficial community mirror, made in case official support ever ends. Not affiliated with GANSS.">
      <span class="mb-dot" aria-hidden="true"></span>Community Mirror <span class="mb-sep">·</span>
      <a href="{REPO_URL}" target="_blank" rel="noopener" aria-label="Revenger – open the GitHub repository">Revenger</a><span class="mb-more">&nbsp;· not affiliated with GANSS</span>
    </div>
    {BODY_END}"""


def strip(html: str, start: str, end: str) -> str:
    return re.sub(re.escape(start) + r".*?" + re.escape(end) + r"\n[ \t]*", "", html, flags=re.S)


def patch(html: str) -> str:
    html = strip(strip(html, HEAD_START, HEAD_END), BODY_START, BODY_END)
    html = re.sub(r'\s*<link rel="icon"[^>]*>', "", html)
    html = re.sub(r"<title>.*?</title>", f"<title>{TITLE}</title>", html, count=1, flags=re.S)
    if "</head>" not in html or "</body>" not in html:
        raise SystemExit("index.html has no </head> or </body>; not patching")
    html = html.replace("</head>", f"{HEAD}\n  </head>", 1)
    html = html.replace("</body>", f"{BADGE}\n  </body>", 1)
    return html


# Fixes for the official driver code. Each regex must match exactly once in the
# assets; already-patched files are detected by `done` and left alone.
ASSET_FIXES = [
    {
        # After 3 timed-out packets the official code forgets the keyboard's USB
        # permission and clears the saved device, so the page bounces back to the
        # device list and the keyboard has to be added again. Only close it instead.
        "name": "keep device after timeout",
        "find": r"(\w+)&&\(await (\w+)\.closeDevice\(\1\),\2\.devices\.delete\(\1\),\2\.historyConnect=\{\}\),await \w+\.forget\(\)\}",
        "repl": r"\1&&await \2.closeDevice(\1)}",
        "done": r"\w+&&await \w+\.closeDevice\(\w+\)\}return location\.pathname",
    },
    {
        # Reconnect any keyboard the browser already allowed on page load, even
        # when the saved "last device" entry is empty.
        "name": "always reconnect allowed devices",
        "find": r"(\],)(\w+)=!1(;function \w+\(\w+\)\{var \w+,\w+;\w+\.value=\{productName:)",
        "repl": r"\1\2=!0\3",
        "done": r"\],\w+=!0;function \w+\(\w+\)\{var \w+,\w+;\w+\.value=\{productName:",
    },
    {
        # First visit opens in light mode (the official default follows the OS).
        # A theme the visitor picked in Settings is kept.
        "name": "light mode by default",
        "find": r'(storageKey:"theme",valueDark:"dark",valueLight:"light",initialValue:)"auto"',
        "repl": r'\1"light"',
        "done": r'storageKey:"theme",valueDark:"dark",valueLight:"light",initialValue:"light"',
    },
    {
        # Skip the full-page spinner and Cancel button while a keyboard opens;
        # the page fades in when it is ready instead.
        "name": "no loading overlay",
        "find": r'(\{show:)\w+\(\w+\)(\},\{description:\w+\(\(\)=>\[\w+\(\w+,\{quaternary:"",type:"primary",onClick)',
        "repl": r"\1!1\2",
        "done": r'\{show:!1\},\{description:\w+\(\(\)=>\[\w+\(\w+,\{quaternary:"",type:"primary",onClick',
        "multi": True,
    },
]


def patch_assets(assets: Path) -> bool:
    """Apply ASSET_FIXES to the JS chunks. Returns False if any fix found no target."""
    files = {p: p.read_text(encoding="utf-8") for p in sorted(assets.glob("*.js"))}
    ok = True
    for fix in ASSET_FIXES:
        multi = fix.get("multi", False)
        hits = [p for p, s in files.items() if (len(re.findall(fix["find"], s)) >= 1 if multi else len(re.findall(fix["find"], s)) == 1)]
        if hits and (multi or len(hits) == 1):
            for hit in hits:
                files[hit] = re.sub(fix["find"], fix["repl"], files[hit], count=0 if multi else 1)
                hit.write_text(files[hit], encoding="utf-8")
            print(f"fixed: {fix['name']} ({', '.join(h.name for h in hits)})")
        elif any(re.search(fix["done"], s) for s in files.values()):
            print(f"already fixed: {fix['name']}")
        else:
            print(f"WARNING: no target for '{fix['name']}' (official code changed?)")
            ok = False
    return ok


if __name__ == "__main__":
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "index.html")
    path.write_text(patch(path.read_text(encoding="utf-8")), encoding="utf-8")
    print("patched", path)
    if not patch_assets(path.parent / "assets"):
        print("::warning::Some driver fixes did not apply; check tools/patch_site.py")
