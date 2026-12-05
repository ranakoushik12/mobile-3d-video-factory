"""Audio-to-scene timing synchronizer calculating exact frame ranges per scene."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from src.config_loader import PROJECT_ROOT, load_config
from src.generate_script import OUTPUT_SCRIPT_JSON
from src.generate_voice import OUTPUT_METADATA

OUTPUT_SCENE_TIMINGS = PROJECT_ROOT / "output" / "scene_timings.json"


def synchronize_audio(cfg: dict[str, Any] | None = None) -> dict[str, Any]:
    """Compute exact start/end timestamps and frame counts for every 3D scene."""
    cfg = cfg or load_config()
    if not OUTPUT_METADATA.exists():
        raise FileNotFoundError("Missing output/narration_metadata.json. Run generate_voice.py first.")
    if not OUTPUT_SCRIPT_JSON.exists():
        raise FileNotFoundError("Missing output/script_data.json. Run generate_script.py first.")

    meta = json.loads(OUTPUT_METADATA.read_text(encoding="utf-8"))
    script_data = json.loads(OUTPUT_SCRIPT_JSON.read_text(encoding="utf-8"))

    fps = int(cfg["fps"])
    total_duration = float(meta["total_duration_sec"])
    segments = meta["segments"]
    scenes = script_data["scenes"]

    if len(segments) != len(scenes):
        raise RuntimeError(
            f"Scene/narration mismatch: {len(scenes)} scenes vs {len(segments)} voice segments."
        )

    synchronized_scenes: list[dict[str, Any]] = []
    frame_cursor = 0

    for idx, (scene, seg) in enumerate(zip(scenes, segments)):
        target_end = total_duration if idx == len(segments) - 1 else float(seg["end_sec"])
        frame_end = max(frame_cursor + 12, int(round(target_end * fps)))
        frame_count = frame_end - frame_cursor
        exact_duration = frame_count / float(fps)

        synchronized_scenes.append(
            {
                **scene,
                "start_sec": round(frame_cursor / float(fps), 4),
                "end_sec": round(frame_end / float(fps), 4),
                "speech_end_sec": float(seg["speech_end_sec"]),
                "duration_sec": round(exact_duration, 4),
                "frame_start": 1,
                "frame_end": frame_count,
                "frame_count": frame_count,
                "global_frame_start": frame_cursor,
                "global_frame_end": frame_end,
            }
        )
        frame_cursor = frame_end

    timings_payload = {
        "fps": fps,
        "total_audio_duration_sec": total_duration,
        "total_video_duration_sec": round(frame_cursor / float(fps), 4),
        "total_frames": frame_cursor,
        "scenes": synchronized_scenes,
    }
    OUTPUT_SCENE_TIMINGS.write_text(json.dumps(timings_payload, indent=2), encoding="utf-8")
    return timings_payload


def main() -> None:
    cfg = load_config()
    timings = synchronize_audio(cfg)
    print(
        f"[synchronize_audio] Scenes: {len(timings['scenes'])} | "
        f"Total frames: {timings['total_frames']} ({timings['total_video_duration_sec']:.2f}s @ {timings['fps']}fps)"
    )


if __name__ == "__main__":
    main()
