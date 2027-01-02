<div align="center">

<a href="https://ganss-official.vercel.app"><img src="docs/cover.jpg" width="100%" alt="GANSS Web Driver community mirror by Revenger: remap keys and set the lights of GANSS keyboards at ganss-official.vercel.app"></a>

# GANSS Web Driver – Community Mirror · Revenger

**A Working Backup of the Official GANSS Web Driver (ganss.driveall.cn) for All GANSS Keyboard Models, So They Can Still Be Set Up if Official Support Ever Ends.**

[![Live site](https://img.shields.io/badge/Live-ganss--official.vercel.app-FF6A0A?style=for-the-badge&logo=vercel&logoColor=white)](https://ganss-official.vercel.app)
[![Firmware](https://img.shields.io/badge/Firmware-Latest-333?style=for-the-badge&logo=windows&logoColor=white)](firmware/)
[![Sync](https://img.shields.io/badge/Synced-monthly-2ea44f?style=for-the-badge&logo=githubactions&logoColor=white)](.github/workflows/sync-official.yml)

**[Open the Driver →](https://ganss-official.vercel.app)**

**English** · [简体中文](#简体中文)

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

Taken from the live mirror in light mode, with a keyboard connected over USB (wired connection shown in the top-left corner).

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

---

<a id="简体中文"></a>

<div align="center">

# GANSS 网页驱动 – 社区镜像 · Revenger

**官方 GANSS 网页驱动（ganss.driveall.cn）的可用备份，适用于所有 GANSS 键盘型号，即使官方停止支持也能继续设置键盘。**

**[打开驱动 →](https://ganss-official.vercel.app)**

[English](#ganss-web-driver--community-mirror--revenger) · **简体中文**

</div>

> [!NOTE]
> 这是一个**非官方社区镜像**，并非由 GANSS 制作、认可或提供支持。
> 驱动代码归 GANSS 所有。本镜像仅额外添加了：网站图标、页面标题/搜索标签、右下角的小徽章，以及[3 项小修复](#相对官方驱动的修复)，让键盘能被记住。
> 如需保修或官方支持，请访问 [ganss.driveall.cn](https://ganss.driveall.cn) 或联系 GANSS。

## 为什么有这个项目

每一款 GANSS 键盘都通过一个在浏览器中运行的网页驱动进行设置。如果该网站或其服务器下线，用户将失去改键、调整灯光或更新屏幕的唯一途径。
本仓库在 **[ganss-official.vercel.app](https://ganss-official.vercel.app)** 保留一份完整副本，并附带 Windows 固件升级程序，确保键盘始终可用。

## 截图

截图来自线上镜像，键盘通过 USB 连接（左上角显示有线连接）。

| 设备列表 | 自定义按键 |
| --- | --- |
| ![GANSS 网页驱动设备列表](docs/screenshots/home.png) | ![GANSS 网页驱动自定义按键](docs/screenshots/custom-keys.png) |
| **灯光** | **高级按键** |
| ![GANSS 网页驱动 RGB 灯光设置](docs/screenshots/lighting.png) | ![GANSS 网页驱动高级按键 SOCD](docs/screenshots/advanced-keys.png) |

## 支持的型号

✅ 官方网页驱动支持的**所有 GANSS 键盘**都可以在这里使用。这是同一个驱动，而不是只针对某一型号的精简版。
只需插入键盘并点击 **Add New Device**（添加新设备）。

## 功能

所有操作都通过 **WebHID** 在浏览器本地完成，与官方驱动完全一致：

- 🎹 **自定义按键** – 重新映射普通层和 Fn 层、鼠标键、媒体键和快捷键
- 🌈 **灯光** – RGB 灯效、亮度、速度、单键颜色、音乐律动和 GIF 灯效
- ⌨️ **宏** – 录制、编辑和分配宏
- ⚡ **高级按键** – 快速触发（Rapid Trigger）、DKS、MT、切换及其他磁轴功能（限支持的型号）
- 🖥️ **屏幕** – 向带 TFT 屏幕的键盘上传图片和动画
- 💾 **配置文件** – 切换和管理板载配置文件
- 🌍 **语言** – 与官方网站相同的语言选项

> 登录、社区分享、天气和在线固件检查依赖 GANSS 服务器，仅在其服务器运行时可用。所有与键盘通信的功能无需这些服务器也能使用。

## 使用方法

1. 在桌面版 **Google Chrome** 或 **Microsoft Edge** 中打开 **<https://ganss-official.vercel.app>**。Firefox 和 Safari 不支持 WebHID。
2. 使用 **USB 数据线**连接键盘（驱动不支持蓝牙和 2.4 GHz 连接）。
3. 点击 **Add New Device**（添加新设备），在浏览器弹窗中选择你的键盘，然后点击 **Connect**（连接）。

### 离线运行

```bash
git clone https://github.com/ItsIsmailRobin/ganss-official.git
cd ganss-official
npx serve -s .
```

然后在 Chrome 或 Edge 中打开 <http://localhost:3000>。任何支持单页回退的静态服务器都可以。

## 相对官方驱动的修复

每次同步后由 [`tools/patch_site.py`](tools/patch_site.py) 自动应用：

1. **键盘不再被遗忘。** 当部分数据包超时，官方代码会移除浏览器的 USB 授权并把你送回设备列表，需要重新添加键盘。镜像只会关闭连接，再次点击键盘即可重新连接。
2. **加载时自动重连。** 浏览器已授权的 GANSS 键盘会在页面加载时自动重连，即使已保存的“上次设备”被清除。
3. **更简洁、更流畅。** 键盘下方的面板与键盘同宽，灯效每行显示 4–5 个，菜单使用彩色极简图标，标签首字母大写。首次访问默认浅色模式（在设置中选择的主题会被保留），打开键盘时不再出现全屏加载动画（页面以淡入方式显示），底部留出额外空间，最后一排按键不会被遮挡。

## 固件

📦 **[固件存档 →](firmware/README.md)**：官方驱动提供的**所有 GANSS 型号**的每个固件文件，每月自动备份。GANSS 更换新版本时，旧版本也会保留。

最简单的更新方式是在驱动内进行：连接键盘并接受更新提示。镜像的 `update.json` 指向这些本地副本，因此即使 GANSS 服务器下线，固件更新仍可正常使用。

手动安装 Windows 升级程序（`.exe`）：用 USB 连接键盘，关闭所有正在使用驱动的标签页，然后运行该文件。校验值见 [`firmware/SHA256SUMS`](firmware/SHA256SUMS)。

## 镜像如何保持最新

GitHub Action（[`sync-official.yml`](.github/workflows/sync-official.yml)）在每月 1 日运行，也可随时通过 **Actions → Sync official driver → Run workflow** 手动运行：

1. [`tools/mirror_official.py`](tools/mirror_official.py) 下载当前官方网站及其使用的所有 JS/CSS 文件。
2. [`tools/mirror_firmware.py`](tools/mirror_firmware.py) 下载官方网站列出的所有型号的固件文件。
3. [`tools/mirror_remote.py`](tools/mirror_remote.py) 在 `remote/` 中保存 GANSS 标志、键盘图片和灯效预设的副本；尚未复制的内容会在 GANSS 服务器运行期间从其服务器获取。
4. [`tools/patch_site.py`](tools/patch_site.py) 重新应用网站图标、搜索标签、角落徽章和各项修复。
5. 提交更改后 Vercel 自动重新部署。

如果官方网站无法访问，则不会覆盖任何内容，最后一份可用副本将继续在线。

## 部署你自己的副本

将本仓库导入 [Vercel](https://vercel.com/new)，**不设置构建命令**，**根目录留空**。`vercel.json` 负责路由。任何支持单页回退的静态托管服务也都可以。

## 仓库结构

```text
├── index.html            # 官方应用入口（已修改：网站图标、标题、meta、徽章）
├── assets/               # 官方 JS、CSS 和 WASM 文件，未改动
├── favicon.svg / .ico    # 镜像网站图标
├── firmware/             # 所有型号的固件存档 + SHA256SUMS
├── remote/               # GANSS 标志、键盘图片和预设的本地副本
├── update.json           # 驱动使用的固件列表（指向本地副本）
├── tools/                # 镜像和修补脚本
├── docs/                 # 本 README 使用的截图和图片
├── robots.txt, sitemap.xml
└── vercel.json
```

## 常见问题

**这是官方 GANSS 驱动吗？**
它是官方驱动的副本。键盘相关代码完全相同，但本网站由社区运营，而非 GANSS。

**安全吗？**
驱动只会在你通过浏览器的 WebHID 授权弹窗选择设备后，才与键盘通信。你可以将 `assets/` 中的每个文件与官方网站进行对比。

**支持哪些键盘？**
官方网页驱动支持的所有 GANSS 型号，不限于某一款。

## 致谢

- 驱动和固件 © **GANSS**。所有商标归其各自所有者所有。
- 镜像、工具和维护由 **Revenger**（[@ItsIsmailRobin](https://github.com/ItsIsmailRobin)）完成，为社区而建，以防官方支持终止。

如果 GANSS 希望修改或移除此镜像，请[提交 issue](https://github.com/ItsIsmailRobin/ganss-official/issues)。

<details>
<summary><sub>Search Keywords</sub></summary>
<sub>

GANSS driver · GANSS web driver · GANSS driver download · GANSS software · GANSS keyboard software · GANSS keyboard driver · GANSS 驱动 · GANSS 键盘驱动 · GANSS 驱动下载 · GANSS 网页驱动 · GANSS 固件 · GANSS 固件升级 · GANSS 磁轴键盘 · GANSS 改键 · GANSS app · GANSS configurator · GANSS RGB software · GANSS macro software · GANSS firmware · GANSS firmware update · GANSS online driver · GANSS driver not working · GANSS driver alternative · GANSS driver backup · GANSS driver mirror · ganss.driveall.cn · ganss driveall · driveall driver · GANSS magnetic keyboard driver · GANSS hall effect keyboard · GANSS rapid trigger · GANSS TFT screen software · GANSS screen GIF upload · GS3101T-PRO driver · GS3101T PRO software · GS3101T-PRO firmware 1.19 · GS3075T driver · GANSS 2.4G dongle driver · GANSS wired keyboard setup · WebHID keyboard driver · keyboard configurator Chrome · keyboard remap online · GANSS all models

</sub>
</details>
