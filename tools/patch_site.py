"""Apply the mirror's small changes to the official index.html.

Swaps the favicon, adds search metadata and the corner disclaimer.
Safe to run more than once: earlier patches are replaced, not duplicated.
"""
import html as htmlmod
import urllib.parse
import json
import re
import sys
from pathlib import Path

SITE_URL = "https://ganss-official.vercel.app/"
REPO_URL = "https://github.com/ItsIsmailRobin/ganss-official"
TITLE = "GANSS Web Driver – Community Mirror · Revenger"
SITE_NAME = "Community Mirror · Revenger"
OG_IMAGE = SITE_URL + "og-image-2.jpg"
OG_ALT = "GANSS Web Driver, a community mirror for keys and lights, over a red-lit keyboard"
DESCRIPTION = (
    "GANSS Web Driver Community Mirror By Revenger. Remap Keys, RGB Lighting, Macros, Advanced Keys "
    "And Firmware Updates For Every GANSS Keyboard, Free In Chrome Or Edge."
)
DESCRIPTION_ZH = "GANSS 网页驱动社区镜像 By Revenger：在浏览器中为所有 GANSS 键盘改键、设置 RGB 灯光、宏、高级按键和固件升级，免费使用。"
KEYWORDS = (
    "GANSS, GANSS Driver, GANSS Web Driver, GANSS Driver Download, GANSS Software, GANSS Keyboard Software, "
    "GANSS Keyboard Driver, GANSS Firmware, GANSS Firmware Update, GANSS Online Driver, GANSS Driver Alternative, "
    "GANSS Community Mirror, Revenger, All GANSS Models, GANSS Magnetic Keyboard, GANSS Hall Effect, "
    "GANSS Rapid Trigger, GANSS TFT Screen, GS3101T-PRO, ganss.driveall.cn, driveall, WebHID Keyboard Driver, "
    "GANSS 驱动, GANSS 网页驱动, GANSS 键盘驱动, GANSS 驱动下载, GANSS 软件, GANSS 固件, GANSS 固件升级, "
    "GANSS 磁轴键盘, GANSS 改键, GANSS 灯光设置"
)
DEFAULT_MODELS = ["G61-MAG", "G64-MAG", "G68-MAG", "GS3075T", "GS3087T-PRO", "GS3101T-PRO",
                  "GS3104T PRO", "GS3108T", "GS3108T-PRO"]
APP_START, APP_END = "<!-- mirror:seo -->", "<!-- /mirror:seo -->"


def models(root: Path) -> list[str]:
    """Model names from the firmware list, so the page always names every model."""
    try:
        data = json.loads((root / "update.json").read_text(encoding="utf-8"))
        names = sorted({str(e["productName"]).strip() for e in data if isinstance(e, dict) and e.get("productName")})
        return names or DEFAULT_MODELS
    except Exception:
        return DEFAULT_MODELS

# Sidebar menu icons: minimal outline icons, one colour each.
ICONS = {
 # class: (color, svg inner)
 r"i-carbon\:package-text-analysis": ("#FF6A0A", '<rect x="2.5" y="6" width="19" height="12" rx="2.5"/><path d="M6.5 10h.01M10 10h.01M14 10h.01M17.5 10h.01M7.5 14h9"/>'),
 r"i-carbon\:idea": ("#F5A400", '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.6 10.8c.7.5 1.1 1.3 1.1 2.2h5c0-.9.4-1.7 1.1-2.2A6 6 0 0 0 12 3z"/>'),
 r"i-material-symbols\:event-repeat-sharp": ("#8B5CF6", '<path d="M9 6a3 3 0 1 0-3 3h12a3 3 0 1 0-3-3v12a3 3 0 1 0 3-3H6a3 3 0 1 0 3 3z"/>'),
 r"i-carbon\:gui-management": ("#8B5CF6", '<path d="M9 6a3 3 0 1 0-3 3h12a3 3 0 1 0-3-3v12a3 3 0 1 0 3-3H6a3 3 0 1 0 3 3z"/>'),
 r"i-carbon\:edge-node": ("#10B981", '<path d="M13 2.5 4.5 13.5H11l-1 8 8.5-11H12z"/>'),
 r"i-carbon\:screen": ("#3B82F6", '<rect x="3" y="4" width="18" height="12" rx="2.5"/><path d="M8.5 20h7M12 16v4"/>'),
 r"i-carbon\:settings": ("#64748B", '<path d="M4 7h9M17 7h3M4 12h3M11 12h9M4 17h11M19 17h1"/><circle cx="15" cy="7" r="2"/><circle cx="9" cy="12" r="2"/><circle cx="17" cy="17" r="2"/>'),
}


