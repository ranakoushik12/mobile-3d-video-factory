"""Headless Blender Python (bpy) 3D scene builder, animator, and CPU renderer.

Usage inside Blender:
  blender -b --factory-startup -P blender/scene_builder.py -- build --spec scene.json --out scene.blend
  blender -b scene.blend -P blender/scene_builder.py -- animate --spec scene_timed.json --out scene_anim.blend
  blender -b scene_anim.blend -P blender/scene_builder.py -- render --frames-dir frames/ --quality fast --engine CYCLES --width 720 --height 1280 --fps 24
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import bpy
import bmesh
from mathutils import Vector


def _parse_args() -> argparse.Namespace:
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []

    parser = argparse.ArgumentParser(description="Blender 3D Video Factory Builder")
    sub = parser.add_subparsers(dest="command", required=True)

    p_build = sub.add_parser("build")
    p_build.add_argument("--spec", required=True)
    p_build.add_argument("--out", required=True)

    p_anim = sub.add_parser("animate")
    p_anim.add_argument("--spec", required=True)
    p_anim.add_argument("--out", required=True)

    p_ren = sub.add_parser("render")
    p_ren.add_argument("--frames-dir", required=True)
    p_ren.add_argument("--quality", default="fast")
    p_ren.add_argument("--engine", default="CYCLES")
    p_ren.add_argument("--width", type=int, default=720)
    p_ren.add_argument("--height", type=int, default=1280)
    p_ren.add_argument("--fps", type=int, default=24)

    return parser.parse_args(argv)


def _hex_to_rgba(hex_color: str, alpha: float = 1.0) -> tuple[float, float, float, float]:
    c = hex_color.lstrip("#")
    if len(c) != 6:
        return (0.0, 0.83, 1.0, alpha)
    r = int(c[0:2], 16) / 255.0
    g = int(c[2:4], 16) / 255.0
    b = int(c[4:6], 16) / 255.0
    return (r, g, b, alpha)


def _make_material(
    name: str,
    base_color: tuple[float, float, float, float],
    metallic: float = 0.1,
    roughness: float = 0.35,
    emission_color: tuple[float, float, float, float] | None = None,
    emission_strength: float = 0.0,
    alpha: float = 1.0,
) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    col = emission_color if emission_color else base_color
    mat.diffuse_color = (col[0], col[1], col[2], alpha)
    mat.metallic = metallic
    mat.roughness = roughness
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = base_color
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        if "Alpha" in bsdf.inputs:
            bsdf.inputs["Alpha"].default_value = alpha
        if emission_color and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = emission_color
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    if alpha < 1.0:
        mat.blend_method = "BLEND" if hasattr(mat, "blend_method") else "OPAQUE"
    return mat


def _clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def _setup_world_and_lights(accent_rgba: tuple[float, float, float, float]) -> None:
    scene = bpy.context.scene
    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.015, 0.02, 0.035, 1.0)
        bg.inputs["Strength"].default_value = 0.7

    # Key light
    bpy.ops.object.light_add(type="AREA", location=(4.0, -4.5, 5.5))
    key = bpy.context.active_object
    key.name = "KeyLight"
    key.data.energy = 420.0
    key.data.size = 3.0
    key.data.color = (1.0, 0.97, 0.94)
    key.rotation_euler = (math.radians(52), 0.0, math.radians(38))

    # Cool fill light
    bpy.ops.object.light_add(type="AREA", location=(-4.5, -3.0, 3.0))
    fill = bpy.context.active_object
    fill.name = "FillLight"
    fill.data.energy = 160.0
    fill.data.size = 4.0
    fill.data.color = (0.55, 0.75, 1.0)
    fill.rotation_euler = (math.radians(65), 0.0, math.radians(-50))

    # Colored Rim Light
    bpy.ops.object.light_add(type="AREA", location=(0.0, 4.0, 3.8))
    rim = bpy.context.active_object
    rim.name = "AccentRimLight"
    rim.data.energy = 520.0
    rim.data.size = 2.5
    rim.data.color = accent_rgba[:3]
    rim.rotation_euler = (math.radians(-58), 0.0, 0.0)


def _add_studio_stage(accent_rgba: tuple[float, float, float, float]) -> None:
    # Dark reflective floor
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=8.0, depth=0.1, location=(0.0, 0.0, -0.05))
    floor = bpy.context.active_object
    floor.name = "StudioFloor"
    floor.data.materials.append(
        _make_material("FloorMat", (0.03, 0.035, 0.05, 1.0), metallic=0.35, roughness=0.25)
    )

    # Raised center plinth
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1.55, depth=0.18, location=(0.0, 0.0, 0.09))
    plinth = bpy.context.active_object
    plinth.name = "CenterPlinth"
    bpy.ops.object.shade_smooth()
    plinth.data.materials.append(
        _make_material("PlinthMat", (0.07, 0.08, 0.11, 1.0), metallic=0.5, roughness=0.22)
    )

    # Glowing base halo ring
    bpy.ops.mesh.primitive_torus_add(
        major_radius=1.58, minor_radius=0.035, major_segments=64, minor_segments=16, location=(0.0, 0.0, 0.18)
    )
    ring = bpy.context.active_object
    ring.name = "BaseHaloRing"
    bpy.ops.object.shade_smooth()
    ring.data.materials.append(
        _make_material("HaloMat", accent_rgba, emission_color=accent_rgba, emission_strength=4.5)
    )


def _add_smooth_part(
    primitive_fn: Any,
    name: str,
    location: tuple[float, float, float],
    scale: tuple[float, float, float],
    mat: bpy.types.Material,
    parent: bpy.types.Object | None = None,
    rotation: tuple[float, float, float] = (0.0, 0.0, 0.0),
    **prim_kwargs: Any,
) -> bpy.types.Object:
    primitive_fn(location=location, **prim_kwargs)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    obj.rotation_euler = rotation
    bpy.ops.object.shade_smooth()
    obj.data.materials.append(mat)
    if parent is not None:
        obj.parent = parent
    return obj


def _build_stylized_human(accent_rgba: tuple[float, float, float, float]) -> None:
    root = bpy.data.objects.new("SubjectRoot", None)
    bpy.context.collection.objects.link(root)
    root.location = (0.0, 0.0, 0.18)

    body_mat = _make_material("MannequinBody", (0.78, 0.82, 0.88, 1.0), metallic=0.15, roughness=0.32)
    joint_mat = _make_material("MannequinJoint", (0.16, 0.18, 0.24, 1.0), metallic=0.75, roughness=0.28)
    glow_mat = _make_material("MannequinGlow", accent_rgba, emission_color=accent_rgba, emission_strength=4.0)

    # Legs
    for side, sx in [("L", -0.22), ("R", 0.22)]:
        _add_smooth_part(bpy.ops.mesh.primitive_cylinder_add, f"Leg_{side}", (sx, 0.0, 0.55), (0.11, 0.11, 0.45), body_mat, root)
        _add_smooth_part(bpy.ops.mesh.primitive_uv_sphere_add, f"Foot_{side}", (sx, -0.06, 0.08), (0.12, 0.19, 0.08), joint_mat, root)

    # Pelvis & Torso
    _add_smooth_part(bpy.ops.mesh.primitive_uv_sphere_add, "Pelvis", (0.0, 0.0, 1.02), (0.30, 0.20, 0.16), joint_mat, root)
    torso = _add_smooth_part(bpy.ops.mesh.primitive_cylinder_add, "Torso", (0.0, 0.0, 1.48), (0.34, 0.22, 0.38), body_mat, root)
    _add_smooth_part(bpy.ops.mesh.primitive_torus_add, "ChestCoreRing", (0.0, -0.20, 1.56), (0.12, 0.12, 0.12), glow_mat, root, (math.radians(90), 0.0, 0.0))

    # Head & Visor
    head_pivot = bpy.data.objects.new("HeadPivot", None)
    bpy.context.collection.objects.link(head_pivot)
    head_pivot.parent = root
    head_pivot.location = (0.0, 0.0, 1.98)

    _add_smooth_part(bpy.ops.mesh.primitive_uv_sphere_add, "Head", (0.0, 0.0, 0.22), (0.24, 0.26, 0.28), body_mat, head_pivot)
    _add_smooth_part(bpy.ops.mesh.primitive_cube_add, "Visor", (0.0, -0.21, 0.24), (0.17, 0.05, 0.055), glow_mat, head_pivot)

    # Arms (pivoted at shoulders for gesture animation)
    for side, sx, sign in [("L", -0.44, -1.0), ("R", 0.44, 1.0)]:
        arm_pivot = bpy.data.objects.new(f"ArmPivot_{side}", None)
        bpy.context.collection.objects.link(arm_pivot)
        arm_pivot.parent = root
        arm_pivot.location = (sx, 0.0, 1.76)
        _add_smooth_part(bpy.ops.mesh.primitive_uv_sphere_add, f"Shoulder_{side}", (0.0, 0.0, 0.0), (0.11, 0.11, 0.11), joint_mat, arm_pivot)
        _add_smooth_part(bpy.ops.mesh.primitive_cylinder_add, f"Arm_{side}", (sign * 0.06, 0.0, -0.32), (0.085, 0.085, 0.30), body_mat, arm_pivot, (0.0, sign * 0.14, 0.0))

    # Signal pulse halo around head
    _add_smooth_part(
        bpy.ops.mesh.primitive_torus_add,
        "ShockwaveRing",
        (0.0, 0.0, 2.55),
        (0.45, 0.45, 0.45),
        glow_mat,
        root,
        (math.radians(15), 0.0, 0.0),
        major_radius=1.0,
        minor_radius=0.05,
        major_segments=48,
        minor_segments=16,
    )


def _build_anatomy_brain(accent_rgba: tuple[float, float, float, float]) -> None:
    root = bpy.data.objects.new("SubjectRoot", None)
    bpy.context.collection.objects.link(root)
    root.location = (0.0, 0.0, 1.35)

    glass_mat = _make_material("CraniumGlass", (0.70, 0.88, 1.0, 1.0), metallic=0.1, roughness=0.15, alpha=0.28)
    brain_mat = _make_material("BrainTissue", (0.92, 0.48, 0.56, 1.0), metallic=0.05, roughness=0.45)
    core_mat = _make_material("NeuralCore", accent_rgba, emission_color=accent_rgba, emission_strength=5.5)

    # Translucent cranium shell
    _add_smooth_part(bpy.ops.mesh.primitive_uv_sphere_add, "CraniumShell", (0.0, 0.0, 0.0), (0.95, 1.12, 1.05), glass_mat, root)
    # Left & right brain hemispheres
    _add_smooth_part(bpy.ops.mesh.primitive_uv_sphere_add, "Hemisphere_L", (-0.28, 0.0, 0.06), (0.38, 0.68, 0.52), brain_mat, root)
    _add_smooth_part(bpy.ops.mesh.primitive_uv_sphere_add, "Hemisphere_R", (0.28, 0.0, 0.06), (0.38, 0.68, 0.52), brain_mat, root)
    # Glowing cerebellum & synaptic nodes
    _add_smooth_part(bpy.ops.mesh.primitive_uv_sphere_add, "CerebellumCore", (0.0, 0.32, -0.35), (0.32, 0.28, 0.25), core_mat, root)

    for i in range(8):
        angle = (i / 8.0) * math.tau
        loc = (math.cos(angle) * 0.52, math.sin(angle) * 0.52, 0.15 + 0.22 * math.sin(i * 1.7))
        _add_smooth_part(bpy.ops.mesh.primitive_uv_sphere_add, f"Synapse_{i}", loc, (0.075, 0.075, 0.075), core_mat, root)

    _add_smooth_part(
        bpy.ops.mesh.primitive_torus_add,
        "ShockwaveRing",
        (0.0, 0.0, 0.0),
        (1.18, 1.18, 1.18),
        core_mat,
        root,
        (math.radians(22), math.radians(-12), 0.0),
        major_radius=1.0,
        minor_radius=0.03,
        major_segments=64,
        minor_segments=16,
    )


def _build_anatomy_heart(accent_rgba: tuple[float, float, float, float]) -> None:
    root = bpy.data.objects.new("SubjectRoot", None)
    bpy.context.collection.objects.link(root)
    root.location = (0.0, 0.0, 1.35)

    organ_mat = _make_material("HeartMuscle", (0.76, 0.12, 0.18, 1.0), metallic=0.05, roughness=0.35)
    vessel_mat = _make_material("VesselBlue", (0.18, 0.42, 0.85, 1.0), metallic=0.1, roughness=0.3)
    glow_mat = _make_material("PulseGlow", accent_rgba, emission_color=accent_rgba, emission_strength=4.5)

    pulse_group = bpy.data.objects.new("PulseGroup", None)
    bpy.context.collection.objects.link(pulse_group)
    pulse_group.parent = root

    _add_smooth_part(bpy.ops.mesh.primitive_uv_sphere_add, "ChamberMain", (0.0, 0.0, 0.0), (0.62, 0.52, 0.78), organ_mat, pulse_group, (0.15, -0.2, 0.0))
    _add_smooth_part(bpy.ops.mesh.primitive_uv_sphere_add, "ChamberUpper", (-0.28, -0.05, 0.42), (0.35, 0.32, 0.36), organ_mat, pulse_group)
    _add_smooth_part(bpy.ops.mesh.primitive_torus_add, "AortaArch", (0.05, 0.0, 0.65), (0.35, 0.35, 0.35), organ_mat, pulse_group, (math.radians(90), 0.0, 0.2))
    _add_smooth_part(bpy.ops.mesh.primitive_cylinder_add, "VenaCava", (0.34, 0.05, 0.52), (0.13, 0.13, 0.45), vessel_mat, pulse_group)
    _add_smooth_part(bpy.ops.mesh.primitive_torus_add, "ShockwaveRing", (0.0, 0.0, 0.0), (0.98, 0.98, 0.98), glow_mat, root, (math.radians(20), 0.0, 0.0), major_radius=1.0, minor_radius=0.03, major_segments=64, minor_segments=16)


def _build_planetary_cosmos(accent_rgba: tuple[float, float, float, float]) -> None:
    root = bpy.data.objects.new("SubjectRoot", None)
    bpy.context.collection.objects.link(root)
    root.location = (0.0, 0.0, 1.38)

    planet_mat = _make_material("PlanetBody", (0.16, 0.42, 0.78, 1.0), metallic=0.15, roughness=0.4)
    ring_mat = _make_material("PlanetRing", accent_rgba, emission_color=accent_rgba, emission_strength=2.5)
    moon_mat = _make_material("MoonBody", (0.78, 0.80, 0.84, 1.0), metallic=0.05, roughness=0.6)
    star_mat = _make_material("StarGlow", (1.0, 0.96, 0.88, 1.0), emission_color=(1.0, 0.96, 0.88, 1.0), emission_strength=6.0)

    _add_smooth_part(bpy.ops.mesh.primitive_uv_sphere_add, "Planet", (0.0, 0.0, 0.0), (0.72, 0.72, 0.72), planet_mat, root)
    _add_smooth_part(bpy.ops.mesh.primitive_torus_add, "ShockwaveRing", (0.0, 0.0, 0.0), (1.18, 1.18, 0.22), ring_mat, root, (math.radians(22), math.radians(-12), 0.0), major_radius=1.0, minor_radius=0.04, major_segments=64, minor_segments=16)

    orbit_pivot = bpy.data.objects.new("OrbitPivot", None)
    bpy.context.collection.objects.link(orbit_pivot)
    orbit_pivot.parent = root
    _add_smooth_part(bpy.ops.mesh.primitive_uv_sphere_add, "Moon", (1.42, 0.0, 0.18), (0.18, 0.18, 0.18), moon_mat, orbit_pivot)

    for i in range(18):
        ang = i * 0.85
        r = 2.6 + (i % 4) * 0.55
        loc = (math.cos(ang) * r, 1.8 + (i % 3) * 0.8, 0.8 + math.sin(ang * 1.3) * 1.4)
        _add_smooth_part(bpy.ops.mesh.primitive_uv_sphere_add, f"Star_{i}", loc, (0.035, 0.035, 0.035), star_mat)


def _create_gear_mesh(name: str, teeth: int, radius: float, depth: float) -> bpy.types.Mesh:
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    steps = teeth * 4
    verts_top = []
    verts_bot = []
    for i in range(steps):
        ang = (i / steps) * math.tau
        r = radius + (0.11 if (i % 4) in (1, 2) else 0.0)
        x, y = math.cos(ang) * r, math.sin(ang) * r
        verts_top.append(bm.verts.new((x, y, depth / 2.0)))
        verts_bot.append(bm.verts.new((x, y, -depth / 2.0)))
    bm.faces.new(verts_top)
    bm.faces.new(list(reversed(verts_bot)))
    for i in range(steps):
        j = (i + 1) % steps
        bm.faces.new([verts_bot[i], verts_bot[j], verts_top[j], verts_top[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    return mesh


def _build_mechanical_physics(accent_rgba: tuple[float, float, float, float]) -> None:
    root = bpy.data.objects.new("SubjectRoot", None)
    bpy.context.collection.objects.link(root)
    root.location = (0.0, 0.0, 1.35)

    brass_mat = _make_material("GearMetal", (0.85, 0.66, 0.25, 1.0), metallic=0.88, roughness=0.22)
    steel_mat = _make_material("SteelMetal", (0.68, 0.74, 0.82, 1.0), metallic=0.92, roughness=0.2)
    glow_mat = _make_material("VectorGlow", accent_rgba, emission_color=accent_rgba, emission_strength=4.5)

    p1 = bpy.data.objects.new("GearPivot_A", None)
    bpy.context.collection.objects.link(p1)
    p1.parent = root
    p1.location = (-0.42, 0.0, 0.18)
    p1.rotation_euler = (math.radians(90), 0.0, 0.0)

    g1 = bpy.data.objects.new("Gear_A", _create_gear_mesh("GearMeshA", 12, 0.62, 0.16))
    bpy.context.collection.objects.link(g1)
    g1.parent = p1
    g1.data.materials.append(brass_mat)

    p2 = bpy.data.objects.new("GearPivot_B", None)
    bpy.context.collection.objects.link(p2)
    p2.parent = root
    p2.location = (0.58, 0.0, -0.22)
    p2.rotation_euler = (math.radians(90), 0.0, 0.0)

    g2 = bpy.data.objects.new("Gear_B", _create_gear_mesh("GearMeshB", 9, 0.45, 0.16))
    bpy.context.collection.objects.link(g2)
    g2.parent = p2
    g2.data.materials.append(steel_mat)

    _add_smooth_part(bpy.ops.mesh.primitive_torus_add, "ShockwaveRing", (0.0, 0.0, 0.0), (1.12, 1.12, 1.12), glow_mat, root, (math.radians(20), 0.0, 0.0), major_radius=1.0, minor_radius=0.03, major_segments=64, minor_segments=16)


def _build_energy_core(accent_rgba: tuple[float, float, float, float]) -> None:
    root = bpy.data.objects.new("SubjectRoot", None)
    bpy.context.collection.objects.link(root)
    root.location = (0.0, 0.0, 1.35)

    metal_mat = _make_material("GyroMetal", (0.25, 0.28, 0.34, 1.0), metallic=0.88, roughness=0.22)
    core_mat = _make_material("PlasmaCore", accent_rgba, emission_color=accent_rgba, emission_strength=6.5)

    _add_smooth_part(bpy.ops.mesh.primitive_ico_sphere_add, "PlasmaCore", (0.0, 0.0, 0.0), (0.42, 0.42, 0.42), core_mat, root, subdivisions=3)
    _add_smooth_part(bpy.ops.mesh.primitive_torus_add, "GyroRing_1", (0.0, 0.0, 0.0), (0.72, 0.72, 0.72), metal_mat, root, (0.45, 0.25, 0.0), major_radius=1.0, minor_radius=0.06, major_segments=64, minor_segments=16)
    _add_smooth_part(bpy.ops.mesh.primitive_torus_add, "GyroRing_2", (0.0, 0.0, 0.0), (0.94, 0.94, 0.94), metal_mat, root, (-0.55, 0.72, 0.2), major_radius=1.0, minor_radius=0.05, major_segments=64, minor_segments=16)
    _add_smooth_part(bpy.ops.mesh.primitive_torus_add, "ShockwaveRing", (0.0, 0.0, 0.0), (1.18, 1.18, 1.18), core_mat, root, (math.radians(18), 0.0, 0.0), major_radius=1.0, minor_radius=0.03, major_segments=64, minor_segments=16)


PRESET_BUILDERS = {
    "stylized_human": _build_stylized_human,
    "anatomy_brain": _build_anatomy_brain,
    "anatomy_heart": _build_anatomy_heart,
    "planetary_cosmos": _build_planetary_cosmos,
    "mechanical_physics": _build_mechanical_physics,
    "energy_core": _build_energy_core,
}


def _setup_camera_rig() -> bpy.types.Object:
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0.0, 0.0, 1.3))
    target = bpy.context.active_object
    target.name = "CameraTarget"

    bpy.ops.object.camera_add(location=(0.0, -4.6, 1.65))
    cam = bpy.context.active_object
    cam.name = "MainCamera"
    cam.data.lens = 38.0

    track = cam.constraints.new(type="TRACK_TO")
    track.target = target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"

    bpy.context.scene.camera = cam
    return cam


def _add_scene_badge(label_text: str, accent_rgba: tuple[float, float, float, float]) -> None:
    bpy.ops.object.text_add(location=(-1.05, 0.6, 2.75), rotation=(math.radians(90), 0.0, 0.0))
    txt = bpy.context.active_object
    txt.name = "SceneBadge"
    txt.data.body = label_text
    txt.data.extrude = 0.03
    txt.data.size = 0.34
    txt.data.materials.append(
        _make_material("BadgeGlow", accent_rgba, emission_color=accent_rgba, emission_strength=3.5)
    )


def build_scene(spec: dict[str, Any], out_blend: Path) -> None:
    _clear_scene()
    accent_rgba = _hex_to_rgba(spec.get("accent_color", "#00D4FF"))
    _setup_world_and_lights(accent_rgba)
    _add_studio_stage(accent_rgba)

    preset = spec.get("visual_preset", "stylized_human")
    builder = PRESET_BUILDERS.get(preset, _build_stylized_human)
    builder(accent_rgba)

    _add_scene_badge(spec.get("label_3d", "01"), accent_rgba)
    _setup_camera_rig()

    out_blend.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))


def animate_scene(spec: dict[str, Any], out_blend: Path) -> None:
    scene = bpy.context.scene
    frame_start = 1
    frame_end = max(12, int(spec.get("frame_count", 72)))
    scene.frame_start = frame_start
    scene.frame_end = frame_end
    mid_frame = max(2, frame_end // 2)

    cam = bpy.data.objects.get("MainCamera")
    move = spec.get("camera_movement", "dolly_in")

    if cam:
        if move == "dolly_in":
            start_loc, end_loc = (0.0, -4.9, 1.65), (0.0, -3.65, 1.45)
        elif move == "orbit_right":
            start_loc, end_loc = (-1.4, -4.5, 1.75), (1.3, -4.4, 1.55)
        elif move == "orbit_left":
            start_loc, end_loc = (1.4, -4.5, 1.75), (-1.3, -4.4, 1.55)
        elif move == "pan_up":
            start_loc, end_loc = (0.0, -4.5, 0.95), (0.0, -4.2, 2.05)
        else:  # dramatic_push
            start_loc, end_loc = (0.55, -5.0, 1.8), (0.0, -3.4, 1.42)

        cam.location = start_loc
        cam.keyframe_insert(data_path="location", frame=frame_start)
        cam.location = end_loc
        cam.keyframe_insert(data_path="location", frame=frame_end)

    root = bpy.data.objects.get("SubjectRoot")
    if root:
        base_z = root.location.z
        root.rotation_euler = (0.0, 0.0, -0.18)
        root.keyframe_insert(data_path="rotation_euler", frame=frame_start)
        root.rotation_euler = (0.0, 0.0, 0.22)
        root.keyframe_insert(data_path="rotation_euler", frame=frame_end)

        root.location.z = base_z
        root.keyframe_insert(data_path="location", frame=frame_start)
        root.location.z = base_z + 0.08
        root.keyframe_insert(data_path="location", frame=mid_frame)
        root.location.z = base_z
        root.keyframe_insert(data_path="location", frame=frame_end)

    # Animate character limbs / gyro / gears / heartbeat / shockwave if present
    for obj in bpy.data.objects:
        if obj.name == "HeadPivot":
            obj.rotation_euler = (0.0, 0.0, -0.15)
            obj.keyframe_insert(data_path="rotation_euler", frame=frame_start)
            obj.rotation_euler = (0.08, 0.0, 0.18)
            obj.keyframe_insert(data_path="rotation_euler", frame=frame_end)
        elif obj.name == "ArmPivot_R":
            obj.rotation_euler = (0.0, 0.0, 0.0)
            obj.keyframe_insert(data_path="rotation_euler", frame=frame_start)
            obj.rotation_euler = (-0.85, 0.25, 0.0)
            obj.keyframe_insert(data_path="rotation_euler", frame=mid_frame)
            obj.rotation_euler = (-0.25, 0.05, 0.0)
            obj.keyframe_insert(data_path="rotation_euler", frame=frame_end)
        elif obj.name == "PulseGroup":
            for f in range(frame_start, frame_end + 1, 12):
                s = 1.12 if ((f // 12) % 2 == 1) else 1.0
                obj.scale = (s, s, s)
                obj.keyframe_insert(data_path="scale", frame=f)
        elif obj.name == "OrbitPivot":
            obj.rotation_euler = (0.0, 0.0, 0.0)
            obj.keyframe_insert(data_path="rotation_euler", frame=frame_start)
            obj.rotation_euler = (0.0, 0.0, math.tau)
            obj.keyframe_insert(data_path="rotation_euler", frame=frame_end)
        elif obj.name == "Gear_A":
            obj.rotation_euler[2] = 0.0
            obj.keyframe_insert(data_path="rotation_euler", frame=frame_start)
            obj.rotation_euler[2] = math.tau
            obj.keyframe_insert(data_path="rotation_euler", frame=frame_end)
        elif obj.name == "Gear_B":
            obj.rotation_euler[2] = 0.0
            obj.keyframe_insert(data_path="rotation_euler", frame=frame_start)
            obj.rotation_euler[2] = -math.tau * 1.33
            obj.keyframe_insert(data_path="rotation_euler", frame=frame_end)
        elif obj.name == "GyroRing_1":
            obj.rotation_euler[1] = 0.0
            obj.keyframe_insert(data_path="rotation_euler", frame=frame_start)
            obj.rotation_euler[1] = math.tau
            obj.keyframe_insert(data_path="rotation_euler", frame=frame_end)
        elif obj.name == "GyroRing_2":
            obj.rotation_euler[1] = 0.0
            obj.keyframe_insert(data_path="rotation_euler", frame=frame_start)
            obj.rotation_euler[1] = -math.tau * 1.33
            obj.keyframe_insert(data_path="rotation_euler", frame=frame_end)
        elif obj.name == "ShockwaveRing":
            base_s = Vector(obj.scale)
            obj.scale = base_s * 0.88
            obj.keyframe_insert(data_path="scale", frame=frame_start)
            obj.scale = base_s * 1.14
            obj.keyframe_insert(data_path="scale", frame=mid_frame)
            obj.scale = base_s * 0.96
            obj.keyframe_insert(data_path="scale", frame=frame_end)

    out_blend.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))


def render_scene(
    frames_dir: Path,
    quality: str,
    engine: str,
    width: int,
    height: int,
    fps: int,
) -> None:
    scene = bpy.context.scene
    frames_dir.mkdir(parents=True, exist_ok=True)

    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.filepath = str(frames_dir / "frame_#####")

    scene.render.engine = engine
    if engine == "CYCLES":
        scene.cycles.device = "CPU"
        scene.cycles.use_adaptive_sampling = True
        scene.cycles.use_denoising = True
        scene.cycles.max_bounces = 2
        scene.cycles.diffuse_bounces = 1
        scene.cycles.glossy_bounces = 1
        scene.cycles.transmission_bounces = 0
        scene.cycles.transparent_max_bounces = 2
        if quality == "high":
            scene.cycles.samples = 32
            scene.cycles.adaptive_threshold = 0.02
        elif quality == "medium":
            scene.cycles.samples = 16
            scene.cycles.adaptive_threshold = 0.04
        else:
            scene.cycles.samples = 6
            scene.cycles.adaptive_threshold = 0.08
    elif engine == "BLENDER_EEVEE_NEXT":
        scene.eevee.taa_render_samples = 8 if quality == "fast" else (16 if quality == "medium" else 32)
        if hasattr(scene.eevee, "use_shadows"):
            scene.eevee.use_shadows = True
        if hasattr(scene.eevee, "shadow_resolution_scale"):
            scene.eevee.shadow_resolution_scale = 0.5 if quality == "fast" else 1.0
    elif engine == "BLENDER_WORKBENCH":
        scene.display.shading.light = "STUDIO"
        scene.display.shading.color_type = "MATERIAL"
        scene.display.shading.show_specular_highlight = True
        scene.display.shading.show_shadows = True
        scene.display.shading.show_cavity = True
        scene.display.shading.background_type = "VIEWPORT"
        scene.display.shading.background_color = (0.04, 0.055, 0.095)
        scene.display.render_aa = "8" if quality != "fast" else "5"

    bpy.ops.render.render(animation=True)


def main() -> None:
    args = _parse_args()
    if args.command == "build":
        spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
        build_scene(spec, Path(args.out))
    elif args.command == "animate":
        spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
        animate_scene(spec, Path(args.out))
    elif args.command == "render":
        render_scene(
            Path(args.frames_dir),
            quality=args.quality,
            engine=args.engine,
            width=args.width,
            height=args.height,
            fps=args.fps,
        )


if __name__ == "__main__":
    main()
