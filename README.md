# Mobile-First Automated 3D Video Factory

Generate complete, voice-synchronized 3D explainer Shorts (`9:16` MP4 with burned-in captions) directly from your Android phone using **free open-source tools**:

- **Research:** Free zero-key Wikipedia REST + DuckDuckGo Instant Answer APIs (`src/research.py`)
- **Script Generation:** Automatic 1-to-1 scene-mapped narration & visual direction (`src/generate_script.py` → `script.md`)
- **Free Offline TTS:** `piper-tts` (`OHF-Voice/piper1-gpl`, `GPL-3.0-or-later`) running locally on CPU with CC0 voice `en_US-joe-medium` (`src/generate_voice.py`)
- **3D Scene Generation & Animation:** Headless **Blender 4.2.3 LTS** Python (`blender/scene_builder.py`, `src/generate_scenes.py`, `src/animate_scenes.py`, `src/render_video.py`)
- **Video Assembly & Subtitles:** **FFmpeg** H.264/AAC assembly + procedural transition SFX + styled `.ass`/`.srt` captions (`src/generate_subtitles.py`, `src/assemble_video.py`)
- **Quality Verification:** Automated `ffprobe` & audio-level checks (`src/quality_check.py`)
- **Mobile Cloud Runner:** GitHub Actions CPU workflow (`.github/workflows/render.yml`) + mobile controller UI (`dashboard/index.html`)

## Two Selectable Video Setups (`style_mode`)

1. **`non_character` (Non-Character Style — Obsidian Kinetic Lab):**
   - Generates scripts without human characters and renders via `web_renderer/` (`THREEJS_WEBGL`) with sculpted devices, colliding 3D waves, and glassmorphic telemetry HUDs.
2. **`zack_d_films` (Character Explainer Style — Blender Cycles + Rigged Human + Full Environments):**
   - Builds and reuses `assets/characters/hero_character.blend` (`blender/character_rig.py` — sculpted face, expressive eyes, eyelids, eyebrows, 5-finger hands, layered clothes, skeletal rig, and facial shape keys).
   - Generates story-matched 3D environments (`blender/environments.py` — `airplane_cabin`, `modern_room`, `anatomical_interior`, `space_cosmos`, `historical_courtyard`) with DOF, Cycles lighting, and Compositor glare.
   - Supports **`preview`** (`540x960`, `24 fps`, `16` samples) and **`production`** (`1080x1920`, `30 fps`, `48` samples) profiles, plus **`src/kaggle_runner.py`** for Cycles GPU (`CUDA`/`OptiX`) rendering on Kaggle.

## Project Structure

```text
.
├── .github/workflows/render.yml   # Cloud CPU render pipeline via workflow_dispatch
├── blender/scene_builder.py       # Procedural 3D studio stage, models, lights, camera & keyframes
├── config/video_settings.json     # No-code settings editable in GitHub mobile browser
├── dashboard/index.html           # Optional mobile web dashboard (GitHub Pages / local HTML)
├── src/
│   ├── config_loader.py           # Strict config validator + workflow env overrides
│   ├── research.py                # Free topic research & source collector
│   ├── generate_script.py         # Generates output/script_data.json & script.md
│   ├── generate_voice.py          # Free Piper TTS WAV synthesizer + duration metadata
│   ├── synchronize_audio.py       # Aligns exact frame counts to audio durations
│   ├── generate_subtitles.py      # Creates subtitles.srt and styled subtitles.ass
│   ├── generate_scenes.py         # Builds .blend files via Blender headless
│   ├── animate_scenes.py          # Keyframes camera & 3D motion per scene
│   ├── render_video.py            # Renders CPU PNG frames -> per-scene H.264 clips
│   ├── assemble_video.py          # Stitches clips, mixes SFX + voice, burns captions -> MP4
│   ├── quality_check.py           # Verifies codecs, resolution, audio loudness, and sync
│   └── run_pipeline.py            # End-to-end 15-step production runner
├── workflow.md                    # Step-by-step Android Chrome user manual (Sections A–L)
├── script.md                      # Generated scene-by-scene 3D script
├── TROUBLESHOOTING.md             # Common errors and mobile fixes
├── LICENSES.md                    # Verified licenses for Piper TTS, voices, Blender & FFmpeg
└── requirements.txt               # Python dependencies
```

## Fallback Architecture (If Renders Exceed GitHub Actions CPU Limits)

Standard GitHub Actions `ubuntu-latest` runners use CPU-only hardware with a 6-hour maximum job limit (our workflow sets a 45-minute safety timeout).
- **Default setting (`720x1280`, `24 fps`, `rendering_quality: "fast"`, `10–30s`):** Renders cleanly on GitHub Actions CPU within a few minutes.
- **If you want longer 1080p/4K or high-sample Cycles renders:**
  1. Set `"blender_engine": "BLENDER_WORKBENCH"` in `config/video_settings.json` for ultra-fast stylized CPU rendering, **or**
  2. Run the workflow in `script_and_voice_only` mode on GitHub Actions, then run `generate_scenes.py` / `render_video.py` on a free GPU environment (such as Google Colab or Kaggle) or a desktop GPU.

## Quick Start on Android

Read [`workflow.md`](workflow.md) for simple step-by-step instructions from Google Chrome on your phone.