HEADER_ICONS = {
    # Same plug and charging icons as Ganss WebDriver.
    r"i-carbon\:usb": ("0 0 24 24", '<path d="M9 2v4M15 2v4"/><path d="M6 6h12v5a6 6 0 0 1-12 0z"/><path d="M12 17v5"/>', "1.15em"),
    r"i-carbon\:battery-charging": ("0 0 28 24", '<rect x="2" y="6" width="21" height="12" rx="2.5"/><path d="M26 10.5v3"/><path d="M13.5 8.5l-3 4h4l-3 4"/>', "1.35em"),
}


def icon_css() -> str:
    rules = []
    for cls, (box, inner, size) in HEADER_ICONS.items():
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}" fill="none" stroke="#000" '
               f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{inner}</svg>')
        url = "data:image/svg+xml," + urllib.parse.quote(svg)
        rules.append(f'.n-layout-sider i.{cls}{{--un-icon:url("{url}");font-size:{size}!important;width:{"1.17em" if "28" in box else "1em"}}}')
    for cls, (color, inner) in ICONS.items():
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#000" '
               f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{inner}</svg>')
        url = "data:image/svg+xml," + urllib.parse.quote(svg)
        rules.append(f'.n-layout-sider .cursor-pointer>i.{cls}{{--un-icon:url("{url}");color:{color};font-size:1.25em}}')
    return "\n      ".join(rules)


HEAD_START, HEAD_END = "<!-- mirror:head -->", "<!-- /mirror:head -->"
BODY_START, BODY_END = "<!-- mirror:badge -->", "<!-- /mirror:badge -->"

