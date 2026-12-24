"""
Aether9 — Automated Unreal Engine 5 Asset Audit Toolkit (Read-Only)
=================================================================
Non-destructive UE5 Editor Python script that scans a target Content directory
for high-cost assets affecting constrained hardware (AMD RX 560X 4 GB / Xbox Series S).

Safety Guarantees:
- Strictly READ-ONLY: never deletes, renames, compresses, or modifies any asset.
- Outputs JSON and CSV reports under <ProjectSavedDir>/Aether9Audit/.
- Compatible with Unreal Engine 5.1+ Python Editor Script Plugin.

Usage inside UE5 Editor Python Console:
    py "aether9_asset_audit.py"
"""

from __future__ import annotations

import csv
import datetime
import json
import os
from pathlib import Path
from typing import Any, Dict, List

try:
    import unreal  # type: ignore
except ImportError:
    unreal = None


# Thresholds calibrated for constrained hardware (RX 560X 4 GB / non-Nanite raster)
THRESHOLDS: Dict[str, Any] = {
    "scan_path": "/Game",
    "max_texture_dim": 2048,
    "flag_4k_dim": 4096,
    "max_static_mesh_tris": 60000,
    "max_material_slots": 6,
    "max_material_texture_samples": 10,
    "min_expected_lods": 3,
    "max_sound_wave_mb": 10.0,
}


def _safe_get_editor_property(obj: Any, prop_name: str, default: Any = None) -> Any:
    try:
        return obj.get_editor_property(prop_name)
    except Exception:
        return default


def audit_texture(asset_data: Any, asset: Any) -> Dict[str, Any]:
    size_x = int(asset.blueprint_get_size_x())
    size_y = int(asset.blueprint_get_size_y())
    never_stream = bool(_safe_get_editor_property(asset, "never_stream", False))
    virtual_stream = bool(_safe_get_editor_property(asset, "virtual_texture_streaming", False))
    compression = str(_safe_get_editor_property(asset, "compression_settings", "Unknown"))
    tex_group = str(_safe_get_editor_property(asset, "lod_group", "Unknown"))
    srgb = bool(_safe_get_editor_property(asset, "srgb", False))
    mip_gen = str(_safe_get_editor_property(asset, "mip_gen_settings", "Unknown"))

    flags: List[str] = []
    max_dim = max(size_x, size_y)
    if max_dim >= THRESHOLDS["flag_4k_dim"]:
        flags.append("OVERSIZED_4K_PLUS")
    elif max_dim > THRESHOLDS["max_texture_dim"]:
        flags.append("ABOVE_2K_TARGET")
    if never_stream and max_dim >= 1024:
        flags.append("NON_STREAMING_LARGE")
    if mip_gen in ("TMGS_NoMipmaps", "NoMipmaps") and max_dim >= 512 and "UI" not in tex_group:
        flags.append("MISSING_MIPMAPS")
    if "Normal" in compression and srgb:
        flags.append("NORMAL_MAP_SRGB_ERROR")

    return {
        "asset_path": str(asset_data.package_name),
        "asset_name": str(asset_data.asset_name),
        "asset_class": "Texture2D",
        "width": size_x,
        "height": size_y,
        "compression": compression,
        "lod_group": tex_group,
        "never_stream": never_stream,
        "virtual_texture_streaming": virtual_stream,
        "srgb": srgb,
        "flags": flags,
        "recommendation": (
            "Cap max texture size via Texture Group / LOD Bias; enable streaming; verify BC5/BC7/BC1 format."
            if flags
            else "OK"
        ),
    }


def audit_static_mesh(asset_data: Any, asset: Any) -> Dict[str, Any]:
    num_lods = int(asset.get_num_lods())
    num_sections = int(asset.get_num_sections(0)) if num_lods > 0 else 0
    static_materials = _safe_get_editor_property(asset, "static_materials", [])
    material_slots = len(static_materials) if static_materials is not None else num_sections
    nanite_settings = _safe_get_editor_property(asset, "nanite_settings", None)
    nanite_enabled = bool(_safe_get_editor_property(nanite_settings, "enabled", False)) if nanite_settings else False

    body_setup = _safe_get_editor_property(asset, "body_setup", None)
    collision_complexity = str(_safe_get_editor_property(body_setup, "collision_trace_flag", "Unknown")) if body_setup else "None"

    mesh_editor_sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    num_tris = int(mesh_editor_sub.get_number_verts(asset, 0)) if mesh_editor_sub else -1
    if mesh_editor_sub and hasattr(mesh_editor_sub, "get_number_triangles"):
        num_tris = int(mesh_editor_sub.get_number_triangles(asset, 0))

    flags: List[str] = []
    if num_lods < THRESHOLDS["min_expected_lods"]:
        flags.append(f"LOW_LOD_COUNT({num_lods})")
    if num_tris > THRESHOLDS["max_static_mesh_tris"]:
        flags.append("HIGH_POLY_LOD0")
    if material_slots > THRESHOLDS["max_material_slots"]:
        flags.append("EXCESSIVE_MATERIAL_SLOTS")
    if "UseComplexAsSimple" in collision_complexity:
        flags.append("COMPLEX_AS_SIMPLE_COLLISION")
    if nanite_enabled:
        flags.append("NANITE_ENABLED_CHECK_FALLBACK")

    return {
        "asset_path": str(asset_data.package_name),
        "asset_name": str(asset_data.asset_name),
        "asset_class": "StaticMesh",
        "lod_count": num_lods,
        "lod0_count": num_tris,
        "material_slots": material_slots,
        "collision_trace_flag": collision_complexity,
        "nanite_enabled": nanite_enabled,
        "flags": flags,
        "recommendation": (
            "Generate LOD0-LOD3 with screen-size transitions, merge redundant material slots, and assign simple convex collision."
            if flags
            else "OK"
        ),
    }


