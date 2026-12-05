"""Downloads royalty-free CC0/open 3D character GLBs and generates crisp 3D prop textures."""

from __future__ import annotations

import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from src.config_loader import PROJECT_ROOT

MODELS_DIR = PROJECT_ROOT / "assets" / "models"
PROPS_DIR = PROJECT_ROOT / "output" / "scenes" / "props"

GLB_SOURCES = {
    "Michelle.glb": "https://raw.githubusercontent.com/mrdoob/three.js/dev/examples/models/gltf/Michelle.glb",
    "CesiumMan.glb": "https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/CesiumMan/glTF-Binary/CesiumMan.glb",
}


def ensure_human_models() -> dict[str, Path]:
    """Download and cache real textured rigged human .glb models locally."""
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {}
    for filename, url in GLB_SOURCES.items():
        target = MODELS_DIR / filename
        if not target.exists() or target.stat().st_size < 50_000:
            print(f"[assets_manager] Downloading {filename}...", flush=True)
            req = urllib.request.Request(url, headers={"User-Agent": "Mobile3DVideoFactory/1.0"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                target.write_bytes(resp.read())
        paths[filename] = target
    return paths


def _load_bold_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/system/fonts/Roboto-Bold.ttf",
        "/data/user/0/ai.antigem/files/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size)
            except Exception:
                pass
    return ImageFont.load_default()


def generate_prop_card_texture(
    label_text: str,
    out_path: Path,
    accent_hex: str = "#D7263D",
) -> Path:
    """Create a crisp high-contrast 512x256 prop card texture for 3D callout signs."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = 640, 320
    img = Image.new("RGBA", (w, h), (244, 244, 240, 255))
    draw = ImageDraw.Draw(img)

    # Outer dark border + top accent bar matching reference prop style
    draw.rounded_rectangle([8, 8, w - 8, h - 8], radius=28, fill=(244, 244, 240, 255), outline=(22, 32, 46, 255), width=10)
    draw.rounded_rectangle([24, 24, w - 24, 72], radius=14, fill=accent_hex)

    clean = (label_text or "EXPLAINER").strip().upper()[:22]
    font_size = 64 if len(clean) <= 10 else (48 if len(clean) <= 15 else 38)
    font = _load_bold_font(font_size)

    bbox = draw.textbbox((0, 0), clean, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = (w - tw) // 2
    ty = 85 + (h - 95 - th) // 2 - bbox[1]
    draw.text((tx, ty), clean, font=font, fill=(18, 24, 34, 255))

    img.save(str(out_path), "PNG")
    return out_path