HEAD = f"""{HEAD_START}
    <link rel="icon" type="image/svg+xml" href="/favicon.svg" />
    <link rel="alternate icon" href="/favicon.ico" />
    <meta name="description" content="{DESCRIPTION}" />
    <meta name="keywords" content="{KEYWORDS}" />
    <meta name="author" content="Revenger" />
        <link rel="canonical" href="{SITE_URL}" />
    <meta property="og:type" content="website" />
    <meta property="og:url" content="{SITE_URL}" />
    <meta property="og:title" content="{TITLE}" />
    <meta property="og:description" content="{DESCRIPTION}" />
    <meta property="og:site_name" content="{SITE_NAME}" />
    <meta property="og:locale" content="en_US" />
    <meta property="og:locale:alternate" content="zh_CN" />
    <meta name="description" lang="zh-CN" content="{DESCRIPTION_ZH}" />
    <meta property="og:image" content="{OG_IMAGE}" />
    <meta property="og:image:secure_url" content="{OG_IMAGE}" />
    <meta property="og:image:type" content="image/jpeg" />
    <meta property="og:image:width" content="1600" />
    <meta property="og:image:height" content="840" />
    <meta property="og:image:alt" content="{OG_ALT}" />
    <meta name="twitter:card" content="summary_large_image" />
    <meta name="twitter:title" content="{TITLE}" />
    <meta name="twitter:description" content="{DESCRIPTION}" />
    <meta name="twitter:image" content="{OG_IMAGE}" />
    <meta name="twitter:image:alt" content="{OG_ALT}" />
    <meta name="twitter:url" content="{SITE_URL}" />
    <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png" />
    <meta name="format-detection" content="telephone=no" />
    <meta name="application-name" content="{SITE_NAME}" />
    <meta name="apple-mobile-web-app-title" content="GANSS Driver" />
    <meta name="theme-color" content="#FF6A0A" />
    <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1" />
    <link rel="sitemap" type="application/xml" href="/sitemap.xml" />
    <script type="application/ld+json">{{"@context":"https://schema.org","@type":"WebSite","name":"{SITE_NAME}","alternateName":["GANSS Web Driver Community Mirror","GANSS Driver Mirror","GANSS 网页驱动","GANSS 驱动"],"inLanguage":["en","zh-CN"],"url":"{SITE_URL}"}}</script>
    <script type="application/ld+json">{{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{{"@type":"Question","name":"Is this the official GANSS driver?","acceptedAnswer":{{"@type":"Answer","text":"It is a community mirror of the official GANSS web driver (ganss.driveall.cn) by Revenger. The keyboard code is the same; it is not run by GANSS."}}}},{{"@type":"Question","name":"Which GANSS keyboards work?","acceptedAnswer":{{"@type":"Answer","text":"Every GANSS model the official web driver supports, connected by USB in Chrome or Edge."}}}},{{"@type":"Question","name":"Where can I download GANSS firmware?","acceptedAnswer":{{"@type":"Answer","text":"Inside the driver (accept the update prompt) or from the firmware archive at {REPO_URL}/tree/main/firmware."}}}}]}}</script>
    <script type="application/ld+json">{{"@context":"https://schema.org","@type":"WebApplication","name":"{TITLE}","url":"{SITE_URL}","applicationCategory":"UtilitiesApplication","operatingSystem":"Windows, macOS, Linux, ChromeOS (Chrome or Edge)","description":"{DESCRIPTION}","author":{{"@type":"Person","name":"Revenger","url":"{REPO_URL}"}},"screenshot":"{OG_IMAGE}","browserRequirements":"Requires WebHID (Chrome or Edge)","offers":{{"@type":"Offer","price":"0","priceCurrency":"USD"}}}}</script>
    {HEAD_END}"""

