# GANSS Firmware Archive

Every firmware file the official GANSS web driver offers, for **all models**, backed up automatically
by [`tools/mirror_firmware.py`](../tools/mirror_firmware.py). Older versions are kept when GANSS replaces them.

**1 files · 2.1 MB · last checked 2026-12-13**

> The easiest way to update is inside the driver: open [ganss-official.vercel.app](https://ganss-official.vercel.app),
> connect your keyboard and accept the update prompt. It uses these same files.

| Model | Version | File | Size | Still Listed | SHA-256 |
| --- | --- | --- | --- | --- | --- |
| GS3101T-PRO | 1.19 | [`GS3101T-PRO_V1.19.exe`](ganss/20260826/GS3101T-PRO_V1.19.exe) | 2.1 MB | ✅ | `41fb6389bd6cbca3…` |

Full hashes are in [`SHA256SUMS`](SHA256SUMS). Check a file on Windows with:

```powershell
Get-FileHash .\<file> -Algorithm SHA256
```
