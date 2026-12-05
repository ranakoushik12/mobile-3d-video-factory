"""Automatic 3D explainer script generator producing output/script_data.json and script.md."""

from __future__ import annotations

import json
import os
import re
import urllib.request
from pathlib import Path
from typing import Any

from src.config_loader import PROJECT_ROOT, load_config
from src.research import OUTPUT_RESEARCH, research_topic

OUTPUT_SCRIPT_JSON = PROJECT_ROOT / "output" / "script_data.json"
OUTPUT_SCRIPT_MD = PROJECT_ROOT / "script.md"

VISUAL_PRESETS = {
    "brain": {
        "preset": "anatomy_brain",
        "accent_color": "#00D4FF",
        "character": "Stylized translucent 3D human head silhouette housing a glowing dual-hemisphere cerebellum and neural core.",
        "sfx": "Soft synaptic electrical hum followed by a crisp pulse ping.",
    },
    "heart": {
        "preset": "anatomy_heart",
        "accent_color": "#FF3B5C",
        "character": "Stylized 3D anatomical chamber model with pulsing arterial tubes and glowing bio-fluid nodes.",
        "sfx": "Deep rhythmic double heartbeat thump with subtle fluid whoosh.",
    },
    "space": {
        "preset": "planetary_cosmos",
        "accent_color": "#6C8CFF",
        "character": "3D ringed planet and orbiting moon suspended in a dark starfield with glowing orbital rings.",
        "sfx": "Deep cosmic sub-bass swell with shimmering crystalline chime.",
    },
    "physics": {
        "preset": "mechanical_physics",
        "accent_color": "#FFB800",
        "character": "Precision-beveled metallic 3D gear train, oscillating pendulum, and force-vector indicator arrows.",
        "sfx": "Clean mechanical ratchet click and resonant metallic chime.",
    },
    "human": {
        "preset": "stylized_human",
        "accent_color": "#3CE8B5",
        "character": "Articulated stylized 3D mannequin standing on an illuminated studio plinth with expressive head and limb rigs.",
        "sfx": "Subtle studio cloth/servo rustle with an attention-grabbing pop.",
    },
    "energy": {
        "preset": "energy_core",
        "accent_color": "#A855F7",
        "character": "Multi-ringed 3D containment gyro spinning around a luminous plasma reaction core.",
        "sfx": "Rising turbine hum culminating in a clean harmonic impact.",
    },
}

CAMERA_MOVES = [
    "dolly_in",
    "orbit_right",
    "pan_up",
    "orbit_left",
    "dramatic_push",
]


def _classify_topic_domain(text: str) -> str:
    lower = text.lower()
    if any(k in lower for k in ("brain", "tickle", "sleep", "dream", "memory", "nerve", "cerebellum", "pain", "sneeze")):
        return "brain"
    if any(k in lower for k in ("heart", "blood", "lung", "breath", "stomach", "bone", "muscle", "body", "eye")):
        return "heart"
    if any(k in lower for k in ("space", "planet", "moon", "sun", "star", "black hole", "gravity", "mars", "earth", "orbit")):
        return "space"
    if any(k in lower for k in ("gear", "engine", "bridge", "car", "plane", "rocket", "force", "speed", "pressure", "water")):
        return "physics"
    if any(k in lower for k in ("atom", "light", "laser", "electric", "battery", "quantum", "magnet", "energy")):
        return "energy"
    return "human"


def _shorten_fact(fact: str, max_words: int = 18) -> str:
    """Distill a Wikipedia sentence into a complete, grammatically sound spoken sentence."""
    text = re.sub(r"\([^)]*\)", "", fact)
    text = text.replace('"', "'")
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"^(In addition,|Furthermore,|However,|Moreover,|Specifically,)\s+", "", text, flags=re.I)
    words = text.split()
    if len(words) <= max_words:
        return text.rstrip(".!?") + "."
    # Prefer cutting cleanly at a clause boundary within max_words; never leave dangling words
    candidate = " ".join(words[:max_words])
    for sep in (",", ";", "—"):
        if sep in candidate:
            head = candidate.rsplit(sep, 1)[0].strip()
            if len(head.split()) >= 6:
                return head.rstrip(",;:.!? ") + "."
    return ""