BADGE = f"""{BODY_START}
    <style>
      #mirror-badge{{position:fixed;right:12px;bottom:10px;z-index:2147483000;display:flex;align-items:center;gap:0;
        padding:5px 12px;border-radius:999px;background:rgba(255,255,255,.86);color:#2c2c2c;
        border:0.5px solid rgba(0,0,0,.1);box-shadow:0 2px 10px rgba(0,0,0,.08);
        -webkit-backdrop-filter:blur(10px) saturate(140%);backdrop-filter:blur(10px) saturate(140%);
        font:500 11px/1.4 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;letter-spacing:.2px;white-space:nowrap;
        opacity:.9;transition:opacity .2s,border-color .2s;user-select:none;cursor:default}}
      html.dark #mirror-badge{{background:rgba(32,32,38,.82);color:#e9e9ee;border-color:rgba(255,255,255,.12);box-shadow:0 2px 10px rgba(0,0,0,.28)}}
      #mirror-badge:hover,#mirror-badge:focus-within{{opacity:1;border-color:rgba(255,106,10,.45)}}
      #mirror-badge .mb-dot{{width:6px;height:6px;border-radius:50%;background:#FF6A0A;flex:none;margin-right:7px}}
      #mirror-badge .mb-sep{{opacity:.4;margin:0 6px}}
      #mirror-badge a,#mirror-badge a:hover{{color:#FF6A0A;font-weight:600;text-decoration:none;cursor:pointer;border-radius:4px}}
      #mirror-badge a:focus-visible{{outline:2px solid #FF6A0A;outline-offset:2px}}
      #mirror-disc{{margin-left:10px;height:26px;padding:0 11px;border-radius:99px;background:#fff;color:#1c140e;
        border:1px solid #f2e2d4;font:600 12px/1 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;cursor:pointer;
        white-space:nowrap;transition:border-color .15s,color .15s}}
      #mirror-disc:hover,#mirror-disc:focus-visible{{border-color:#FF6A0A;color:#FF6A0A;outline:none}}
      html.dark #mirror-disc{{background:transparent;color:#e9e9ee;border-color:rgba(255,255,255,.18)}}
      .n-layout-sider--collapsed #mirror-disc,#mirror-disc[hidden]{{display:none}}
      html.dark #mirror-disc:hover{{border-color:#FF6A0A;color:#FF6A0A}}
      #mirror-badge .mb-visits[hidden]{{display:none}}
      #mirror-badge .mb-more{{display:inline-flex;max-width:0;overflow:hidden;opacity:0;transition:max-width .3s ease,opacity .2s}}
      #mirror-badge:hover .mb-more,#mirror-badge:focus-within .mb-more{{max-width:360px;opacity:.6}}
      @media print{{#mirror-badge{{display:none}}}}
      .n-layout-scroll-container.min-h-screen.auto-bg-600,.n-layout-scroll-container.scrollbar{{padding-bottom:64px}}
      .n-layout-scroll-container :is(.scrollbar,.scrollbar-y,.overflow-auto,.overflow-y-auto){{padding-bottom:32px}}
      .mirror-fit .mx-auto.mt-20{{width:var(--mirror-kb-w)!important;max-width:calc(100% - 32px)!important;margin:28px 0 0 var(--mirror-kb-l)!important}}
      .mirror-fit>.h-90vh{{height:auto!important;min-height:90vh}}
      .mirror-fit .mx-auto.mt-20.h-60\\%,.mirror-fit .mx-auto.mt-20.h-53\\%{{height:clamp(460px,60vh,700px)!important}}
      .mirror-fit .flex>.w-1\\/3.pr-4:first-child{{width:42%!important;flex:none}}
      .mirror-fit .flex>.w-1\\/3.pr-4:first-child~.w-1\\/3{{width:29%!important;flex:none}}
      .mirror-fit .grid.lg\\:cols-3.cols-2{{grid-template-columns:repeat(auto-fill,minmax(104px,1fr))!important}}
      {icon_css()}
      @keyframes mirror-fade{{from{{opacity:0}}to{{opacity:1}}}}
      .n-spin-content>.n-layout,.n-layout-scroll-container.min-h-screen.auto-bg-600>*{{animation:mirror-fade .22s ease-out both}}
      @media (prefers-reduced-motion:reduce){{.n-spin-content>.n-layout,.n-layout-scroll-container.min-h-screen.auto-bg-600>*{{animation:none}}}}
    </style>
    <div id="mirror-badge" role="note" aria-label="Community Mirror by Revenger, not affiliated with GANSS">
      <span class="mb-dot" aria-hidden="true"></span>Community Mirror<span class="mb-more"><span class="mb-sep">·</span>not affiliated with GANSS<span class="mb-visits" id="mirror-visits" hidden><span class="mb-sep">·</span><span id="mirror-visits-n"></span></span></span><span class="mb-sep">·</span><a href="{REPO_URL}" target="_blank" rel="noopener">Revenger</a>
    </div>
    <script>
      (function () {{
        // Panels under the keyboard take the keyboard's width and left edge.
        function fit() {{
          var main = document.querySelector(".n-layout-scroll-container.min-h-screen.auto-bg-600");
          if (!main) return;
          var root = main.firstElementChild, kb = null;
          main.querySelectorAll(".w-fit").forEach(function (e) {{
            if (!kb && e.className.indexOf("bg-primary") > -1 && e.querySelector(".key-item")) kb = e;
          }});
          if (!kb || !root) {{ main.classList.remove("mirror-fit"); return; }}
          var k = kb.getBoundingClientRect(), r = root.getBoundingClientRect();
          main.style.setProperty("--mirror-kb-w", Math.round(k.width) + "px");
          main.style.setProperty("--mirror-kb-l", Math.max(16, Math.round(k.left - r.left)) + "px");
          main.classList.add("mirror-fit");
        }}
        // Disconnect button next to "Wired Connection": closes the keyboard and goes home.
        function addDisconnect() {{
          var usb = document.querySelector('.n-layout-sider i[class*="i-carbon:usb"]');
          var old = document.getElementById("mirror-disc"), side = old && old.closest(".n-layout-sider");
          if (side) old.hidden = side.getBoundingClientRect().width < 160;
          if (!usb) return;
          var row = usb.parentElement, b = document.getElementById("mirror-disc");
          if (!b) {{
            b = document.createElement("button");
            b.id = "mirror-disc"; b.type = "button"; b.textContent = "Disconnect";
            b.addEventListener("click", function () {{
              var go = function () {{ location.href = "/"; }};
              if (!navigator.hid) return go();
              navigator.hid.getDevices().then(function (list) {{
                return Promise.all(list.map(function (d) {{ return d.opened ? d.close() : null; }}));
              }}).then(go, go);
            }});
          }}
          // The app re-renders this row when the sidebar is folded and opened again;
          // keep the button as the row's last item so it stays after the battery icon.
          if (b.parentElement !== row || row.lastElementChild !== b) row.appendChild(b);
        }}
        var queued = 0;
        function later() {{ if (!queued) queued = requestAnimationFrame(function () {{ queued = 0; fit(); addDisconnect(); }}); }}
        new MutationObserver(later).observe(document.documentElement, {{ childList: true, subtree: true }});
        addEventListener("resize", later);
        document.addEventListener("transitionend", later, true);
        document.addEventListener("click", function () {{ setTimeout(later, 350); }}, true);

        // Lifetime page visits: every page load counts once.
        var api = "https://abacus.jasoncameron.dev/", key = "ganss-official.vercel.app/visits";
        fetch(api + "hit/" + key, {{ cache: "no-store" }})
          .then(function (r) {{ if (!r.ok) throw r; return r.json(); }})
          .then(function (d) {{
            var n = Number(d && d.value);
            if (!isFinite(n) || n < 1) return;
            document.getElementById("mirror-visits-n").textContent = n.toLocaleString("en-US") + (n === 1 ? " Visit" : " Visits");
            document.getElementById("mirror-visits").hidden = false;
            var sv = document.getElementById("ms-visits");
            if (sv) {{ sv.textContent = n.toLocaleString("en-US") + (n === 1 ? " Page Visit" : " Page Visits"); sv.classList.add("is-on"); }}
          }})
          .catch(function () {{}});
      }})();
    </script>
    {BODY_END}"""


