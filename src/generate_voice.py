"""Free, offline Python TTS voiceover generator powered by Piper TTS (GPL-3.0-or-later)."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import urllib.request
import wave
from pathlib import Path
from typing import Any

from src.config_loader import PROJECT_ROOT, load_config
from src.generate_script import OUTPUT_SCRIPT_JSON, OUTPUT_SCRIPT_MD

VOICES_DIR = PROJECT_ROOT / "assets" / "voices"
OUTPUT_WAV = PROJECT_ROOT / "output" / "narration.wav"
OUTPUT_METADATA = PROJECT_ROOT / "output" / "narration_metadata.json"
VOICES_INDEX_URL = "https://huggingface.co/rhasspy/piper-voices/raw/main/voices.json"
VOICES_BASE_URL = "https://huggingface.co/rhasspy/piper-voices/resolve/main/"


def normalize_text_for_tts(text: str) -> str:
    """Normalize punctuation, symbols, and units for natural English pronunciation."""
    replacements = [
        ("“", '"'),
        ("”", '"'),
        ("‘", "'"),
        ("’", "'"),
        ("—", ", "),
        ("–", ", "),
        ("…", "..."),
        ("&", " and "),
        ("%", " percent"),
        ("°C", " degrees Celsius"),
        ("°F", " degrees Fahrenheit"),
        ("km/h", " kilometers per hour"),
        ("mph", " miles per hour"),
        ("m/s", " meters per second"),
        ("+", " plus "),
    ]
    out = text
    for old, new in replacements:
        out = out.replace(old, new)
    # Remove markdown formatting if user copied formatted text
    out = re.sub(r"[*_`#>]", "", out)
    out = re.sub(r"\s+", " ", out).strip()
    if out and out[-1] not in ".!?":
        out += "."
    return out


def split_into_sentences(text: str) -> list[str]:
    """Split long narration text into manageable sentences while preserving abbreviations/decimals."""
    protected = text
    protected = re.sub(r"\b(Dr|Mr|Mrs|Ms|Prof|Sr|Jr|St|vs|etc|e\.g|i\.e)\.", r"\1<DOT>", protected)
    protected = re.sub(r"\b([A-Z])\.([A-Z])\.", r"\1<DOT>\2<DOT>", protected)
    protected = re.sub(r"(\d)\.(\d)", r"\1<DOT>\2", protected)

    raw_parts = re.split(r"(?<=[.!?])\s+", protected.strip())
    sentences: list[str] = []
    for part in raw_parts:
        restored = part.replace("<DOT>", ".").strip()
        if restored:
            sentences.append(normalize_text_for_tts(restored))
    return sentences


def ensure_piper_voice(voice_name: str, voices_dir: Path = VOICES_DIR) -> Path:
    """Download the requested Piper ONNX voice model and config JSON if missing."""
    voices_dir.mkdir(parents=True, exist_ok=True)
    onnx_path = voices_dir / f"{voice_name}.onnx"
    json_path = voices_dir / f"{voice_name}.onnx.json"

    if onnx_path.exists() and onnx_path.stat().st_size > 100000 and json_path.exists():
        return onnx_path

    # Fetch exact file paths from rhasspy/piper-voices index
    req = urllib.request.Request(VOICES_INDEX_URL, headers={"User-Agent": "Mobile3DVideoFactory/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            index = json.loads(resp.read().decode("utf-8"))
        voice_info = index.get(voice_name)
        if not voice_info:
            available = sorted(k for k in index if k.startswith("en_"))[:15]
            raise ValueError(
                f"Piper voice '{voice_name}' not found. Sample English voices: {', '.join(available)}"
            )
        for rel_path in voice_info.get("files", {}):
            if rel_path.endswith(".onnx") or rel_path.endswith(".onnx.json"):
                target = voices_dir / Path(rel_path).name
                url = VOICES_BASE_URL + rel_path
                print(f"[generate_voice] Downloading {Path(rel_path).name}...")
                dl_req = urllib.request.Request(url, headers={"User-Agent": "Mobile3DVideoFactory/1.0"})
                with urllib.request.urlopen(dl_req, timeout=120) as dl_resp:
                    target.write_bytes(dl_resp.read())
    except Exception as exc:
        # Fallback to piper's built-in downloader module if available
        cmd = [sys.executable, "-m", "piper.download_voices", "--data-dir", str(voices_dir), voice_name]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0 or not onnx_path.exists():
            raise RuntimeError(
                f"Failed to download Piper voice '{voice_name}': {exc}\n{proc.stderr}"
            ) from exc

    if not onnx_path.exists() or not json_path.exists():
        raise RuntimeError(f"Voice files missing after download in {voices_dir} for '{voice_name}'.")
    return onnx_path


def _parse_narration_from_script_md(script_md_path: Path) -> list[dict[str, Any]] | None:
    """Allow users to edit Narration Sentence lines directly in script.md."""
    if not script_md_path.exists():
        return None
    content = script_md_path.read_text(encoding="utf-8")
    matches = re.findall(r'-\s+\*\*Narration Sentence:\*\*\s+"(.+)"$', content, flags=re.M)
    if not matches:
        return None
    return [{"scene_number": i + 1, "narration": m.strip()} for i, m in enumerate(matches)]


def _concatenate_wavs(
    clip_paths: list[Path],
    output_wav: Path,
    pause_ms: int,
) -> list[dict[str, float]]:
    """Combine individual sentence WAV files into a single synchronized WAV track."""
    if not clip_paths:
        raise ValueError("No audio clips provided to concatenate.")

    timings: list[dict[str, float]] = []
    output_wav.parent.mkdir(parents=True, exist_ok=True)

    with wave.open(str(clip_paths[0]), "rb") as first:
        nchannels = first.getnchannels()
        sampwidth = first.getsampwidth()
        framerate = first.getframerate()

    pause_frames = int(framerate * (pause_ms / 1000.0))
    silence_bytes = b"\x00" * (pause_frames * nchannels * sampwidth)

    cursor_sec = 0.0
    with wave.open(str(output_wav), "wb") as out_wav:
        out_wav.setnchannels(nchannels)
        out_wav.setsampwidth(sampwidth)
        out_wav.setframerate(framerate)

        for idx, clip in enumerate(clip_paths):
            with wave.open(str(clip), "rb") as w:
                if (w.getnchannels(), w.getsampwidth(), w.getframerate()) != (nchannels, sampwidth, framerate):
                    raise RuntimeError(f"WAV format mismatch in {clip}")
                frames = w.readframes(w.getnframes())
                speech_dur = w.getnframes() / float(framerate)

            start_sec = cursor_sec
            out_wav.writeframes(frames)
            cursor_sec += speech_dur

            if idx < len(clip_paths) - 1 and pause_frames > 0:
                out_wav.writeframes(silence_bytes)
                cursor_sec += pause_frames / float(framerate)

            timings.append(
                {
                    "start_sec": round(start_sec, 4),
                    "speech_end_sec": round(start_sec + speech_dur, 4),
                    "end_sec": round(cursor_sec, 4),
                    "speech_duration_sec": round(speech_dur, 4),
                    "slot_duration_sec": round(cursor_sec - start_sec, 4),
                }
            )
    return timings


def generate_voiceover(
    cfg: dict[str, Any] | None = None,
    use_script_md: bool = False,
) -> dict[str, Any]:
    """Synthesize synchronized English narration WAV and duration metadata via Piper TTS."""
    cfg = cfg or load_config()

    try:
        from piper import PiperVoice, SynthesisConfig
    except ImportError as exc:
        raise RuntimeError(
            "piper-tts is not installed in this Python environment. "
            "Install it with: pip install piper-tts"
        ) from exc

    scenes: list[dict[str, Any]] = []
    if use_script_md:
        parsed = _parse_narration_from_script_md(OUTPUT_SCRIPT_MD)
        if parsed:
            scenes = parsed

    if not scenes and OUTPUT_SCRIPT_JSON.exists():
        script_data = json.loads(OUTPUT_SCRIPT_JSON.read_text(encoding="utf-8"))
        scenes = script_data.get("scenes", [])

    if not scenes:
        raise FileNotFoundError(
            "No scenes found. Run src/generate_script.py first to create output/script_data.json."
        )

    voice_name = cfg["tts_voice"]
    onnx_path = ensure_piper_voice(voice_name)
    voice = PiperVoice.load(str(onnx_path))

    # Piper length_scale is inverse of speech speed: <1.0 faster, >1.0 slower
    length_scale = round(1.0 / float(cfg["speech_speed"]), 3)
    syn_config = SynthesisConfig(
        volume=1.0,
        length_scale=length_scale,
        noise_scale=0.5,
        noise_w_scale=0.333,
        normalize_audio=True,
    )

    temp_dir = PROJECT_ROOT / "output" / "clips" / "tts_sentences"
    temp_dir.mkdir(parents=True, exist_ok=True)

    sentence_items: list[dict[str, Any]] = []
    clip_paths: list[Path] = []

    for scene in scenes:
        scene_num = int(scene["scene_number"])
        raw_text = scene["narration"]
        sub_sentences = split_into_sentences(raw_text)
        # Synthesize each sub-sentence and merge per-scene cleanly if a scene had >1 sentence
        sub_clips: list[Path] = []
        for sub_idx, sentence_text in enumerate(sub_sentences):
            clip_path = temp_dir / f"scene_{scene_num:02d}_part_{sub_idx:02d}.wav"
            with wave.open(str(clip_path), "wb") as wav_file:
                voice.synthesize_wav(sentence_text, wav_file, syn_config=syn_config)
            sub_clips.append(clip_path)

        if len(sub_clips) == 1:
            scene_clip = sub_clips[0]
        else:
            scene_clip = temp_dir / f"scene_{scene_num:02d}_merged.wav"
            _concatenate_wavs(sub_clips, scene_clip, pause_ms=100)

        clip_paths.append(scene_clip)
        sentence_items.append(
            {
                "scene_number": scene_num,
                "raw_text": raw_text,
                "normalized_text": " ".join(sub_sentences),
                "clip_path": str(scene_clip.relative_to(PROJECT_ROOT)),
            }
        )

    timings = _concatenate_wavs(
        clip_paths,
        OUTPUT_WAV,
        pause_ms=int(cfg["pause_between_sentences_ms"]),
    )

    with wave.open(str(OUTPUT_WAV), "rb") as final_w:
        sample_rate = final_w.getframerate()
        channels = final_w.getnchannels()
        total_duration = final_w.getnframes() / float(sample_rate)

    segments: list[dict[str, Any]] = []
    for item, t in zip(sentence_items, timings):
        segments.append({**item, **t})

    metadata = {
        "tts_engine": "piper-tts",
        "voice": voice_name,
        "speech_speed": cfg["speech_speed"],
        "length_scale": length_scale,
        "sample_rate": sample_rate,
        "channels": channels,
        "total_duration_sec": round(total_duration, 4),
        "audio_file": str(OUTPUT_WAV.relative_to(PROJECT_ROOT)),
        "segments": segments,
    }
    OUTPUT_METADATA.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata


def main() -> None:
    use_md = "--from-script-md" in sys.argv
    cfg = load_config()
    meta = generate_voiceover(cfg, use_script_md=use_md)
    print(
        f"[generate_voice] Voice: {meta['voice']} | Duration: {meta['total_duration_sec']:.2f}s "
        f"| Segments: {len(meta['segments'])} -> {meta['audio_file']}"
    )


if __name__ == "__main__":
    main()