def _build_scene_list(
    topic: str,
    research: dict[str, Any],
    target_duration: int,
    requested_scenes: int | str,
) -> dict[str, Any]:
    """Deterministically craft an engaging, factual, 1-to-1 scene-mapped script."""
    domain = _classify_topic_domain(topic + " " + research.get("summary", ""))

    if isinstance(requested_scenes, int):
        scene_count = requested_scenes
    else:
        if target_duration <= 14:
            scene_count = 3
        elif target_duration <= 24:
            scene_count = 4
        elif target_duration <= 40:
            scene_count = 5
        else:
            scene_count = 6

    raw_facts = [f for f in research.get("facts", []) if len(f.split()) >= 6]
    clean_topic = topic.rstrip("?!. ")

    # Craft Hook (Sentence 1) — second-person curiosity hook without "did you know"
    if clean_topic.lower().startswith(("why ", "how ", "what ")):
        hook = f"Think about {clean_topic.lower()}, because the real reason happens in milliseconds."
    else:
        hook = f"Imagine watching {clean_topic.lower()} happen in slow motion right in front of you."

    # Craft Body Sentences from researched facts
    body_sentences: list[str] = []
    max_words_per_sentence = 14 if target_duration <= 14 else 17
    needed_body = max(1, scene_count - 2)

    for fact in raw_facts:
        if any(skip in fact.lower() for skip in ("middle english", "etymology", "the word ", "pronunciation")):
            continue
        short = _shorten_fact(fact, max_words=max_words_per_sentence)
        if short and short not in body_sentences and len(short.split()) >= 5:
            body_sentences.append(short)
        if len(body_sentences) >= needed_body:
            break

    while len(body_sentences) < needed_body:
        if len(body_sentences) == 0:
            body_sentences.append(
                "Inside the system, specialized signals predict every movement before you even notice it."
            )
        else:
            body_sentences.append(
                "That split-second prediction completely changes how your senses react in real time."
            )

    # Craft Ending Punchline (Final Sentence)
    if domain == "brain":
        ending = "Because your brain predicts your own touch, the surprise signal vanishes!"
    elif domain == "space":
        ending = "Even tiny shifts in gravity reshape entire worlds over time!"
    elif domain == "physics":
        ending = "Once those forces lock together, simple physics creates extraordinary motion!"
    else:
        ending = "And that hidden mechanism happens quietly every single second!"

    if target_duration <= 14:
        hook = _shorten_fact(hook, max_words=13) or hook

    sentences = [hook] + body_sentences[:needed_body] + [ending]
    # Trim or expand to exact scene_count
    sentences = sentences[:scene_count]

    # Assign 3D presets per scene for visual variety (always include human/domain mix)
    preset_rotation = [
        VISUAL_PRESETS["human"],
        VISUAL_PRESETS[domain],
        VISUAL_PRESETS["energy" if domain != "energy" else "physics"],
        VISUAL_PRESETS[domain],
        VISUAL_PRESETS["physics" if domain != "physics" else "human"],
        VISUAL_PRESETS[domain],
    ]

    scenes: list[dict[str, Any]] = []
    for idx, sentence in enumerate(sentences):
        visual = preset_rotation[idx % len(preset_rotation)]
        cam = CAMERA_MOVES[idx % len(CAMERA_MOVES)]
        role = "Opening Hook" if idx == 0 else ("Ending Reveal" if idx == len(sentences) - 1 else f"Mechanism Step {idx}")

        if idx == 0:
            anim = "Subject performs a subtle reaction lean while glowing rim lights sweep across the 3D stage."
            vis_desc = f"Dark studio stage with high-contrast rim lighting featuring {visual['character'].lower()}"
        elif idx == len(sentences) - 1:
            anim = "Expanding shockwave torus ring pulses outward while the core illuminates at peak brightness."
            vis_desc = f"Dramatic close-up reveal highlighting {visual['character'].lower()}"
        else:
            anim = "Internal 3D components rotate and pulse rhythmically with floating directional callout indicators."
            vis_desc = f"Focused explainer cutaway showing {visual['character'].lower()}"

        scenes.append(
            {
                "scene_number": idx + 1,
                "role": role,
                "narration": sentence,
                "visual_preset": visual["preset"],
                "accent_color": visual["accent_color"],
                "visual_description": vis_desc,
                "camera_movement": cam,
                "character_description": visual["character"],
                "animation_instructions": anim,
                "sound_effect": visual["sfx"],
                "label_3d": f"0{idx + 1}",
            }
        )

    title = f"{clean_topic} — Explained in 3D"
    return {
        "title": title,
        "topic": topic,
        "domain": domain,
        "opening_hook": sentences[0],
        "ending": sentences[-1],
        "full_narration": " ".join(sentences),
        "scenes": scenes,
    }