def strip(html: str, start: str, end: str) -> str:
    return re.sub(re.escape(start) + r".*?" + re.escape(end) + r"\n[ \t]*", "", html, flags=re.S)


LOGO_SVG = (
    '<svg viewBox="0 0 64 64" aria-hidden="true"><rect x="4.5" y="15.5" width="55" height="33" rx="8" fill="none" '
    'stroke="#FF6A0A" stroke-width="5"/><g fill="#FF6A0A"><rect x="14" y="23" width="6" height="6" rx="1.5"/>'
    '<rect x="24" y="23" width="6" height="6" rx="1.5"/><rect x="34" y="23" width="6" height="6" rx="1.5"/>'
    '<rect x="44" y="23" width="6" height="6" rx="1.5"/><rect x="19" y="35" width="26" height="5" rx="2.5"/></g></svg>'
)


GITHUB_SVG = (
    '<svg viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 '
    '5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52'
    '-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59'
    '.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82'
    '.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 '
    '0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>'
)


def seo_content(names: list[str]) -> str:
    """Splash screen shown for 5 s on every load (0.5 s fade in, 0.5 s fade out).
    It also carries the page's readable text for search engines."""
    e = htmlmod.escape
    chips = "".join(f"<li>{e(n)}</li>" for n in names)
    return f"""{APP_START}
    <style>
      #mirror-splash{{position:fixed;inset:0;z-index:2147483600;display:flex;align-items:center;justify-content:center;
        padding:24px;overflow:hidden;color:#1c140e;font:400 15px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
        background:radial-gradient(900px 500px at 12% 0%,rgba(255,106,10,.10),transparent 60%),
          radial-gradient(800px 480px at 95% 100%,rgba(255,106,10,.08),transparent 60%),#fff;
        animation:mirror-splash 5s ease forwards}}
      @keyframes mirror-splash{{0%{{opacity:0}}10%{{opacity:1}}90%{{opacity:1}}100%{{opacity:0;visibility:hidden}}}}
      #mirror-splash .ms-card{{width:min(580px,100%);text-align:center;animation:mirror-rise .6s cubic-bezier(.2,.8,.2,1) both}}
      @keyframes mirror-rise{{from{{transform:translateY(14px) scale(.98)}}to{{transform:none}}}}
      #mirror-splash .ms-logo{{width:84px;height:84px;margin:0 auto 18px;padding:15px;border-radius:24px;background:#fff;
        box-shadow:0 18px 40px -16px rgba(255,106,10,.55),0 0 0 6px rgba(255,106,10,.10);animation:mirror-pulse 2s ease-in-out infinite}}
      @keyframes mirror-pulse{{0%,100%{{box-shadow:0 18px 40px -16px rgba(255,106,10,.55),0 0 0 6px rgba(255,106,10,.10)}}
        50%{{box-shadow:0 18px 40px -16px rgba(255,106,10,.55),0 0 0 12px rgba(255,106,10,.04)}}}}
      #mirror-splash .ms-logo svg{{width:100%;height:100%;display:block}}
      #mirror-splash h1{{margin:0;font-size:34px;line-height:1.15;font-weight:800;letter-spacing:-.6px}}
      #mirror-splash .ms-sub{{display:inline-block;margin:10px 0 0;padding:4px 12px;border-radius:99px;font-size:13px;font-weight:600;color:#FF6A0A;
        background:rgba(255,106,10,.08);border:1px solid rgba(255,106,10,.22)}}
      #mirror-splash .ms-desc{{margin:16px auto 0;max-width:480px;font-size:14px;color:rgba(28,20,14,.66)}}
      #mirror-splash .ms-zh{{margin:6px auto 0;max-width:470px;font-size:12.5px;color:rgba(28,20,14,.5)}}
      #mirror-splash h2{{margin:22px 0 10px;font-size:11px;font-weight:700;letter-spacing:1.4px;text-transform:uppercase;color:rgba(28,20,14,.45)}}
      #mirror-splash ul{{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;justify-content:center;gap:6px}}
      #mirror-splash li{{padding:4px 11px;border-radius:99px;font-size:12px;font-weight:600;background:rgba(255,106,10,.07);
        border:1px solid rgba(255,106,10,.18)}}
      #mirror-splash .ms-bar{{height:4px;width:200px;margin:26px auto 0;border-radius:99px;background:rgba(255,106,10,.15);overflow:hidden}}
      #mirror-splash .ms-bar i{{display:block;height:100%;width:100%;background:#FF6A0A;border-radius:inherit;transform-origin:left;
        animation:mirror-load 4.5s cubic-bezier(.4,0,.2,1) forwards}}
      @keyframes mirror-load{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
      #mirror-splash .ms-actions{{display:flex;justify-content:center;gap:8px;margin:22px 0 0;flex-wrap:wrap}}
      #mirror-splash .ms-btn{{display:inline-flex;align-items:center;gap:8px;height:38px;padding:0 16px;border-radius:99px;
        font-size:13px;font-weight:600;text-decoration:none;transition:transform .15s,box-shadow .15s,background .15s}}
      #mirror-splash .ms-btn svg{{width:18px;height:18px;flex:none}}
      #mirror-splash .ms-gh{{background:#1c140e;color:#fff;box-shadow:0 8px 20px -10px rgba(28,20,14,.6)}}
      #mirror-splash .ms-gh:hover{{transform:translateY(-1px);box-shadow:0 12px 24px -10px rgba(28,20,14,.7)}}
      #mirror-splash .ms-fw{{color:#FF6A0A;border:1px solid rgba(255,106,10,.45)}}
      #mirror-splash .ms-fw:hover{{background:rgba(255,106,10,.08);border-color:#FF6A0A}}
      #mirror-splash .ms-btn:active{{transform:translateY(0) scale(.98)}}
      #mirror-splash .ms-btn:focus-visible{{outline:2px solid #FF6A0A;outline-offset:3px}}
      #mirror-splash .ms-foot{{margin:16px 0 0;font-size:12px;color:rgba(28,20,14,.5)}}
      #mirror-splash .ms-visits{{display:inline-flex;align-items:center;gap:6px;min-height:20px;line-height:20px;margin:6px 0 0;font-size:12px;
        font-weight:600;color:#FF6A0A;opacity:0;transform:translateY(4px);transition:opacity .8s ease,transform .8s ease}}
      #mirror-splash .ms-visits.is-on{{opacity:1;transform:none}}
      #mirror-badge .mb-visits:not([hidden]){{animation:mirror-in .5s ease both}}
      @keyframes mirror-in{{from{{opacity:0;transform:translateY(3px)}}to{{opacity:1;transform:none}}}}
      #mirror-splash .ms-visits::before{{content:"";width:6px;height:6px;border-radius:50%;background:#FF6A0A}}
      @media (prefers-reduced-motion:reduce){{#mirror-splash .ms-card,#mirror-splash .ms-bar i,#mirror-splash .ms-logo{{animation:none}}}}
    </style>
    <div id="mirror-splash" role="status" aria-label="Loading GANSS Web Driver">
      <main class="ms-card">
        <div class="ms-logo">{LOGO_SVG}</div>
        <h1>GANSS Web Driver</h1>
        <p class="ms-sub">Community Mirror By Revenger</p>
        <p class="ms-desc">Configure any GANSS keyboard in Chrome or Edge over USB: key remapping, RGB lighting,
        macros, advanced keys like rapid trigger, DKS and SOCD, the TFT screen, profiles and firmware updates.</p>
        <p class="ms-zh" lang="zh-CN">{DESCRIPTION_ZH}</p>
        <h2>Supported GANSS keyboards</h2>
        <ul>{chips}<li>All other GANSS models</li></ul>
        <div class="ms-bar" aria-hidden="true"><i></i></div>
        <div class="ms-actions">
          <a class="ms-btn ms-gh" href="{REPO_URL}" target="_blank" rel="noopener">{GITHUB_SVG}View on GitHub</a>
          <a class="ms-btn ms-fw" href="{REPO_URL}/tree/main/firmware" target="_blank" rel="noopener">GANSS Firmware Download</a>
        </div>
        <p class="ms-foot">Not affiliated with GANSS</p>
        <p class="ms-visits" id="ms-visits" aria-live="polite"></p>
        <noscript><p>Turn on JavaScript to use the GANSS driver.</p></noscript>
      </main>
    </div>
    <script>
      setTimeout(function () {{ var s = document.getElementById("mirror-splash"); if (s) s.remove(); }}, 5000);
    </script>
    {APP_END}"""


