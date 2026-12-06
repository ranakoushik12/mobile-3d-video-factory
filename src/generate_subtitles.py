"""Professional short-form caption generator (clause-aware wrapping, safe margins, controlled highlight)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from src.config_loader import PROJECT_ROOT, load_config
from src.synchronize_audio import OUTPUT_SCENE_TIMINGS

OUTPUT_SRT = PROJECT_ROOT / "output" / "subtitles.srt"
OUTPUT_ASS = PROJECT_ROOT / "output" / "subtitles.ass"

WEAK_TRAILING_WORDS = {"a", "an", "the", "to", "in", "on", "of", "at", "by", "for", "with", "and", "or", "but"}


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


def _chunk_phrases(text: str, max_chars: int = 22, max_words: int = 3) -> list[str]:
    """Split narration into balanced, punctuation-respecting phrases without awkward orphans."""
    words = re.findall(r"\S+", text.strip())
    if not words:
        return []

    phrases: list[str] = []
    buf: list[str] = []

    for idx, word in enumerate(words):
        buf.append(word)
        joined = " ".join(buf)
        ends_clause = word[-1] in ",.;:!?"
        next_word = words[idx + 1] if idx + 1 < len(words) else ""

        should_flush = False
        if ends_clause:
            should_flush = True
        elif len(buf) >= max_words or len(joined) >= max_chars:
            # Avoid leaving a weak trailing article/preposition when next word fits comfortably
            if word.lower().rstrip(",.;:!?") in WEAK_TRAILING_WORDS and next_word and len(joined) + len(next_word) < max_chars + 6:
                should_flush = False
            else:
                should_flush = True

        if should_flush:
            phrases.append(" ".join(buf))
            buf = []

    if buf:
        if len(buf) == 1 and phrases and len(phrases[-1]) + len(buf[0]) + 1 <= max_chars + 5:
            phrases[-1] = phrases[-1] + " " + buf[0]
        else:
            phrases.append(" ".join(buf))

    return phrases


def _build_word_highlighted_ass(
    phrase: str,
    start: float,
    end: float,
    primary_ass: str,
    highlight_ass: str,
    highlight_enabled: bool,
) -> list[str]:
    """Produce per-word controlled highlight events or a clean static phrase event."""
    words = phrase.split()
    if not highlight_enabled or len(words) <= 1:
        escaped = phrase.replace("{", "(").replace("}", ")")
        return [
            f"Dialogue: 0,{_format_ass_time(start)},{_format_ass_time(end)},"
            f"Default,,0,0,0,,{escaped}"
        ]

    total_chars = sum(max(1, len(w)) for w in words)
    span = max(0.25, end - start)
    cursor = start
    events: list[str] = []

    for active_idx, _ in enumerate(words):
        weight = max(1, len(words[active_idx])) / float(total_chars)
        w_end = end if active_idx == len(words) - 1 else min(end, cursor + max(0.12, span * weight))
        rendered_words: list[str] = []
        for i, w in enumerate(words):
            clean_w = w.replace("{", "(").replace("}", ")")
            if i == active_idx:
                rendered_words.append(f"{{\\c{highlight_ass}&}}{clean_w}{{\\c{primary_ass}&}}")
            else:
                rendered_words.append(clean_w)
        events.append(
            f"Dialogue: 0,{_format_ass_time(cursor)},{_format_ass_time(w_end)},"
            f"Default,,0,0,0,,{' '.join(rendered_words)}"
        )
        cursor = w_end

    return events


def generate_subtitles(cfg: dict[str, Any] | None = None) -> dict[str, Any]:
    """Generate output/subtitles.srt and styled output/subtitles.ass."""
    cfg = cfg or load_config()
    if not OUTPUT_SCENE_TIMINGS.exists():
        raise FileNotFoundError("Missing output/scene_timings.json. Run synchronize_audio.py first.")

    timings = json.loads(OUTPUT_SCENE_TIMINGS.read_text(encoding="utf-8"))
    sub_cfg = cfg["subtitles"]
    width = int(cfg["resolution"]["width"])
    height = int(cfg["resolution"]["height"])

    # Scale typography proportionally to frame height (1920 reference)
    scale_u = height / 1920.0
    font_size = max(24, int(round(int(sub_cfg["font_size"]) * scale_u)))
    outline_w = max(2, int(round(int(sub_cfg["outline_width"]) * scale_u)))
    margin_v = max(80, int(round(height * 0.19)))
    margin_lr = max(44, int(round(width * 0.07)))

    cues: list[dict[str, Any]] = []
    for scene in timings["scenes"]:
        start = float(scene["start_sec"])
        end = float(scene.get("speech_end_sec") or scene["end_sec"])
        phrases = _chunk_phrases(scene["narration"], max_chars=22, max_words=3)
        if not phrases:
            continue
        total_chars = sum(len(c) for c in phrases) or 1
        span = max(0.3, end - start)
        cursor = start
        for idx, phrase in enumerate(phrases):
            weight = len(phrase) / float(total_chars)
            dur = (end - cursor) if idx == len(phrases) - 1 else max(0.28, span * weight)
            cue_end = min(float(scene["end_sec"]), cursor + dur)
            cues.append({"start": cursor, "end": cue_end, "text": phrase})
            cursor = cue_end

    # Write SRT
    srt_lines: list[str] = []
    for idx, cue in enumerate(cues, start=1):
        srt_lines.append(str(idx))
        srt_lines.append(f"{_format_srt_time(cue['start'])} --> {_format_srt_time(cue['end'])}")
        srt_lines.append(cue["text"])
        srt_lines.append("")
    OUTPUT_SRT.write_text("\n".join(srt_lines), encoding="utf-8")

    # Write styled ASS with safe mobile margins and controlled active-word highlight
    primary_ass = _hex_to_ass_bgr(sub_cfg["primary_color"])
    highlight_ass = _hex_to_ass_bgr(sub_cfg["highlight_color"])
    highlight_enabled = bool(sub_cfg.get("highlight_active_word", True))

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
        f"Style: Default,DejaVu Sans,{font_size},{primary_ass},{highlight_ass},&H00000000,&H90000000,"
        f"-1,0,0,0,100,100,0,0,1,{outline_w},2,2,{margin_lr},{margin_lr},{margin_v},1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]

    ass_events: list[str] = []
    for cue in cues:
        ass_events.extend(
            _build_word_highlighted_ass(
                cue["text"],
                cue["start"],
                cue["end"],
                primary_ass,
                highlight_ass,
                highlight_enabled,
            )
        )

    OUTPUT_ASS.write_text("\n".join(ass_header + ass_events) + "\n", encoding="utf-8")
    return {"cue_count": len(cues), "srt": str(OUTPUT_SRT), "ass": str(OUTPUT_ASS)}


def main() -> None:
    cfg = load_config()
    res = generate_subtitles(cfg)
    print(f"[generate_subtitles] Generated {res['cue_count']} balanced cues -> subtitles.srt / subtitles.ass")


if __name__ == "__main__":
    main()