def _try_optional_free_llm(
    topic: str,
    research: dict[str, Any],
    target_duration: int,
    scene_count: int,
) -> dict[str, Any] | None:
    """Optionally use a user-provided free Gemini API key if present in environment."""
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None

    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"gemini-2.0-flash:generateContent?key={api_key}"
    )
    prompt = (
        f"Write an original, punchy {target_duration}-second 3D explainer short script on '{topic}'. "
        f"Return STRICT JSON with keys: title, opening_hook, ending, scenes (list of {scene_count} objects, "
        "each with narration (1 short sentence), visual_preset (one of stylized_human, anatomy_brain, "
        "anatomy_heart, planetary_cosmos, mechanical_physics, energy_core), visual_description, "
        "camera_movement (dolly_in, orbit_right, pan_up, orbit_left, dramatic_push), "
        "character_description, animation_instructions, sound_effect). "
        f"Use these verified facts: {json.dumps(research.get('facts', [])[:5])}"
    )
    body = json.dumps(
        {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json"},
        }
    ).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
        text = raw["candidates"][0]["content"]["parts"][0]["text"]
        parsed = json.loads(text)
        scenes = parsed.get("scenes", [])
        if not scenes:
            return None
        for idx, s in enumerate(scenes, start=1):
            s["scene_number"] = idx
            s.setdefault("role", f"Scene {idx}")
            s.setdefault("accent_color", "#00D4FF")
            s.setdefault("label_3d", f"0{idx}")
        parsed["topic"] = topic
        parsed["full_narration"] = " ".join(s["narration"].strip() for s in scenes)
        return parsed
    except Exception:
        return None


def render_script_markdown(script_data: dict[str, Any], cfg: dict[str, Any], sources: list[dict[str, str]]) -> str:
    """Format the complete script.md operating artifact."""
    lines = [
        f"# {script_data['title']}",
        "",
        "## Video Metadata",
        f"- **Video Title:** {script_data['title']}",
        f"- **Video Topic:** {script_data['topic']}",
        f"- **Target Audience:** {cfg['target_audience']}",
        f"- **Target Video Duration:** ~{cfg['video_duration_sec']} seconds ({cfg['aspect_ratio']} @ {cfg['resolution']['width']}x{cfg['resolution']['height']}, {cfg['fps']} fps)",
        f"- **TTS Voice:** {cfg['tts_voice']} (speed {cfg['speech_speed']}x)",
        "",
        "## Opening Hook",
        f"> {script_data['opening_hook']}",
        "",
        "## Complete Narration",
        script_data["full_narration"],
        "",
        "## Scene-by-Scene Breakdown",
        "_Every narration sentence maps 1-to-1 to a rendered 3D scene._",
        "",
    ]

    for sc in script_data["scenes"]:
        lines.extend(
            [
                f"### Scene {sc['scene_number']}: {sc['role']}",
                f"- **Narration Sentence:** \"{sc['narration']}\"",
                f"- **3D Preset:** `{sc['visual_preset']}` (Accent `{sc['accent_color']}`)",
                f"- **Visual Description:** {sc['visual_description']}",
                f"- **Camera Movement:** `{sc['camera_movement']}`",
                f"- **Character / Subject Description:** {sc['character_description']}",
                f"- **Animation Instructions:** {sc['animation_instructions']}",
                f"- **Sound Effect Instructions:** {sc['sound_effect']}",
                "",
            ]
        )

    lines.extend(
        [
            "## Ending",
            f"> {script_data['ending']}",
            "",
            "## Sources for Factual Claims",
        ]
    )
    for src in sources:
        lines.append(f"- [{src['title']}]({src['url']}) ({src.get('provider', 'Reference')})")
    lines.append("")
    return "\n".join(lines)