def audit_material(asset_data: Any, asset: Any) -> Dict[str, Any]:
    blend_mode = str(_safe_get_editor_property(asset, "blend_mode", "Unknown"))
    shading_model = str(_safe_get_editor_property(asset, "shading_model", "Unknown"))
    two_sided = bool(_safe_get_editor_property(asset, "two_sided", False))
    flags: List[str] = []

    if "Translucent" in blend_mode:
        flags.append("TRANSLUCENT_OVERDRAW_CHECK")
    if "Masked" in blend_mode and two_sided:
        flags.append("TWO_SIDED_MASKED_OVERDRAW")

    return {
        "asset_path": str(asset_data.package_name),
        "asset_name": str(asset_data.asset_name),
        "asset_class": "Material",
        "blend_mode": blend_mode,
        "shading_model": shading_model,
        "two_sided": two_sided,
        "flags": flags,
        "recommendation": (
            "Convert unique Materials to Material Instances referencing a shared master shader; audit translucency coverage."
            if flags
            else "OK"
        ),
    }


def run_audit(scan_path: str = THRESHOLDS["scan_path"]) -> Dict[str, Any]:
    if unreal is None:
        raise RuntimeError(
            "This script must be executed inside the Unreal Engine 5 Editor Python environment."
        )

    asset_registry = unreal.AssetRegistryHelpers.get_asset_registry()
    assets = asset_registry.get_assets_by_path(scan_path, recursive=True)

    findings: List[Dict[str, Any]] = []
    summary = {
        "textures_scanned": 0,
        "static_meshes_scanned": 0,
        "materials_scanned": 0,
        "flagged_assets": 0,
    }

    for asset_data in assets:
        cls_name = str(asset_data.asset_class_path.asset_name)
        if cls_name not in ("Texture2D", "StaticMesh", "Material"):
            continue

        asset = asset_data.get_asset()
        if asset is None:
            continue

        record: Dict[str, Any]
        if cls_name == "Texture2D":
            summary["textures_scanned"] += 1
            record = audit_texture(asset_data, asset)
        elif cls_name == "StaticMesh":
            summary["static_meshes_scanned"] += 1
            record = audit_static_mesh(asset_data, asset)
        else:
            summary["materials_scanned"] += 1
            record = audit_material(asset_data, asset)

        if record.get("flags"):
            summary["flagged_assets"] += 1
        findings.append(record)

    timestamp = datetime.datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    saved_dir = Path(unreal.Paths.project_saved_dir()) / "Aether9Audit"
    saved_dir.mkdir(parents=True, exist_ok=True)

    report = {
        "generated_utc": timestamp,
        "scan_path": scan_path,
        "thresholds": THRESHOLDS,
        "summary": summary,
        "findings": findings,
    }

    json_path = saved_dir / f"aether9_audit_{timestamp}.json"
    csv_path = saved_dir / f"aether9_audit_{timestamp}.csv"

    with json_path.open("w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)

    fieldnames = ["asset_class", "asset_name", "asset_path", "flags", "recommendation"]
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for row in findings:
            if row.get("flags"):
                writer.writerow(
                    {
                        "asset_class": row["asset_class"],
                        "asset_name": row["asset_name"],
                        "asset_path": row["asset_path"],
                        "flags": "; ".join(row["flags"]),
                        "recommendation": row["recommendation"],
                    }
                )

    unreal.log(
        f"[Aether9Audit] Complete. Flagged {summary['flagged_assets']} assets. "
        f"Reports saved to {json_path} and {csv_path}"
    )
    return report


if __name__ == "__main__":
    run_audit()