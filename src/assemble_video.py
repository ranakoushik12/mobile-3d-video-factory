"""FFmpeg video assembler: stitches rendered 3D scenes, mixes narration + SFX, burns captions."""

from __future__ import annotations

import json
import math
import shutil
import subprocess
import wave
from pathlib import Path
from typing import Any

import numpy as np

from src.config_loader import PROJECT_ROOT, load_config
from src.generate_subtitles import OUTPUT_ASS
from src.generate_voice import OUTPUT_WAV
from src.render_video import CLIPS_DIR
from src.synchronize_audio import OUTPUT_SCENE_TIMINGS

OUTPUT_FINAL_MP4 = PROJECT_ROOT / "output" / "final_video.mp4"


def _build_sfx_bed(timings: dict[str, Any], sample_rate: int, out_wav: Path) -> Path:
    """Synthesize a light quirky marimba/pluck bed (-13 dB under VO) + whip-pan whooshes."""
    total_sec = max(1.0, float(timings["total_audio_duration_sec"]))
    n_samples = int(round(total_sec * sample_rate))
    t = np.linspace(0.0, total_sec, n_samples, endpoint=False, dtype=np.float32)

    # Light quirky marimba/pluck pattern (C5 - E5 - G5 - A5) at 120 BPM (0.25s steps)
    bed = np.zeros(n_samples, dtype=np.float32)
    notes = [523.25, 659.25, 783.99, 880.0, 659.25, 783.99, 987.77, 783.99]
    step_sec = 0.25
    step_count = int(total_sec / step_sec) + 1
    for i in range(step_count):
        s_idx = int(i * step_sec * sample_rate)
        dur_s = min(int(0.22 * sample_rate), n_samples - s_idx)
        if dur_s <= 0:
            break
        lt = np.arange(dur_s, dtype=np.float32) / float(sample_rate)
        freq = notes[i % len(notes)]
        env = np.exp(-lt * 14.0)
        pluck = (np.sin(2.0 * math.pi * freq * lt) + 0.35 * np.sin(4.0 * math.pi * freq * lt)) * env
        bed[s_idx : s_idx + dur_s] += pluck * 0.045

    # Crisp whip-pan transition whooshes at scene cuts
    rng = np.random.default_rng(42)
    for scene in timings["scenes"][1:]:
        cut_sec = float(scene["start_sec"])
        whoosh_len = int(0.26 * sample_rate)
        start_idx = max(0, int(cut_sec * sample_rate) - whoosh_len // 2)
        end_idx = min(n_samples, start_idx + whoosh_len)
        count = end_idx - start_idx
        if count <= 10:
            continue
        env = np.hanning(count).astype(np.float32)
        noise = rng.normal(0.0, 1.0, size=count).astype(np.float32)
        kernel = np.ones(18, dtype=np.float32) / 18.0
        whoosh = np.convolve(noise, kernel, mode="same") * env * 0.16
        bed[start_idx:end_idx] += whoosh

    pcm = np.clip(bed * 32767.0, -32767.0, 32767.0).astype(np.int16)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())
    return out_wav


def assemble_video(cfg: dict[str, Any] | None = None) -> Path:
    """Combine scene clips, narration audio, SFX bed, and burned-in subtitles into final_video.mp4."""
    cfg = cfg or load_config()
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        raise FileNotFoundError("ffmpeg executable not found in PATH.")

    if not OUTPUT_SCENE_TIMINGS.exists():
        raise FileNotFoundError("Missing output/scene_timings.json.")
    if not OUTPUT_WAV.exists():
        raise FileNotFoundError("Missing output/narration.wav.")

    timings = json.loads(OUTPUT_SCENE_TIMINGS.read_text(encoding="utf-8"))
    concat_file = CLIPS_DIR / "concat_list.txt"
    concat_lines: list[str] = []
    for scene in timings["scenes"]:
        idx = int(scene["scene_number"])
        clip = CLIPS_DIR / f"scene_{idx:02d}.mp4"
        if not clip.exists():
            raise FileNotFoundError(f"Missing rendered clip: {clip}")
        concat_lines.append(f"file '{clip.resolve()}'")
    concat_file.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")

    stitched_raw = CLIPS_DIR / "stitched_raw.mp4"
    concat_cmd = [
        ffmpeg_bin,
        "-y",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(concat_file),
        "-c",
        "copy",
        str(stitched_raw),
    ]
    proc1 = subprocess.run(concat_cmd, capture_output=True, text=True)
    if proc1.returncode != 0 or not stitched_raw.exists():
        raise RuntimeError(f"FFmpeg concat failed:\n{proc1.stderr}")

    with wave.open(str(OUTPUT_WAV), "rb") as w:
        sr = w.getframerate()
    sfx_wav = _build_sfx_bed(timings, sr, CLIPS_DIR / "sfx_bed.wav")

    use_subs = bool(cfg["subtitles"]["enabled"] and cfg["subtitles"]["burn_in"] and OUTPUT_ASS.exists())

    cmd = [
        ffmpeg_bin,
        "-y",
        "-i",
        str(stitched_raw),
        "-i",
        str(OUTPUT_WAV),
        "-i",
        str(sfx_wav),
        "-filter_complex",
        "[1:a]volume=1.0[narr];[2:a]volume=0.85[sfx];[narr][sfx]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[aout]",
        "-map",
        "0:v:0",
        "-map",
        "[aout]",
    ]
    if use_subs:
        cmd.extend(["-vf", "ass=output/subtitles.ass"])
        cmd.extend(["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-preset", "medium"])
    else:
        cmd.extend(["-c:v", "copy"])

    cmd.extend(
        [
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            "-movflags",
            "+faststart",
            str(OUTPUT_FINAL_MP4),
        ]
    )

    proc2 = subprocess.run(cmd, cwd=str(PROJECT_ROOT), capture_output=True, text=True)
    if proc2.returncode != 0 or not OUTPUT_FINAL_MP4.exists():
        raise RuntimeError(f"FFmpeg final assembly failed:\n{proc2.stderr}")

    return OUTPUT_FINAL_MP4


def main() -> None:
    cfg = load_config()
    out = assemble_video(cfg)
    size_kb = out.stat().st_size / 1024.0
    print(f"[assemble_video] Exported {out.name} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
