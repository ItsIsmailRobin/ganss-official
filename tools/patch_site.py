"""Apply the mirror's small changes to the official index.html.

Swaps the favicon, adds search metadata and the corner disclaimer.
Safe to run more than once: earlier patches are replaced, not duplicated.
"""
import re
import sys
from pathlib import Path

SITE_URL = "https://ganss-official.vercel.app/"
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
      #mirror-badge{{position:fixed;right:10px;bottom:8px;z-index:2147483000;display:flex;align-items:center;gap:6px;
        padding:4px 10px;border-radius:999px;background:rgba(20,20,24,.72);color:#e9e9ee;
        font:500 11px/1.4 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;letter-spacing:.2px;
        -webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);box-shadow:0 1px 4px rgba(0,0,0,.25);
        opacity:.75;transition:opacity .2s;user-select:none;cursor:default}}
      #mirror-badge:hover{{opacity:1}}
      #mirror-badge b{{color:#FF6A0A;font-weight:600}}
      #mirror-badge .mb-more{{display:none}}
      #mirror-badge:hover .mb-more,#mirror-badge:focus .mb-more{{display:inline}}
      @media print{{#mirror-badge{{display:none}}}}
    </style>
    <div id="mirror-badge" tabindex="0" role="note"
      title="Unofficial community mirror, made in case official support ever ends. Not affiliated with GANSS.">
      Community mirror by <b>Revenger</b><span class="mb-more">&nbsp;· made in case official support ends · not affiliated with GANSS</span>
    </div>
    {BODY_END}"""


def strip(html: str, start: str, end: str) -> str:
    return re.sub(re.escape(start) + r".*?" + re.escape(end) + r"\s*", "", html, flags=re.S)


def patch(html: str) -> str:
    html = strip(strip(html, HEAD_START, HEAD_END), BODY_START, BODY_END)
    html = re.sub(r'\s*<link rel="icon"[^>]*>', "", html)
    html = re.sub(r"<title>.*?</title>", f"<title>{TITLE}</title>", html, count=1, flags=re.S)
    if "</head>" not in html or "</body>" not in html:
        raise SystemExit("index.html has no </head> or </body>; not patching")
    html = html.replace("</head>", f"  {HEAD}\n  </head>", 1)
    html = html.replace("</body>", f"  {BADGE}\n  </body>", 1)
    return html


if __name__ == "__main__":
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "index.html")
    path.write_text(patch(path.read_text(encoding="utf-8")), encoding="utf-8")
    print("patched", path)
