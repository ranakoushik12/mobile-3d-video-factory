"""Subtitle generator producing crisp SRT and styled ASS captions for mobile Shorts."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from src.config_loader import PROJECT_ROOT, load_config
from src.synchronize_audio import OUTPUT_SCENE_TIMINGS

OUTPUT_SRT = PROJECT_ROOT / "output" / "subtitles.srt"
OUTPUT_ASS = PROJECT_ROOT / "output" / "subtitles.ass"


def _format_srt_time(seconds: float) -> str:
    ms_total = max(0, int(round(seconds * 1000)))
    hours = ms_total // 3_600_000
    minutes = (ms_total % 3_600_000) // 60_000
    secs = (ms_total % 60_000) // 1000
    ms = ms_total % 1000
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"


def _format_ass_time(seconds: float) -> str:
    cs_total = max(0, int(round(seconds * 100)))
    hours = cs_total // 360_000
    minutes = (cs_total % 360_000) // 6_000
    secs = (cs_total % 6_000) // 100
    cs = cs_total % 100
    return f"{hours:d}:{minutes:02d}:{secs:02d}.{cs:02d}"


def _hex_to_ass_bgr(hex_color: str) -> str:
    cleaned = hex_color.lstrip("#")
    if len(cleaned) != 6:
        return "&H00FFFFFF"
    r, g, b = cleaned[0:2], cleaned[2:4], cleaned[4:6]
    return f"&H00{b.upper()}{g.upper()}{r.upper()}"


def _chunk_words(text: str, max_words: int = 4) -> list[str]:
    words = re.findall(r"\S+", text.strip())
    if not words:
        return []
    chunks: list[str] = []
    for i in range(0, len(words), max_words):
        chunks.append(" ".join(words[i : i + max_words]))
    return chunks


def generate_subtitles(cfg: dict[str, Any] | None = None) -> dict[str, Any]:
    """Generate output/subtitles.srt and styled output/subtitles.ass."""
    cfg = cfg or load_config()
    if not OUTPUT_SCENE_TIMINGS.exists():
        raise FileNotFoundError("Missing output/scene_timings.json. Run synchronize_audio.py first.")

    timings = json.loads(OUTPUT_SCENE_TIMINGS.read_text(encoding="utf-8"))
    sub_cfg = cfg["subtitles"]
    width = int(cfg["resolution"]["width"])
    height = int(cfg["resolution"]["height"])

    cues: list[dict[str, Any]] = []
    for scene in timings["scenes"]:
        start = float(scene["start_sec"])
        end = float(scene.get("speech_end_sec") or scene["end_sec"])
        chunks = _chunk_words(scene["narration"], max_words=4)
        if not chunks:
            continue
        total_chars = sum(len(c) for c in chunks) or 1
        span = max(0.3, end - start)
        cursor = start
        for idx, chunk in enumerate(chunks):
            weight = len(chunk) / float(total_chars)
            dur = (end - cursor) if idx == len(chunks) - 1 else max(0.25, span * weight)
            cue_end = min(float(scene["end_sec"]), cursor + dur)
            cues.append({"start": cursor, "end": cue_end, "text": chunk})
            cursor = cue_end

    # Write SRT
    srt_lines: list[str] = []
    for idx, cue in enumerate(cues, start=1):
        srt_lines.append(str(idx))
        srt_lines.append(f"{_format_srt_time(cue['start'])} --> {_format_srt_time(cue['end'])}")
        srt_lines.append(cue["text"])
        srt_lines.append("")
    OUTPUT_SRT.write_text("\n".join(srt_lines), encoding="utf-8")

    # Write styled ASS (mobile-friendly bold captions in lower-middle safe zone)
    font_size = int(sub_cfg["font_size"])
    primary_ass = _hex_to_ass_bgr(sub_cfg["primary_color"])
    outline_w = int(sub_cfg["outline_width"])
    margin_v = int(sub_cfg["margin_bottom"])

    ass_header = [
        "[Script Info]",
        "ScriptType: v4.00+",
        f"PlayResX: {width}",
        f"PlayResY: {height}",
        "WrapStyle: 2",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, "
        "Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Default,DejaVu Sans,{font_size},{primary_ass},&H0000D4FF,&H00000000,&H80000000,"
        f"-1,0,0,0,100,100,0,0,1,{outline_w},2,2,40,40,{margin_v},1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]

    ass_events: list[str] = []
    for cue in cues:
        escaped = cue["text"].replace("{", "(").replace("}", ")")
        ass_events.append(
            f"Dialogue: 0,{_format_ass_time(cue['start'])},{_format_ass_time(cue['end'])},"
            f"Default,,0,0,0,,{escaped}"
        )

    OUTPUT_ASS.write_text("\n".join(ass_header + ass_events) + "\n", encoding="utf-8")
    return {"cue_count": len(cues), "srt": str(OUTPUT_SRT), "ass": str(OUTPUT_ASS)}


def main() -> None:
    cfg = load_config()
    res = generate_subtitles(cfg)
    print(f"[generate_subtitles] Generated {res['cue_count']} subtitle cues -> subtitles.srt / subtitles.ass")


if __name__ == "__main__":
    main()
