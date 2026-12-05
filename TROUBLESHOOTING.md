# Troubleshooting Guide (Android & GitHub Actions)

Common problems when running the 3D Video Factory from an Android phone and how to fix them.

## 1. GitHub Actions Job Failed in "Install" or "Download" Step
- **Cause:** Temporary network hiccup downloading Blender (`download.blender.org`) or Piper voices (`huggingface.co`).
- **Fix (Android Chrome):**
  1. Open the failed run in **Actions**.
  2. Tap **Re-run all jobs** (top right menu or button).
  3. Cached Blender and Piper files usually skip re-downloading on the next run.

## 2. "ConfigError" Validation Error Before Production
- **Cause:** `config/video_settings.json` has invalid JSON syntax (e.g., missing comma or quote) or an out-of-range value.
- **Fix:**
  - Ensure `resolution.width` and `resolution.height` are even numbers (e.g., `720` and `1280`).
  - Ensure `video_duration_sec` is between `5` and `180`.
  - Ensure `speech_speed` is between `0.5` and `2.0`.
  - Ensure `rendering_quality` is `"fast"`, `"medium"`, or `"high"`.

## 3. Video Rendering Takes Too Long or Times Out (45-Minute Limit)
- **Cause:** `high` quality or `1080x1920` resolution on a long `60s+` script exceeds free CPU rendering speed on GitHub Actions.
- **Fix:**
  - Keep `rendering_quality` on `"fast"` and resolution on `720x1280` (`24` fps) for quick 2–5 minute renders.
  - Keep `video_duration_sec` at `10` to `30` seconds for Shorts.
  - **Fallback Architecture:** If you need long 4K/high-sample Cycles renders, set `blender_engine` to `"BLENDER_WORKBENCH"` for ultra-fast stylized previews, or trigger `mode: script_and_voice_only` in GitHub Actions and render the `.blend` files on a free Colab/Kaggle GPU or home PC.

## 4. Voice Sounds Too Fast, Too Slow, or Mispronounces a Word
- **Fix:**
  - Adjust `"speech_speed"` in `config/video_settings.json` (`0.90` = slower and clearer, `1.05` = crisp Shorts pace, `1.20` = faster).
  - Or spell tricky acronyms phonetically in `script.md` (e.g., write `"A I"` instead of `"AI"`), then run the workflow with `mode: from_script_md`.

## 5. Edited `script.md` Was Ignored When Running Workflow
- **Cause:** Running `mode: full_pipeline` regenerates `script.md` from `video_topic`.
- **Fix:** When you edit `script.md` manually, select **`from_script_md`** in the **Mode** dropdown before tapping **Run workflow**.

## 6. Artifact ZIP Won't Play Directly on Android
- **Cause:** GitHub Actions wraps downloadable artifacts inside a `.zip` file.
- **Fix:**
  1. Download the `.zip` from **Artifacts** in Chrome.
  2. Open the **Files by Google** (or Samsung **My Files**) app → **Downloads**.
  3. Tap the `.zip` file and tap **Extract**.
  4. Open `final_video.mp4` inside the extracted folder.

## 7. No Sound or Subtitles Missing in `final_video.mp4`
- **Check:**
  1. Inspect `quality_report.json` inside the downloaded artifact ZIP.
  2. Confirm `"subtitles": { "enabled": true, "burn_in": true }` in `config/video_settings.json`.
  3. Make sure your Android phone media volume is turned up!
