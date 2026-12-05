"""Renders animated Blender scenes to PNG frames and encodes per-scene MP4 clips."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

from src.config_loader import PROJECT_ROOT, load_config
from src.generate_scenes import BLENDER_SCRIPT, SCENES_DIR, find_blender_executable
from src.synchronize_audio import OUTPUT_SCENE_TIMINGS

FRAMES_ROOT = PROJECT_ROOT / "output" / "frames"
CLIPS_DIR = PROJECT_ROOT / "output" / "clips"


def _encode_frames_to_clip(frames_dir: Path, clip_path: Path, fps: int) -> None:
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        raise FileNotFoundError("ffmpeg executable not found in PATH.")

    clip_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ffmpeg_bin,
        "-y",
        "-framerate",
        str(fps),
        "-i",
        str(frames_dir / "frame_%05d.png"),
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-crf",
        "18",
        "-preset",
        "veryfast",
        str(clip_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0 or not clip_path.exists():
        raise RuntimeError(f"FFmpeg clip encoding failed:\n{proc.stderr}")


def render_all_scenes(cfg: dict[str, Any] | None = None) -> list[Path]:
    """Render each animated .blend file on CPU and encode to an H.264 clip."""
    cfg = cfg or load_config()
    if not OUTPUT_SCENE_TIMINGS.exists():
        raise FileNotFoundError("Missing output/scene_timings.json. Run synchronize_audio.py first.")

    blender_bin = find_blender_executable()
    timings = json.loads(OUTPUT_SCENE_TIMINGS.read_text(encoding="utf-8"))
    width = int(cfg["resolution"]["width"])
    height = int(cfg["resolution"]["height"])
    fps = int(cfg["fps"])
    quality = cfg["rendering_quality"]
    engine = cfg["blender_engine"]

    clips: list[Path] = []
    for scene in timings["scenes"]:
        idx = int(scene["scene_number"])
        anim_blend = SCENES_DIR / f"scene_{idx:02d}_anim.blend"
        if not anim_blend.exists():
            raise FileNotFoundError(f"Missing animated scene {anim_blend}. Run animate_scenes.py first.")

        frames_dir = FRAMES_ROOT / f"scene_{idx:02d}"
        if frames_dir.exists():
            shutil.rmtree(frames_dir)
        frames_dir.mkdir(parents=True, exist_ok=True)

        print(
            f"[render_video] Rendering scene {idx} ({scene['frame_count']} frames, "
            f"{width}x{height}, {engine}/{quality})...",
            flush=True,
        )
        cmd = [
            blender_bin,
            "-b",
            str(anim_blend),
            "-P",
            str(BLENDER_SCRIPT),
            "--",
            "render",
            "--frames-dir",
            str(frames_dir),
            "--quality",
            quality,
            "--engine",
            engine,
            "--width",
            str(width),
            "--height",
            str(height),
            "--fps",
            str(fps),
        ]

        tail_lines: list[str] = []
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )
        assert proc.stdout is not None
        for line in proc.stdout:
            clean = line.rstrip()
            tail_lines.append(clean)
            if len(tail_lines) > 40:
                tail_lines.pop(0)
            if "Saved:" in clean or "Error" in clean or "Time:" in clean and "Remaining:" not in clean and "Updating" not in clean and "Synchronizing" not in clean:
                print(f"  [scene {idx}] {clean}", flush=True)
        returncode = proc.wait()

        pngs = sorted(frames_dir.glob("frame_*.png"))
        if returncode != 0 or len(pngs) < int(scene["frame_count"]):
            raise RuntimeError(
                f"Blender render failed for scene {idx} (rendered {len(pngs)}/{scene['frame_count']}):\n"
                + "\n".join(tail_lines)
            )

        clip_path = CLIPS_DIR / f"scene_{idx:02d}.mp4"
        _encode_frames_to_clip(frames_dir, clip_path, fps)
        clips.append(clip_path)

    return clips


def main() -> None:
    cfg = load_config()
    clips = render_all_scenes(cfg)
    print(f"[render_video] Rendered {len(clips)} scene clips.")


if __name__ == "__main__":
    main()