def generate_script(cfg: dict[str, Any] | None = None) -> dict[str, Any]:
    """Generate script_data.json and script.md from config and research."""
    cfg = cfg or load_config()
    if OUTPUT_RESEARCH.exists():
        research = json.loads(OUTPUT_RESEARCH.read_text(encoding="utf-8"))
        if research.get("topic") != cfg["video_topic"]:
            research = research_topic(cfg["video_topic"])
    else:
        research = research_topic(cfg["video_topic"])

    num_scenes = cfg["number_of_scenes"]
    target_scenes = num_scenes if isinstance(num_scenes, int) else (3 if cfg["video_duration_sec"] <= 14 else 5)

    script_data = _try_optional_free_llm(
        cfg["video_topic"], research, cfg["video_duration_sec"], target_scenes
    )
    if script_data is None:
        script_data = _build_scene_list(
            cfg["video_topic"], research, cfg["video_duration_sec"], num_scenes
        )

    script_data["sources"] = research.get("sources", [])
    script_data["target_audience"] = cfg["target_audience"]
    script_data["target_duration_sec"] = cfg["video_duration_sec"]

    OUTPUT_SCRIPT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_SCRIPT_JSON.write_text(json.dumps(script_data, indent=2), encoding="utf-8")

    md_text = render_script_markdown(script_data, cfg, script_data["sources"])
    OUTPUT_SCRIPT_MD.write_text(md_text, encoding="utf-8")
    return script_data


def sync_script_data_from_markdown(script_md_path: Path = OUTPUT_SCRIPT_MD) -> dict[str, Any]:
    """Parse user-edited script.md back into output/script_data.json for fresh CI runs."""
    if not script_md_path.exists():
        raise FileNotFoundError(f"Missing {script_md_path}. Run generate_script.py first.")

    text = script_md_path.read_text(encoding="utf-8")
    title_m = re.search(r"^#\s+(.+)$", text, flags=re.M)
    topic_m = re.search(r"-\s+\*\*Video Topic:\*\*\s+(.+)$", text, flags=re.M)

    scene_blocks = re.split(r"^###\s+Scene\s+(\d+):\s*(.+)$", text, flags=re.M)
    scenes: list[dict[str, Any]] = []
    # scene_blocks[0] is header, then groups of (num, role, body)
    for i in range(1, len(scene_blocks), 3):
        if i + 2 >= len(scene_blocks):
            break
        num = int(scene_blocks[i])
        role = scene_blocks[i + 1].strip()
        body = scene_blocks[i + 2]

        narr_m = re.search(r'-\s+\*\*Narration Sentence:\*\*\s+"(.+)"$', body, flags=re.M)
        preset_m = re.search(r'-\s+\*\*3D Preset:\*\*\s+`([^`]+)`\s*\(Accent\s+`([^`]+)`\)', body)
        cam_m = re.search(r'-\s+\*\*Camera Movement:\*\*\s+`([^`]+)`', body)
        vis_m = re.search(r'-\s+\*\*Visual Description:\*\*\s+(.+)$', body, flags=re.M)
        char_m = re.search(r'-\s+\*\*Character / Subject Description:\*\*\s+(.+)$', body, flags=re.M)
        anim_m = re.search(r'-\s+\*\*Animation Instructions:\*\*\s+(.+)$', body, flags=re.M)
        sfx_m = re.search(r'-\s+\*\*Sound Effect Instructions:\*\*\s+(.+)$', body, flags=re.M)

        if not narr_m:
            continue
        scenes.append(
            {
                "scene_number": num,
                "role": role,
                "narration": narr_m.group(1).strip(),
                "visual_preset": preset_m.group(1) if preset_m else "stylized_human",
                "accent_color": preset_m.group(2) if preset_m else "#00D4FF",
                "camera_movement": cam_m.group(1) if cam_m else "dolly_in",
                "visual_description": vis_m.group(1).strip() if vis_m else "",
                "character_description": char_m.group(1).strip() if char_m else "",
                "animation_instructions": anim_m.group(1).strip() if anim_m else "",
                "sound_effect": sfx_m.group(1).strip() if sfx_m else "",
                "label_3d": f"0{num}",
            }
        )

    if not scenes:
        raise ValueError("Could not parse any scenes from script.md. Check Narration Sentence formatting.")

    payload = {
        "title": title_m.group(1).strip() if title_m else "Custom 3D Explainer",
        "topic": topic_m.group(1).strip() if topic_m else "Custom Topic",
        "opening_hook": scenes[0]["narration"],
        "ending": scenes[-1]["narration"],
        "full_narration": " ".join(s["narration"] for s in scenes),
        "scenes": scenes,
    }
    OUTPUT_SCRIPT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_SCRIPT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


def main() -> None:
    cfg = load_config()
    data = generate_script(cfg)
    print(f"[generate_script] Title: {data['title']} | Scenes: {len(data['scenes'])}")


if __name__ == "__main__":
    main()
