"""Back up every firmware file the official GANSS driver offers, for all models.

The official site lists its firmware in /update.json (one entry per model with
`file_name`, `productName`, `v`, ...). This script:

1. downloads that list and every firmware file in it into this repo,
2. writes a local /update.json whose `file_name` points at the local copies, so
   the mirror's built-in firmware update keeps working if GANSS goes offline,
3. keeps every version it has ever seen in firmware/catalog.json and rebuilds
   firmware/README.md and firmware/SHA256SUMS from it.

If the official list can't be fetched, nothing is changed.
"""
import hashlib
import json
import os
import posixpath
import sys
import time
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

BASE = "https://ganss.driveall.cn/"
UA = {"User-Agent": "Mozilla/5.0 (GANSS community mirror)"}
MAX_BYTES = 95 * 1024 * 1024  # GitHub refuses files over 100 MB
ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
FW = ROOT / "firmware"
CATALOG = FW / "catalog.json"


def fetch(url: str, tries: int = 3) -> bytes:
    for attempt in range(1, tries + 1):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except Exception as exc:  # network errors are retried, then raised
            if attempt == tries:
                raise
            print(f"retry {attempt} {url}: {exc}")
            time.sleep(3 * attempt)
    raise RuntimeError("unreachable")


def local_path_for(file_name: str) -> tuple[str, str, bool]:
    """Return (download URL, repo-relative path, is_absolute) for a file_name."""
    if file_name.lower().startswith(("http://", "https://")):
        url = file_name
        path = urllib.parse.urlparse(url).path.lstrip("/")
        if path.startswith("device_firmware/"):
            path = path[len("device_firmware/"):]
        rel = "firmware/" + path
        absolute = True
    else:
        # The driver fetches these from its own origin (/<file_name>). They are
        # stored in firmware/ and vercel.json maps the root URL onto that folder.
        name = file_name.lstrip("/")
        url = urllib.parse.urljoin(BASE, urllib.parse.quote(name))
        rel = "firmware/" + name
        absolute = False
    rel = posixpath.normpath(urllib.parse.unquote(rel))
    if rel.startswith("../") or rel.startswith("/") or rel in (".", ""):
        raise ValueError(f"unsafe path: {file_name!r}")
    return url, rel, absolute


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def human(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024
    return str(n)


def main() -> int:
    try:
        entries = json.loads(fetch(urllib.parse.urljoin(BASE, "update.json")))
    except Exception as exc:
        print(f"::warning::Could not read the official firmware list, keeping the current copy: {exc}")
        return 0
    if not isinstance(entries, list):
        print("::warning::Official update.json is not a list, keeping the current copy")
        return 0

    catalog = json.loads(CATALOG.read_text(encoding="utf-8")) if CATALOG.exists() else {}
    today = date.today().isoformat()
    local_entries, failed = [], 0

    for entry in entries:
        if not isinstance(entry, dict) or not entry.get("file_name"):
            local_entries.append(entry)
            continue
        out = dict(entry)
        try:
            url, rel, absolute = local_path_for(str(entry["file_name"]))
            dest = ROOT / rel
            if not dest.exists() or dest.stat().st_size == 0:
                data = fetch(url)
                if len(data) > MAX_BYTES:
                    raise ValueError(f"{len(data)} bytes is too large for GitHub")
                dest.parent.mkdir(parents=True, exist_ok=True)
                tmp = dest.with_suffix(dest.suffix + ".part")
                tmp.write_bytes(data)
                os.replace(tmp, dest)
                print(f"saved {rel} ({human(len(data))})")
            else:
                print(f"have  {rel}")
            # Relative names are fetched from the site's own origin by the driver,
            # so they keep their path. Absolute ones now point at the local copy.
            if absolute:
                out["file_name"] = "/" + rel
            out["officialFileName"] = entry["file_name"]
            info = catalog.get(rel, {})
            catalog[rel] = {
                "productName": entry.get("productName", ""),
                "productId": entry.get("productId", ""),
                "version": str(entry.get("v", "")),
                "official": url,
                "size": dest.stat().st_size,
                "sha256": sha256(dest),
                "firstSeen": info.get("firstSeen", today),
                "lastListed": today,
            }
        except Exception as exc:
            failed += 1
            print(f"::warning::Firmware not backed up ({entry.get('productName')} v{entry.get('v')}): {exc}")
            out = dict(entry)  # keep the official link so updates still work while GANSS is up
        local_entries.append(out)

    (ROOT / "update.json").write_text(json.dumps(local_entries, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    FW.mkdir(exist_ok=True)
    CATALOG.write_text(json.dumps(dict(sorted(catalog.items())), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_index(catalog, today)
    print(f"models listed: {len(entries)}, files kept: {len(catalog)}, failed: {failed}")
    return 0


def write_index(catalog: dict, today: str) -> None:
    rows = sorted(catalog.items(), key=lambda kv: (kv[1]["productName"].lower(), kv[1]["version"], kv[0]))
    (FW / "SHA256SUMS").write_text(
        "".join(f"{info['sha256']}  {Path(rel).relative_to('firmware') if rel.startswith('firmware/') else '../' + rel}\n"
                for rel, info in rows),
        encoding="utf-8",
    )
    total = sum(info["size"] for _, info in rows)
    lines = [
        "# GANSS Firmware Archive",
        "",
        "Every firmware file the official GANSS web driver offers, for **all models**, backed up automatically",
        "by [`tools/mirror_firmware.py`](../tools/mirror_firmware.py). Older versions are kept when GANSS replaces them.",
        "",
        f"**{len(rows)} files · {human(total)} · last checked {today}**",
        "",
        "> The easiest way to update is inside the driver: open [ganss-official.vercel.app](https://ganss-official.vercel.app),",
        "> connect your keyboard and accept the update prompt. It uses these same files.",
        "",
        "| Model | Version | File | Size | Still Listed | SHA-256 |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for rel, info in rows:
        link = rel[len("firmware/"):] if rel.startswith("firmware/") else "../" + rel
        listed = "✅" if info.get("lastListed") == today else f"until {info.get('lastListed', '?')}"
        lines.append(
            f"| {info['productName'] or '—'} | {info['version'] or '—'} | [`{Path(rel).name}`]({urllib.parse.quote(link)}) "
            f"| {human(info['size'])} | {listed} | `{info['sha256'][:16]}…` |"
        )
    lines += ["", "Full hashes are in [`SHA256SUMS`](SHA256SUMS). Check a file on Windows with:", "",
              "```powershell", "Get-FileHash .\\<file> -Algorithm SHA256", "```", ""]
    (FW / "README.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