def patch(html: str, root: Path = Path(".")) -> str:
    html = strip(strip(html, HEAD_START, HEAD_END), BODY_START, BODY_END)
    html = re.sub(r"\s*" + re.escape(APP_START) + r".*?" + re.escape(APP_END), "", html, flags=re.S)
    html = re.sub(r'<div id="app">\s*</div>', '<div id="app"></div>', html, count=1)
    html = re.sub(r"<body([^>]*)>", lambda m: f"<body{m.group(1)}>\n    {seo_content(models(root))}", html, count=1)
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
    {
        "name": "Title Case: Shortcut Command",
        "find": r'="shortcut command"',
        "repl": r'="Shortcut Command"',
        "done": r'="Shortcut Command"',
        "multi": True,
    },
    {
        "name": "Title Case: Wired Connection",
        "find": r'"wired-connect":"Wired connection"',
        "repl": r'"wired-connect":"Wired Connection"',
        "done": r'"wired-connect":"Wired Connection"',
        "multi": True,
    },
    {
        # Macro ("Shortcut Command") menu icon: a repeat symbol instead of the settings window.
        "name": "Shortcut Command icon",
        "find": r'("i-svg:macro-icon",)"i-carbon:gui-management"',
        "repl": r'\1"i-material-symbols:event-repeat-sharp"',
        "done": r'"i-svg:macro-icon","i-material-symbols:event-repeat-sharp"',
        "multi": True,
    },
    {
        # Load GANSS's logo, keyboard pictures and presets from this site (/remote/...).
        # tools/mirror_remote.py stores copies; vercel.json forwards the rest to GANSS.
        "name": "local copy of static.driveall.cn",
        "find": r"https://static\.driveall\.cn/static/",
        "repl": r"/remote/static/",
        "done": r"`/remote/static/",
        "multi": True,
    },
    {
        "name": "local copy of config.driveall.cn",
        "find": r"`https://config\.driveall\.cn(\$\{|/suppliers/)",
        "repl": r"`/remote/config\1",
        "done": r"`/remote/config(\$\{|/suppliers/)",
        "multi": True,
    },
    {
        "name": "local copy of the GANSS logo",
        "find": r'"https://cp\.driveall\.cn/logo/ganss/logo\.png"',
        "repl": r'"/remote/cp/logo/ganss/logo.png"',
        "done": r'"/remote/cp/logo/ganss/logo\.png"',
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


# Early visitors cached the assets as "immutable" for a year, so a changed file under
# the same name never reaches them. Every asset gets this tag in its name; change the
# tag to force every browser to download fresh copies.
CACHE_TAG = "m1"


def tag_assets(site: Path) -> None:
    assets = site / "assets"
    tag_re = re.compile(rf"-{CACHE_TAG}(\.[A-Za-z0-9]+)$")
    renames = {}
    for f in sorted(assets.iterdir()):
        if f.is_file() and not tag_re.search(f.name):
            new = f.with_name(f"{f.stem}-{CACHE_TAG}{f.suffix}")
            f.replace(new)  # a fresh official copy replaces the older tagged one
            renames[f.name] = new.name
    if not renames:
        print("assets already tagged")
        return
    pattern = re.compile("|".join(re.escape(n) for n in sorted(renames, key=len, reverse=True)))
    texts = [p for p in assets.iterdir() if p.suffix in (".js", ".css", ".html", ".json")] + [site / "index.html"]
    for t in texts:
        src = t.read_text(encoding="utf-8", errors="surrogateescape")
        out = pattern.sub(lambda m: renames[m.group(0)], src)
        if out != src:
            t.write_text(out, encoding="utf-8", errors="surrogateescape")
    print(f"tagged {len(renames)} assets with -{CACHE_TAG}")


if __name__ == "__main__":
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "index.html")
    path.write_text(patch(path.read_text(encoding="utf-8"), path.parent), encoding="utf-8")
    print("patched", path)
    if not patch_assets(path.parent / "assets"):
        print("::warning::Some driver fixes did not apply; check tools/patch_site.py")
    tag_assets(path.parent)
