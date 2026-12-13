<div align="center">

<img src="favicon.svg" width="88" alt="GANSS Web Driver Mirror logo">

# GANSS Web Driver – Community Mirror · Revenger

**A Working Backup of the Official GANSS Web Driver (ganss.driveall.cn) for All GANSS Keyboard Models, So They Can Still Be Set Up if Official Support Ever Ends.**

[![Live site](https://img.shields.io/badge/Live-ganss--official.vercel.app-FF6A0A?style=for-the-badge&logo=vercel&logoColor=white)](https://ganss-official.vercel.app)
[![Firmware](https://img.shields.io/badge/Firmware-Latest-333?style=for-the-badge&logo=windows&logoColor=white)](firmware/)
[![Sync](https://img.shields.io/badge/Synced-monthly-2ea44f?style=for-the-badge&logo=githubactions&logoColor=white)](.github/workflows/sync-official.yml)

**[Open the Driver →](https://ganss-official.vercel.app)**

</div>

> [!NOTE]
> This is an **Unofficial Community Mirror**. It is not made, endorsed or supported by GANSS.
> The driver code is GANSS's own. Added on top: the favicon, page title/search tags, a small corner badge, and [3 Small Fixes](#fixes-over-the-official-driver) so the keyboard is remembered.
> For warranty or official support, use [ganss.driveall.cn](https://ganss.driveall.cn) or contact GANSS.

---

## Why This Exists

Every GANSS keyboard model is configured through a web driver that runs in the browser. If that site or its servers ever go offline, owners would lose the only way to remap keys, change lighting or update the screen.
This repo keeps a full copy online at **[ganss-official.vercel.app](https://ganss-official.vercel.app)**, plus the Windows firmware updater, so the keyboard stays usable.

## Screenshots

Taken from the live mirror with a keyboard connected over USB (wired connection shown in the top-left corner).

| Device List | Custom Keys |
| --- | --- |
| ![GANSS web driver device list](docs/screenshots/home.png) | ![GANSS web driver custom keys remapping](docs/screenshots/custom-keys.png) |
| **Lighting** | **Advanced Keys** |
| ![GANSS web driver RGB lighting settings](docs/screenshots/lighting.png) | ![GANSS web driver advanced keys SOCD](docs/screenshots/advanced-keys.png) |


## Supported Models

✅ **All GANSS Keyboards** that the official web driver supports work here. It is the same driver, not a cut-down version for one model.
Just plug your keyboard in and click **Add New Device**.

## Features

Everything runs locally in the browser over **WebHID**, exactly like the official driver:

- 🎹 **Custom Keys** – remap the normal and Fn layers, mouse and media keys, shortcuts
- 🌈 **Lighting** – RGB effects, brightness, speed, per-key colors, music and GIF lighting
- ⌨️ **Macros** – record, edit and assign macros
- ⚡ **Advanced Keys** – rapid trigger, DKS, MT, toggle and other magnetic-switch features (on supported models)
- 🖥️ **Screen** – upload pictures and animations to keyboards with a TFT screen
- 💾 **Profiles** – switch and manage on-board profiles
- 🌍 **Languages** – same language options as the official site

> Login, community sharing, weather and the online firmware check use GANSS servers and only work while those servers are up. Everything that talks to the keyboard works without them.

## How to Use

1. Open **<https://ganss-official.vercel.app>** in **Google Chrome** or **Microsoft Edge** (desktop). Firefox and Safari do not support WebHID.
2. Connect the keyboard with a **USB Cable** (Bluetooth and 2.4 GHz are not supported by the driver).
3. Click **Add New Device**, pick your keyboard in the browser popup and press **Connect**.

### Run It Offline

```bash
git clone https://github.com/ItsIsmailRobin/ganss-official.git
cd ganss-official
npx serve -s .
```

Then open <http://localhost:3000> in Chrome or Edge. Any static server with a single-page fallback works.

## Fixes Over the Official Driver

Applied by [`tools/patch_site.py`](tools/patch_site.py) after every sync:

1. **Keyboard Is No Longer Forgotten.** When a few packets time out, the official code removes the browser's USB permission and sends you back to the device list, so you have to add the keyboard again. The mirror only closes the connection; click the keyboard again to reconnect.
2. **Auto-Reconnect on Load.** Any GANSS keyboard the browser already allowed reconnects on page load, even if the saved "last device" was cleared.
3. **Cleaner, Faster Feel.** Panels under the keyboard match its width, lighting effects sit 4–5 per row, the menu has colourful minimal icons, and labels use Title Case. Light mode by default for first-time visitors (a theme picked in Settings is kept), no full-screen loading spinner when opening a keyboard (pages fade in instead), and extra space at the bottom so the last row of keys is never cut off.

## Firmware

📦 **[Firmware Archive →](firmware/README.md)**: every firmware file the official driver offers, for **all GANSS models**, backed up automatically every month. Older versions are kept when GANSS replaces them.

The easiest way to update is inside the driver: connect your keyboard and accept the update prompt. The mirror's `update.json` points at these local copies, so firmware updates keep working even if GANSS's servers go offline.

To install a Windows updater (`.exe`) by hand: plug the keyboard in by USB, close every tab using the driver, then run the file. Hashes are in [`firmware/SHA256SUMS`](firmware/SHA256SUMS).

## How the Mirror Stays Up to Date

A GitHub Action ([`sync-official.yml`](.github/workflows/sync-official.yml)) runs on the 1st of every month, or any time from **Actions → Sync official driver → Run workflow**:

1. [`tools/mirror_official.py`](tools/mirror_official.py) downloads the current official site and every JS/CSS chunk it uses.
2. [`tools/mirror_firmware.py`](tools/mirror_firmware.py) downloads every firmware file listed by the official site, for all models.
3. [`tools/mirror_remote.py`](tools/mirror_remote.py) keeps copies of the GANSS logo, keyboard pictures and lighting presets in `remote/`; anything not copied yet is fetched from GANSS while their servers are up.
4. [`tools/patch_site.py`](tools/patch_site.py) re-applies the favicon, search tags, corner badge and fixes.
5. Changes are committed and Vercel redeploys.

If the official site is down, nothing is overwritten and the last working copy stays live.

## Deploy Your Own Copy

Import this repo into [Vercel](https://vercel.com/new) with **no build command** and the **root directory left empty**. `vercel.json` handles routing. Any other static host with a single-page fallback works too.

## Repo Layout

```text
├── index.html            # official app entry (patched: favicon, title, meta, badge)
├── assets/               # official JS, CSS and WASM chunks, unchanged
├── favicon.svg / .ico    # mirror favicon
├── firmware/             # firmware archive for all models + SHA256SUMS
├── remote/               # local copies of GANSS logo, keyboard pictures and presets
├── update.json           # firmware list used by the driver (points at local copies)
├── tools/                # mirror + patch scripts
├── docs/                 # screenshots and images for this README
├── robots.txt, sitemap.xml
└── vercel.json
```

## FAQ

**Is This the Official GANSS Driver?**
It is a copy of it. The keyboard code is identical, but this site is run by the community, not by GANSS.

**Is It Safe?**
The driver only talks to your keyboard through the browser's WebHID permission popup, and only after you pick the device. You can compare every file in `assets/` with the official site.

**Which Keyboards Work?**
All GANSS models that the official web driver supports. Nothing is limited to one model.

## Credits

- Driver and firmware © **GANSS**. All trademarks belong to their owners.
- Mirror, tooling and upkeep by **Revenger** ([@ItsIsmailRobin](https://github.com/ItsIsmailRobin)), made for the community in case official support ever ends.

If GANSS would like this mirror changed or removed, please [open an issue](https://github.com/ItsIsmailRobin/ganss-official/issues).

<details>
<summary><sub>Search Keywords</sub></summary>
<sub>

GANSS driver · GANSS web driver · GANSS driver download · GANSS software · GANSS keyboard software · GANSS keyboard driver · GANSS app · GANSS configurator · GANSS RGB software · GANSS macro software · GANSS firmware · GANSS firmware update · GANSS online driver · GANSS driver not working · GANSS driver alternative · GANSS driver backup · GANSS driver mirror · ganss.driveall.cn · ganss driveall · driveall driver · GANSS magnetic keyboard driver · GANSS hall effect keyboard · GANSS rapid trigger · GANSS TFT screen software · GANSS screen GIF upload · GS3101T-PRO driver · GS3101T PRO software · GS3101T-PRO firmware 1.19 · GS3075T driver · GANSS 2.4G dongle driver · GANSS wired keyboard setup · WebHID keyboard driver · keyboard configurator Chrome · keyboard remap online · GANSS all models

</sub>
</details>
