# Licenses & Attribution

This repository uses 100% free, open-source software and zero paid APIs. Below is the verified license breakdown for every major component.

## 1. Repository Source Code
- **Code in `src/`, `blender/`, `dashboard/`, `config/`, and documentation:** MIT License.

## 2. Text-to-Speech Engine (`piper-tts`)
- **Engine:** `piper-tts` (`>=1.8.0,<2.0.0`) maintained by the Open Home Foundation (`OHF-Voice/piper1-gpl`).
- **License:** **GNU General Public License v3.0 or later (`GPL-3.0-or-later`)**.
- **Runtime:** Runs 100% locally on CPU via **ONNX Runtime** (**MIT License**) and `pathvalidate` (**MIT License**). No API key, subscription, or cloud fee is required.

## 3. Piper Voice Models (`rhasspy/piper-voices`)
Voice models are downloaded on demand during build/CI into `assets/voices/` (not committed directly to Git). Each voice carries its dataset's license:

| Voice ID | Language | Quality | Dataset License | Commercial Use Notes |
| --- | --- | --- | --- | --- |
| `en_US-joe-medium` *(default)* | US English (Male) | Medium (22,050 Hz) | **CC0 (Public Domain)** | Free for any personal or commercial use |
| `en_US-libritts_r-medium` | US English (Multi) | Medium (22,050 Hz) | **CC BY 4.0** | Free with attribution |
| `en_US-lessac-medium` | US English (Female) | Medium (22,050 Hz) | **Blizzard 2013 License** | Check Blizzard 2013 terms (research/non-commercial) |
| `en_US-ryan-medium` | US English (Male) | Medium (22,050 Hz) | **CC BY-NC-SA 4.0** | Non-commercial share-alike only |
| `en_US-amy-medium` | US English (Female) | Medium (22,050 Hz) | **Hi-Fi TTS / Mimic3 terms** | See Hugging Face model card |

> **Default Choice:** `en_US-joe-medium` is configured by default because its dataset is **CC0 (Public Domain)**.

## 4. 3D Engines (Blender & Three.js WebGL)
- **Blender `4.2.3 LTS`:** **GNU General Public License v2.0 or later (`GPL-2.0-or-later` / `GPL-3.0`)**.
- **Three.js (`web_renderer/vendor/three.module.js`):** **MIT License**.
- **Playwright / Chromium:** **Apache 2.0** (Playwright) / **BSD-3-Clause** (Chromium).
- Rendered `.mp4` / `.png` outputs created from your original scripts/scenes belong to you.

## 5. Video & Audio Processing (FFmpeg)
- **Software:** FFmpeg (`libx264`, `aac`, `libass` subtitle rendering).
- **License:** **LGPL-2.1-or-later / GPL-2.0-or-later** depending on system build flags on Ubuntu (`apt-get install ffmpeg`).

## 6. 3D Character & Prop Assets (Downloaded On Demand)
- **`CesiumMan.glb`** (`KhronosGroup/glTF-Sample-Assets`): **CC BY 4.0** (courtesy of Cesium).
- **`Michelle.glb` / `Xbot.glb`** (`mrdoob/three.js` Mixamo examples): Royalty-free for rendered video output; raw `.glb` files are downloaded at runtime into `assets/models/` (gitignored) and not redistributed in the repository.

## 7. Public Research APIs
- **Wikipedia REST API & DuckDuckGo Instant Answer API:** Used free without API keys for factual background and source links. Wikipedia text is licensed under **CC BY-SA 4.0**; generated scripts synthesize original phrasing and include source links in `script.md`.
