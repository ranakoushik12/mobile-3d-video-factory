# Android Mobile Operating Manual (`workflow.md`)

Welcome! This manual is written for **Android smartphone users** using **Google Chrome**. You do **not** need a desktop computer, and you do **not** need to know Python, Blender, or GitHub coding.

---

## How the Automated 3D Video Factory Works

```mermaid
flowchart LR
  A["1. Enter Topic in Chrome"] --> B["2. GitHub Actions Starts"]
  B --> C["3. Research & Script (script.md)"]
  C --> D["4. Free Piper Voiceover (.wav)"]
  D --> E["5. Blender 3D Scenes & Animation"]
  E --> F["6. FFmpeg Mix + Subtitles (.mp4)"]
  F --> G["7. Download MP4 to Android"]
```

---

## A. How to Start a New Video Using an Android Phone

1. Open **Google Chrome** on your Android phone.
2. Go to your GitHub repository page (`https://github.com/YOUR_USERNAME/YOUR_REPO`).
3. Tap the **Actions** tab near the top (if the screen is narrow, tap the **⋯** or menu icon to see **Actions**).
4. Tap **Render 3D Video Factory** in the workflow list.
5. Tap the **Run workflow** button on the right.
6. Choose your **Style Mode**:
   - **`zack_d_films`**: Character Explainer Style (rigged 3D human + full 3D environments in Blender Cycles).
   - **`non_character`**: Non-Character Style (Obsidian Lab mechanisms/waves in Three.js WebGL).
7. Choose **Quality Profile** (`preview` for fast 540x960 mobile checks, or `production` for full 1080x1920).
8. Type your topic in the **Video topic** box (for example: `Why Your Ears Pop On An Airplane`).
9. Leave everything else as default, then tap the green **Run workflow** button.

---

## B. How to Change the Video Topic Without Touching Python Code

You have **two easy ways** from your phone:

### Option 1: Quick Topic Box (Fastest — No File Editing)
- When tapping **Run workflow** under **Actions**, simply type your new topic in **Video topic**.

### Option 2: Save a Permanent Default Topic in `config/video_settings.json`
1. Open the repository in Chrome and tap the **`config`** folder.
2. Tap **`video_settings.json`**.
3. Tap the **Pencil (Edit)** icon in the top-right corner of the file view.
4. Find the line:
   ```json
   "video_topic": "Why You Can't Tickle Yourself",
   ```
5. Change only the words inside the quotes to your new topic.
6. Tap **Commit changes…** → **Commit changes** at the top right.

---

## C. How to Modify the Generated Script

If you want to customize the exact narration sentences before rendering:

1. Run the workflow once with **Mode** set to **`script_and_voice_only`** (fast — takes ~1 minute), OR download `script.md` from a previous run's Artifacts.
2. In your GitHub repo in Chrome, tap **`script.md`**.
3. Tap the **Pencil (Edit)** icon.
4. Find the `- **Narration Sentence:** "..."` line under each scene and edit the text inside the quotes.
5. Keep the quotes `"..."` intact and do not delete the `- **Narration Sentence:**` label.
6. Tap **Commit changes…** → **Commit changes**.

---

## D. How to Regenerate the Voiceover

After editing `script.md` (or changing `"tts_voice"` / `"speech_speed"` in `config/video_settings.json`):

1. Tap **Actions** → **Render 3D Video Factory** → **Run workflow**.
2. Set **Mode** to:
   - **`from_script_md`** (if you edited `script.md` and want a full video with your new voiceover), **OR**
   - **`script_and_voice_only`** (if you only want to test the new voiceover `.wav` quickly without waiting for 3D rendering).
3. Tap **Run workflow**.

---

## E. How to Start a Rendering Job

1. Open **Actions** in Chrome.
2. Select **Render 3D Video Factory**.
3. Tap **Run workflow**.
4. Choose:
   - **Mode:** `full_pipeline` (automatic research → script → voice → 3D → MP4) or `from_script_md` (uses your edited `script.md`).
   - **Render quality preset:** `fast` (recommended for quick mobile runs), `medium`, or `high`.
5. Tap the green **Run workflow** button.

---

## F. How to Monitor Rendering Progress

1. Right after starting a job, refresh the **Actions** page in Chrome (pull down to refresh).
2. You will see a yellow spinning dot next to **Render 3D Video Factory**.
3. Tap the running job title → tap **produce-video** to watch each live step:
   - `Install Python dependencies`
   - `Install Blender 4.2.3 LTS`
   - `Run 3D Video Factory Pipeline` (shows step 1 through step 11)
4. When finished, the yellow spinner turns into a **green checkmark** (usually 2–5 minutes for a 10–15 second `fast` Short).

---

## G. How to Find the Finished MP4

1. Tap the completed green-checkmark run in **Actions**.
2. Scroll down past the job box to the **Artifacts** section at the bottom of the Summary page.
3. You will see an artifact named **`rendered-video-run-XX`**.

---

## H. How to Download the MP4 onto Android

1. Tap **`rendered-video-run-XX`** in the **Artifacts** section (you must be signed into GitHub in Chrome).
2. Chrome downloads a `.zip` file to your phone's **Downloads** folder.
3. Open **Files by Google** (or Samsung **My Files**) on your Android phone.
4. Go to **Downloads** → tap **`rendered-video-run-XX.zip`** → tap **Extract**.
5. Open the extracted folder and tap **`final_video.mp4`** to watch or share it!

---

## I. How to Regenerate a Failed Video

1. Tap the red **X** workflow run in **Actions**.
2. Tap **Re-run jobs** → **Re-run all jobs** in the top right.
3. If it failed because a setting in `config/video_settings.json` was invalid, tap the red step to read the error message, fix `config/video_settings.json` using the **Pencil** icon, and start a fresh **Run workflow**.

---

## J. How to Troubleshoot Common Errors

- **Error in `ConfigError`:** You probably missed a comma or quote in `config/video_settings.json`. Check that every line except the last in a `{ ... }` block ends with a comma.
- **Job timed out:** Your video was too long or quality was set to `high`. Switch `rendering_quality` to `fast` and keep `video_duration_sec` between `10` and `30`.
- **Voice download failed:** Temporary Hugging Face hiccup — tap **Re-run all jobs**.
- See [`TROUBLESHOOTING.md`](TROUBLESHOOTING.md) for more fixes.

---

## K. How to Manage the GitHub Repository from Chrome on Android

- **Switch to Desktop Site (when needed):** If a button is hidden on a narrow phone screen, tap Chrome's **⋮** (three dots) menu → check **Desktop site**.
- **View/Edit any file:** Tap the filename (like `config/video_settings.json` or `script.md`) → tap the **Pencil icon** → edit → tap **Commit changes**.
- **View Past Renders:** Open **Actions** → tap any previous run from the last 14 days to re-download its Artifact ZIP.

---

## L. How to Use GitHub Actions Through Its Mobile Browser Interface

1. Bookmark this direct link in Chrome on your Android home screen:
   `https://github.com/YOUR_USERNAME/YOUR_REPO/actions/workflows/render.yml`
2. Whenever you want a new 3D video:
   - Open your bookmark
   - Tap **Run workflow**
   - Type a topic
   - Wait for the green checkmark
   - Scroll to **Artifacts** and download!
