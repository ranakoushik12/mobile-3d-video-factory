"""Headless Blender Python (bpy) 3D scene builder, animator, and CPU renderer.

Aligned with commercial 3D explainer shorts aesthetics:
- Bright teal (#4EA6BC) studio backdrop (or deep space for cosmos scenes)
- Real textured rigged human .glb import grounded at z=0
- Side-by-side X-ray / anatomy / physics 3D models + glossy 3D arrows
- Crisp Pillow-textured 3D prop callout cards
- Continuous camera motion with whip-pan transition accents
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

TEAL_STUDIO_RGB = (0.306, 0.651, 0.737)  # #4EA6BC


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
    p_ren.add_argument("--engine", default="BLENDER_WORKBENCH")
    p_ren.add_argument("--width", type=int, default=720)
    p_ren.add_argument("--height", type=int, default=1280)
    p_ren.add_argument("--fps", type=int, default=24)

    return parser.parse_args(argv)


def _hex_to_rgba(hex_color: str, alpha: float = 1.0) -> tuple[float, float, float, float]:
    c = hex_color.lstrip("#")
    if len(c) != 6:
        return (0.0, 0.85, 1.0, alpha)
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
    image_path: str | None = None,
) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    col = emission_color if emission_color else base_color
    mat.diffuse_color = (col[0], col[1], col[2], alpha)
    mat.metallic = metallic
    mat.roughness = roughness
    mat.use_nodes = True

    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = base_color
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        if "Alpha" in bsdf.inputs:
            bsdf.inputs["Alpha"].default_value = alpha
        if emission_color and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = emission_color
            bsdf.inputs["Emission Strength"].default_value = emission_strength
        if image_path and Path(image_path).exists():
            tex_node = nt.nodes.new("ShaderNodeTexImage")
            tex_node.image = bpy.data.images.load(str(image_path))
            nt.links.new(tex_node.outputs["Color"], bsdf.inputs["Base Color"])
            nt.nodes.active = tex_node
    return mat


def _clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def _setup_world_and_lights(preset: str, accent_rgba: tuple[float, float, float, float]) -> None:
    scene = bpy.context.scene
    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        if preset == "planetary_cosmos":
            world.color = (0.01, 0.015, 0.03)
            bg.inputs["Color"].default_value = (0.01, 0.015, 0.03, 1.0)
            bg.inputs["Strength"].default_value = 0.8
        elif preset == "timing_gate":
            # Linear RGB for the bright cyan commercial studio of the timing-attack short
            world.color = (0.010, 0.45, 0.73)
            bg.inputs["Color"].default_value = (0.010, 0.45, 0.73, 1.0)
            bg.inputs["Strength"].default_value = 1.0
        else:
            # Linear RGB equivalent of #4EA6BC so Workbench WORLD background renders bright teal
            world.color = (0.078, 0.38, 0.50)
            bg.inputs["Color"].default_value = (0.078, 0.38, 0.50, 1.0)
            bg.inputs["Strength"].default_value = 1.0

    # Bright commercial 3-point studio lights
    bpy.ops.object.light_add(type="AREA", location=(3.5, -4.0, 4.8))
    key = bpy.context.active_object
    key.name = "KeyLight"
    key.data.energy = 520.0
    key.data.size = 3.5
    key.data.color = (1.0, 0.98, 0.95)
    key.rotation_euler = (math.radians(52), 0.0, math.radians(38))

    bpy.ops.object.light_add(type="AREA", location=(-4.0, -3.5, 3.2))
    fill = bpy.context.active_object
    fill.name = "FillLight"
    fill.data.energy = 260.0
    fill.data.size = 4.5
    fill.data.color = (0.75, 0.90, 1.0)
    fill.rotation_euler = (math.radians(65), 0.0, math.radians(-45))

    bpy.ops.object.light_add(type="AREA", location=(0.0, 3.8, 3.5))
    rim = bpy.context.active_object
    rim.name = "RimLight"
    rim.data.energy = 380.0
    rim.data.size = 3.0
    rim.data.color = accent_rgba[:3]
    rim.rotation_euler = (math.radians(-55), 0.0, 0.0)


def _add_studio_stage(preset: str) -> None:
    if preset == "planetary_cosmos":
        return
    if preset == "timing_gate":
        # Glossy black conveyor running away from camera, with blue side rails.
        belt_mat = _make_material("ConveyorBelt", (0.035, 0.045, 0.065, 1.0), metallic=0.35, roughness=0.18)
        rail_mat = _make_material("ConveyorRail", (0.055, 0.19, 0.72, 1.0), metallic=0.35, roughness=0.3)
        _add_smooth_part(bpy.ops.mesh.primitive_cube_add, "ConveyorBelt", (0.0, 0.0, 0.02), (1.45, 9.0, 0.09), belt_mat)
        for side in (-1, 1):
            _add_smooth_part(
                bpy.ops.mesh.primitive_cube_add,
                "ConveyorRail",
                (side * 1.5, 0.0, -0.16),
                (0.16, 9.0, 0.26),
                rail_mat,
            )
        return
    # Soft matte studio floor matching the teal brand studio (#4EA6BC)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=10.0, depth=0.06, location=(0.0, 0.0, -0.03))
    floor = bpy.context.active_object
    floor.name = "StudioFloor"
    floor.data.materials.append(
        _make_material("StudioFloorMat", (0.12, 0.45, 0.56, 1.0), metallic=0.02, roughness=0.75)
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


def _import_human_glb(glb_path: str | None, location_x: float = 0.0, yaw_deg: float = 0.0) -> bpy.types.Object | None:
    """Import a real textured rigged human .glb, normalize height to 1.72m, and ground feet at z=0."""
    if not glb_path or not Path(glb_path).exists():
        return None

    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.import_scene.gltf(filepath=str(glb_path))
    imported = list(bpy.context.selected_objects)
    if not imported:
        return None

    root = bpy.data.objects.new("HumanCharacterRoot", None)
    bpy.context.collection.objects.link(root)

    for obj in imported:
        if obj.parent is None:
            obj.parent = root

    bpy.context.view_layer.update()

    # Compute world-space mesh bounds
    min_z = float("inf")
    max_z = float("-inf")
    for obj in imported:
        if obj.type == "MESH":
            for corner in obj.bound_box:
                wc = obj.matrix_world @ Vector(corner)
                min_z = min(min_z, wc.z)
                max_z = max(max_z, wc.z)

    if math.isfinite(min_z) and math.isfinite(max_z) and (max_z - min_z) > 0.01:
        height = max_z - min_z
        scale_factor = 1.72 / height
        root.scale = (scale_factor, scale_factor, scale_factor)
        bpy.context.view_layer.update()

        # Recompute min_z after scaling so feet touch z=0 cleanly
        min_z2 = float("inf")
        for obj in imported:
            if obj.type == "MESH":
                for corner in obj.bound_box:
                    wc = obj.matrix_world @ Vector(corner)
                    min_z2 = min(min_z2, wc.z)
        root.location = (location_x, 0.0, -min_z2)
    else:
        root.location = (location_x, 0.0, 0.0)

    root.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
    return root


def _add_prop_card(image_path: str | None, location: tuple[float, float, float]) -> bpy.types.Object | None:
    """Add a clean textured 3D callout prop card (facing -Y camera) with readable text."""
    if not image_path or not Path(image_path).exists():
        return None

    bpy.ops.mesh.primitive_plane_add(size=1.0, location=location, rotation=(math.radians(90), 0.0, 0.0))
    card = bpy.context.active_object
    card.name = "PropCalloutCard"
    card.scale = (0.95, 0.475, 1.0)
    mat = _make_material("PropCardMat", (1.0, 1.0, 1.0, 1.0), metallic=0.0, roughness=0.4, image_path=image_path)
    card.data.materials.append(mat)
    return card


def _add_3d_arrow(location: tuple[float, float, float], accent_rgba: tuple[float, float, float, float], point_right: bool = True) -> bpy.types.Object:
    """Create a glossy extruded 3D directional arrow matching reference arrow callouts."""
    mesh = bpy.data.meshes.new("ArrowMesh")
    bm = bmesh.new()
    pts = [
        (-0.22, -0.05),
        (0.06, -0.05),
        (0.06, -0.12),
        (0.24, 0.0),
        (0.06, 0.12),
        (0.06, 0.05),
        (-0.22, 0.05),
    ]
    if not point_right:
        pts = [(-x, y) for x, y in reversed(pts)]
    front = [bm.verts.new((x, -0.03, y)) for x, y in pts]
    back = [bm.verts.new((x, 0.03, y)) for x, y in pts]
    bm.faces.new(front)
    bm.faces.new(list(reversed(back)))
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([back[i], back[j], front[j], front[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("Arrow3D", mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.data.materials.append(
        _make_material("ArrowMat", accent_rgba, metallic=0.2, roughness=0.25, emission_color=accent_rgba, emission_strength=1.5)
    )
    return obj


def _build_anatomy_brain_overlay(accent_rgba: tuple[float, float, float, float], location: tuple[float, float, float]) -> bpy.types.Object:
    root = bpy.data.objects.new("SubjectRoot", None)
    bpy.context.collection.objects.link(root)
    root.location = location

    glass_mat = _make_material("CraniumGlass", (0.75, 0.92, 1.0, 1.0), metallic=0.1, roughness=0.15, alpha=0.26)
    brain_mat = _make_material("BrainTissue", (0.94, 0.50, 0.58, 1.0), metallic=0.05, roughness=0.4)
    core_mat = _make_material("NeuralCore", accent_rgba, emission_color=accent_rgba, emission_strength=4.5)

    _add_smooth_part(bpy.ops.mesh.primitive_uv_sphere_add, "CraniumShell", (0.0, 0.0, 0.0), (0.44, 0.50, 0.48), glass_mat, root)
    _add_smooth_part(bpy.ops.mesh.primitive_uv_sphere_add, "Hemisphere_L", (-0.13, 0.0, 0.04), (0.18, 0.30, 0.24), brain_mat, root)
    _add_smooth_part(bpy.ops.mesh.primitive_uv_sphere_add, "Hemisphere_R", (0.13, 0.0, 0.04), (0.18, 0.30, 0.24), brain_mat, root)
    _add_smooth_part(bpy.ops.mesh.primitive_uv_sphere_add, "CerebellumCore", (0.0, 0.14, -0.16), (0.16, 0.14, 0.12), core_mat, root)

    for i in range(6):
        ang = (i / 6.0) * math.tau
        loc = (math.cos(ang) * 0.25, math.sin(ang) * 0.25, 0.08 + 0.1 * math.sin(i * 1.5))
        _add_smooth_part(bpy.ops.mesh.primitive_uv_sphere_add, f"Synapse_{i}", loc, (0.045, 0.045, 0.045), core_mat, root)

    _add_smooth_part(
        bpy.ops.mesh.primitive_torus_add,
        "ShockwaveRing",
        (0.0, 0.0, 0.0),
        (0.56, 0.56, 0.56),
        core_mat,
        root,
        (math.radians(22), math.radians(-12), 0.0),
        major_radius=1.0,
        minor_radius=0.03,
        major_segments=48,
        minor_segments=14,
    )
    return root


def _build_anatomy_heart_overlay(accent_rgba: tuple[float, float, float, float], location: tuple[float, float, float]) -> bpy.types.Object:
    root = bpy.data.objects.new("SubjectRoot", None)
    bpy.context.collection.objects.link(root)
    root.location = location

    organ_mat = _make_material("HeartMuscle", (0.82, 0.14, 0.20, 1.0), metallic=0.05, roughness=0.35)
    vessel_mat = _make_material("VesselBlue", (0.18, 0.42, 0.88, 1.0), metallic=0.1, roughness=0.3)
    glow_mat = _make_material("PulseGlow", accent_rgba, emission_color=accent_rgba, emission_strength=3.5)

    pulse_group = bpy.data.objects.new("PulseGroup", None)
    bpy.context.collection.objects.link(pulse_group)
    pulse_group.parent = root

    _add_smooth_part(bpy.ops.mesh.primitive_uv_sphere_add, "ChamberMain", (0.0, 0.0, 0.0), (0.32, 0.28, 0.40), organ_mat, pulse_group, (0.15, -0.2, 0.0))
    _add_smooth_part(bpy.ops.mesh.primitive_uv_sphere_add, "ChamberUpper", (-0.15, -0.02, 0.22), (0.18, 0.16, 0.19), organ_mat, pulse_group)
    _add_smooth_part(bpy.ops.mesh.primitive_cylinder_add, "VenaCava", (0.18, 0.02, 0.26), (0.07, 0.07, 0.24), vessel_mat, pulse_group)
    _add_smooth_part(bpy.ops.mesh.primitive_torus_add, "ShockwaveRing", (0.0, 0.0, 0.0), (0.50, 0.50, 0.50), glow_mat, root, (math.radians(20), 0.0, 0.0), major_radius=1.0, minor_radius=0.03)
    return root


def _build_planetary_cosmos(accent_rgba: tuple[float, float, float, float]) -> bpy.types.Object:
    root = bpy.data.objects.new("SubjectRoot", None)
    bpy.context.collection.objects.link(root)
    root.location = (0.0, 0.0, 1.25)

    planet_mat = _make_material("PlanetBody", (0.14, 0.46, 0.86, 1.0), metallic=0.1, roughness=0.45)
    ring_mat = _make_material("PlanetRing", accent_rgba, emission_color=accent_rgba, emission_strength=2.2)
    moon_mat = _make_material("MoonBody", (0.82, 0.84, 0.88, 1.0), metallic=0.05, roughness=0.6)
    star_mat = _make_material("StarGlow", (1.0, 0.96, 0.88, 1.0), emission_color=(1.0, 0.96, 0.88, 1.0), emission_strength=5.0)

    _add_smooth_part(bpy.ops.mesh.primitive_uv_sphere_add, "Planet", (0.0, 0.0, 0.0), (0.62, 0.62, 0.62), planet_mat, root)
    _add_smooth_part(bpy.ops.mesh.primitive_torus_add, "ShockwaveRing", (0.0, 0.0, 0.0), (1.05, 1.05, 0.22), ring_mat, root, (math.radians(22), math.radians(-12), 0.0), major_radius=1.0, minor_radius=0.035)

    orbit_pivot = bpy.data.objects.new("OrbitPivot", None)
    bpy.context.collection.objects.link(orbit_pivot)
    orbit_pivot.parent = root
    _add_smooth_part(bpy.ops.mesh.primitive_uv_sphere_add, "Moon", (1.15, 0.0, 0.14), (0.15, 0.15, 0.15), moon_mat, orbit_pivot)

    for i in range(20):
        ang = i * 0.85
        r = 2.4 + (i % 4) * 0.55
        loc = (math.cos(ang) * r, 1.8 + (i % 3) * 0.8, 0.6 + math.sin(ang * 1.3) * 1.4)
        _add_smooth_part(bpy.ops.mesh.primitive_uv_sphere_add, f"Star_{i}", loc, (0.03, 0.03, 0.03), star_mat)
    return root


def _create_gear_mesh(name: str, teeth: int, radius: float, depth: float) -> bpy.types.Mesh:
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    steps = teeth * 4
    verts_top, verts_bot = [], []
    for i in range(steps):
        ang = (i / steps) * math.tau
        r = radius + (0.08 if (i % 4) in (1, 2) else 0.0)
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


def _build_mechanical_physics_overlay(accent_rgba: tuple[float, float, float, float], location: tuple[float, float, float]) -> bpy.types.Object:
    root = bpy.data.objects.new("SubjectRoot", None)
    bpy.context.collection.objects.link(root)
    root.location = location

    brass_mat = _make_material("GearMetal", (0.90, 0.70, 0.25, 1.0), metallic=0.88, roughness=0.22)
    steel_mat = _make_material("SteelMetal", (0.76, 0.80, 0.86, 1.0), metallic=0.92, roughness=0.2)

    p1 = bpy.data.objects.new("GearPivot_A", None)
    bpy.context.collection.objects.link(p1)
    p1.parent = root
    p1.location = (-0.18, 0.0, 0.12)
    p1.rotation_euler = (math.radians(90), 0.0, 0.0)
    g1 = bpy.data.objects.new("Gear_A", _create_gear_mesh("GearMeshA", 12, 0.30, 0.10))
    bpy.context.collection.objects.link(g1)
    g1.parent = p1
    g1.data.materials.append(brass_mat)

    p2 = bpy.data.objects.new("GearPivot_B", None)
    bpy.context.collection.objects.link(p2)
    p2.parent = root
    p2.location = (0.28, 0.0, -0.10)
    p2.rotation_euler = (math.radians(90), 0.0, 0.0)
    g2 = bpy.data.objects.new("Gear_B", _create_gear_mesh("GearMeshB", 9, 0.22, 0.10))
    bpy.context.collection.objects.link(g2)
    g2.parent = p2
    g2.data.materials.append(steel_mat)
    return root


def _build_energy_core_overlay(accent_rgba: tuple[float, float, float, float], location: tuple[float, float, float]) -> bpy.types.Object:
    root = bpy.data.objects.new("SubjectRoot", None)
    bpy.context.collection.objects.link(root)
    root.location = location

    metal_mat = _make_material("GyroMetal", (0.22, 0.26, 0.34, 1.0), metallic=0.88, roughness=0.22)
    core_mat = _make_material("PlasmaCore", accent_rgba, emission_color=accent_rgba, emission_strength=4.5)

    _add_smooth_part(bpy.ops.mesh.primitive_ico_sphere_add, "PlasmaCore", (0.0, 0.0, 0.0), (0.22, 0.22, 0.22), core_mat, root, subdivisions=3)
    _add_smooth_part(bpy.ops.mesh.primitive_torus_add, "GyroRing_1", (0.0, 0.0, 0.0), (0.38, 0.38, 0.38), metal_mat, root, (0.45, 0.25, 0.0), major_radius=1.0, minor_radius=0.06)
    _add_smooth_part(bpy.ops.mesh.primitive_torus_add, "GyroRing_2", (0.0, 0.0, 0.0), (0.50, 0.50, 0.50), metal_mat, root, (-0.55, 0.72, 0.2), major_radius=1.0, minor_radius=0.05)
    _add_smooth_part(bpy.ops.mesh.primitive_torus_add, "ShockwaveRing", (0.0, 0.0, 0.0), (0.62, 0.62, 0.62), core_mat, root, (math.radians(18), 0.0, 0.0), major_radius=1.0, minor_radius=0.03)
    return root


def _build_timing_gate_overlay(accent_rgba: tuple[float, float, float, float], location: tuple[float, float, float], letter: str = "A", timer: str = "2 ms", status: str = "pass") -> bpy.types.Object:
    """Grey letter-scanner gate on the conveyor, blue 3D letter and red stopwatch text."""
    root = bpy.data.objects.new("SubjectRoot", None)
    bpy.context.collection.objects.link(root)
    root.location = location

    metal = _make_material("ScannerMetal", (0.36, 0.40, 0.46, 1.0), metallic=0.8, roughness=0.28)
    screen_mat = _make_material("ScannerScreen", (0.01, 0.02, 0.04, 1.0), metallic=0.1, roughness=0.4)
    blue_mat = _make_material("BlueLetter", (0.045, 0.16, 0.88, 1.0), metallic=0.35, roughness=0.2)
    ok_mat = _make_material(
        "StatusLight",
        (0.1, 0.9, 0.35, 1.0) if status != "fail" else (1.0, 0.12, 0.18, 1.0),
        emission_color=(0.1, 0.9, 0.35, 1.0) if status != "fail" else (1.0, 0.12, 0.18, 1.0),
        emission_strength=3.0,
    )
    timer_mat = _make_material("TimerRed", (1.0, 0.09, 0.14, 1.0), emission_color=(1.0, 0.09, 0.14, 1.0), emission_strength=2.0)

    # gate frame
    for side in (-1, 1):
        _add_smooth_part(bpy.ops.mesh.primitive_cube_add, "GatePost", (side * 1.05, 0.0, 1.15), (0.10, 0.14, 1.1), metal, root)
    _add_smooth_part(bpy.ops.mesh.primitive_cube_add, "GateTop", (0.0, 0.0, 2.22), (1.18, 0.14, 0.10), metal, root)
    _add_smooth_part(bpy.ops.mesh.primitive_cube_add, "GateScreen", (0.0, -0.16, 1.48), (0.52, 0.05, 0.28), screen_mat, root)
    _add_smooth_part(bpy.ops.mesh.primitive_ico_sphere_add, "GateStatus", (0.0, -0.23, 1.48), (0.13, 0.13, 0.13), ok_mat, root, subdivisions=2)
    for side in (-1, 1):
        _add_smooth_part(bpy.ops.mesh.primitive_cube_add, "GateLightStrip", (side * 0.82, -0.1, 1.1), (0.025, 0.03, 0.8), ok_mat, root)

    # extruded blue 3D letter on the belt
    bpy.ops.object.text_add(location=(0.0, -0.45, 0.85), rotation=(math.radians(90), 0.0, 0.0))
    glyph = bpy.context.active_object
    glyph.name = "BlueLetter"
    glyph.data.body = (letter or "A")[:1]
    glyph.data.size = 0.92
    glyph.data.extrude = 0.06
    glyph.data.bevel_depth = 0.012
    glyph.data.align_x = "CENTER"
    glyph.data.align_y = "CENTER"
    glyph.data.materials.append(blue_mat)
    glyph.parent = root

    # red stopwatch-style timer above the gate
    bpy.ops.object.text_add(location=(0.0, -0.25, 2.65), rotation=(math.radians(90), 0.0, 0.0))
    stopwatch = bpy.context.active_object
    stopwatch.name = "TimerText"
    stopwatch.data.body = timer
    stopwatch.data.size = 0.38
    stopwatch.data.extrude = 0.01
    stopwatch.data.align_x = "CENTER"
    stopwatch.data.align_y = "CENTER"
    stopwatch.data.materials.append(timer_mat)
    stopwatch.parent = root
    return root


def _setup_camera_rig(preset: str) -> bpy.types.Object:
    if preset == "planetary_cosmos":
        target_loc = (0.0, 0.0, 1.25)
    elif preset == "timing_gate":
        target_loc = (0.0, 0.0, 1.25)
    else:
        target_loc = (0.0, 0.0, 1.15)
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=target_loc)
    target = bpy.context.active_object
    target.name = "CameraTarget"

    cam_loc = (0.0, -7.4, 1.65) if preset == "timing_gate" else (0.0, -3.55, 1.22)
    bpy.ops.object.camera_add(location=cam_loc)
    cam = bpy.context.active_object
    cam.name = "MainCamera"
    cam.data.lens = 30.0 if preset == "timing_gate" else 40.0

    track = cam.constraints.new(type="TRACK_TO")
    track.target = target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"

    bpy.context.scene.camera = cam
    return cam


def build_scene(spec: dict[str, Any], out_blend: Path) -> None:
    _clear_scene()
    preset = spec.get("visual_preset", "stylized_human")
    accent_rgba = _hex_to_rgba(spec.get("accent_color", "#00E5FF"))
    _setup_world_and_lights(preset, accent_rgba)
    _add_studio_stage(preset)

    human_glb = spec.get("human_glb_path")
    prop_tex = spec.get("prop_texture_path")

    if preset == "planetary_cosmos":
        _build_planetary_cosmos(accent_rgba)
        _add_prop_card(prop_tex, (0.0, -0.2, 2.15))
    elif preset == "timing_gate":
        # One hero gate per scene; the script sets the beat through scene_number.
        idx = int(spec.get("scene_number", 1))
        letter = {1: "P", 2: "A", 3: "O"}.get(idx, "A")
        timer = {1: "2 ms", 2: "6 ms", 3: "18 ms"}.get(idx, "12 ms")
        status = "fail" if idx == 1 else "pass"
        _build_timing_gate_overlay(accent_rgba, (0.0, -0.35, 0.0), letter, timer, status)
        card = _add_prop_card(prop_tex, (2.05, -0.45, 2.25))
        if card is not None:
            card.scale = (0.62, 0.31, 1.0)
    elif preset == "stylized_human":
        # Hero lead character centered on bright teal studio backdrop
        _import_human_glb(human_glb, location_x=-0.22, yaw_deg=14.0)
        _add_prop_card(prop_tex, (0.48, -0.05, 1.82))
        _add_3d_arrow((0.28, -0.05, 1.38), accent_rgba, point_right=True)
    else:
        # Side-by-side human + X-ray/mechanism cutaway + prop card (ref 35 composition)
        _import_human_glb(human_glb, location_x=-0.42, yaw_deg=22.0)
        overlay_loc = (0.46, 0.0, 1.22)
        if preset == "anatomy_brain":
            _build_anatomy_brain_overlay(accent_rgba, overlay_loc)
        elif preset == "anatomy_heart":
            _build_anatomy_heart_overlay(accent_rgba, overlay_loc)
        elif preset == "mechanical_physics":
            _build_mechanical_physics_overlay(accent_rgba, overlay_loc)
        else:
            _build_energy_core_overlay(accent_rgba, overlay_loc)

        _add_3d_arrow((0.02, -0.1, 1.42), accent_rgba, point_right=True)
        _add_prop_card(prop_tex, (0.46, -0.1, 1.92))

    _setup_camera_rig(preset)
    out_blend.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))


def animate_scene(spec: dict[str, Any], out_blend: Path) -> None:
    scene = bpy.context.scene
    frame_start = 1
    frame_end = max(12, int(spec.get("frame_count", 72)))
    scene.frame_start = frame_start
    scene.frame_end = frame_end
    mid_frame = max(2, frame_end // 2)
    whip_start = max(frame_start + 4, frame_end - 4)

    cam = bpy.data.objects.get("MainCamera")
    move = spec.get("camera_movement", "hook_push_arc")
    timing_gate = spec.get("visual_preset") == "timing_gate"

    if cam:
        if timing_gate:
            if move == "studio_orbit_right":
                start_loc, mid_loc, end_loc = (-1.6, -7.9, 1.75), (0.15, -7.1, 1.65), (1.7, -6.5, 1.55)
            elif move == "whip_pan_zoom":
                start_loc, mid_loc, end_loc = (-1.8, -8.1, 1.60), (0.2, -6.9, 1.70), (1.9, -6.0, 1.60)
            else:  # hook_push_arc and any other move
                start_loc, mid_loc, end_loc = (-1.7, -8.0, 1.72), (-0.3, -7.2, 1.65), (1.3, -6.3, 1.55)
        elif move == "hook_push_arc":
            start_loc, mid_loc, end_loc = (-0.35, -3.75, 1.32), (0.05, -3.35, 1.25), (1.35, -3.15, 1.22)
        elif move == "studio_orbit_right":
            start_loc, mid_loc, end_loc = (-0.65, -3.65, 1.28), (0.25, -3.45, 1.24), (1.20, -3.20, 1.22)
        elif move == "studio_orbit_left":
            start_loc, mid_loc, end_loc = (0.65, -3.65, 1.28), (-0.25, -3.45, 1.24), (-1.20, -3.20, 1.22)
        elif move == "whip_pan_zoom":
            start_loc, mid_loc, end_loc = (-0.50, -3.85, 1.18), (0.15, -3.15, 1.25), (1.40, -2.95, 1.26)
        else:  # dramatic_push
            start_loc, mid_loc, end_loc = (0.25, -3.80, 1.30), (0.0, -3.20, 1.22), (-0.15, -2.90, 1.20)

        cam.location = start_loc
        cam.keyframe_insert(data_path="location", frame=frame_start)
        cam.location = mid_loc
        cam.keyframe_insert(data_path="location", frame=whip_start)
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
        root.location.z = base_z + 0.06
        root.keyframe_insert(data_path="location", frame=mid_frame)
        root.location.z = base_z
        root.keyframe_insert(data_path="location", frame=frame_end)

    for obj in bpy.data.objects:
        if obj.name == "PropCalloutCard":
            base_s = Vector(obj.scale)
            obj.scale = base_s * 0.85
            obj.keyframe_insert(data_path="scale", frame=frame_start)
            obj.scale = base_s * 1.02
            obj.keyframe_insert(data_path="scale", frame=min(frame_end, frame_start + 8))
            obj.scale = base_s
            obj.keyframe_insert(data_path="scale", frame=frame_end)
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
            obj.scale = base_s * 0.90
            obj.keyframe_insert(data_path="scale", frame=frame_start)
            obj.scale = base_s * 1.12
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
        scene.cycles.samples = 32 if quality == "high" else (16 if quality == "medium" else 6)
    elif engine == "BLENDER_EEVEE_NEXT":
        scene.eevee.taa_render_samples = 32 if quality == "high" else (16 if quality == "medium" else 8)
    elif engine == "BLENDER_WORKBENCH":
        scene.display.shading.light = "STUDIO"
        scene.display.shading.color_type = "TEXTURE"
        scene.display.shading.show_specular_highlight = True
        scene.display.shading.show_shadows = True
        scene.display.shading.show_cavity = True
        scene.display.shading.background_type = "WORLD"
        has_planet = bpy.data.objects.get("Planet") is not None
        if scene.world:
            scene.world.color = (0.01, 0.015, 0.03) if has_planet else (0.078, 0.38, 0.50)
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
