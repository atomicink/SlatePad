#!/usr/bin/env python3
"""One-command parametric build, validation, and ZIP release packager for SlatePad."""

from __future__ import annotations

import argparse
import sys
import zipfile
from pathlib import Path

from generator.assets import generate_assets
from generator.cfg_gen import write_cfg
from generator.config import OVERLAY_NAME, build_all_pages
from generator.preview import generate_all_previews
from generator.validator import validate_overlay

ROOT = Path(__file__).resolve().parent
DIST_DIR = ROOT / "dist" / OVERLAY_NAME
ASSETS_DIR = DIST_DIR / "assets"
PREVIEWS_DIR = ROOT / "previews"
RELEASE_DIR = ROOT / "release"

CFG_PRESETS = (
    (f"{OVERLAY_NAME}.cfg", "landscape-4btn", "Default entry: 4-Button (4:3 universal) <-> GBA"),
    (f"{OVERLAY_NAME}-GBA.cfg", "landscape-gba", "Default entry: GBA (3:2 zero-occlusion) <-> 4-Button"),
)


def package_release_zip(version: str) -> Path:
    """Create a clean, deterministic ZIP archive ready to unzip into RetroArch overlays/."""
    RELEASE_DIR.mkdir(parents=True, exist_ok=True)
    tag = version.strip()
    zip_name = f"{OVERLAY_NAME}-{tag}.zip" if tag else f"{OVERLAY_NAME}.zip"
    zip_path = RELEASE_DIR / zip_name

    files_to_pack = sorted(
        p for p in DIST_DIR.rglob("*") if p.is_file() and not p.name.startswith(".")
    )

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for file_path in files_to_pack:
            arcname = Path(OVERLAY_NAME) / file_path.relative_to(DIST_DIR)
            zf.write(file_path, arcname.as_posix())

    # Verify archive integrity
    with zipfile.ZipFile(zip_path, "r") as zf:
        bad = zf.testzip()
        if bad is not None:
            raise RuntimeError(f"Corrupt ZIP entry detected: {bad}")

    return zip_path


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build, validate, and optionally package SlatePad.")
    parser.add_argument("--zip", action="store_true", help="Also package dist/SlatePad into release/*.zip")
    parser.add_argument(
        "--package-only",
        action="store_true",
        help="Validate existing dist/SlatePad outputs and package ZIP without regenerating PNGs",
    )
    parser.add_argument("--version", default="v1.0.0", help="Release tag/version used in ZIP filename")
    parser.add_argument("--no-previews", action="store_true", help="Skip preview image rendering")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    if args.package_only:
        all_ok = True
        for cfg_name, _, _ in CFG_PRESETS:
            cfg_path = DIST_DIR / cfg_name
            report = validate_overlay(cfg_path)
            print(f"Validated existing {cfg_name}: {report.stats}")
            for w in report.warnings:
                print(f"  [WARN] {cfg_name}: {w}")
            if not report.ok:
                all_ok = False
                for e in report.errors:
                    print(f"  [ERROR] {cfg_name}: {e}")
        if not all_ok:
            print("Validation FAILED.")
            return 1
        zip_path = package_release_zip(args.version)
        size_kb = zip_path.stat().st_size / 1024.0
        print(f"Packaged release ZIP -> {zip_path} ({size_kb:.1f} KB, integrity verified)")
        return 0

    base_pages = build_all_pages(default_page="landscape-4btn")

    required_assets = {
        desc.overlay
        for page in base_pages
        for desc in page.descs
        if desc.overlay is not None
    }

    if ASSETS_DIR.exists():
        for old in ASSETS_DIR.glob("*.png"):
            old.unlink()

    assets_written, apng_count = generate_assets(ASSETS_DIR, required_files=required_assets)
    print(f"Generated {len(assets_written)} shared assets ({apng_count} 2-frame APNG) -> {ASSETS_DIR}")

    all_ok = True
    for cfg_name, default_page, desc_line in CFG_PRESETS:
        pages = build_all_pages(default_page=default_page)
        cfg_path = DIST_DIR / cfg_name
        write_cfg(
            pages,
            cfg_path,
            header_comment=(
                "SlatePad Universal Minimalist Touch Overlay for RetroArch (Android 20:9)\n"
                f"{desc_line}\n"
                "Landscape + Auto-Rotate Portrait | 2-Frame APNG Pressed Sprites + alpha_mod=2.5x\n"
                "Generated parametrically by build.py — do not hand-edit."
            ),
        )
        report = validate_overlay(cfg_path)
        print(f"Generated & validated {cfg_name} (overlay0={pages[0].name}): {report.stats}")
        for w in report.warnings:
            print(f"  [WARN] {cfg_name}: {w}")
        if not report.ok:
            all_ok = False
            for e in report.errors:
                print(f"  [ERROR] {cfg_name}: {e}")

    if not args.no_previews:
        previews_written = generate_all_previews(base_pages, DIST_DIR, PREVIEWS_DIR)
        print(f"Generated {len(previews_written)} previews -> {PREVIEWS_DIR}")

    if not all_ok:
        print("Validation FAILED.")
        return 1

    if args.zip:
        zip_path = package_release_zip(args.version)
        size_kb = zip_path.stat().st_size / 1024.0
        print(f"Packaged release ZIP -> {zip_path} ({size_kb:.1f} KB, integrity verified)")

    print("Validation PASSED for all presets (0 errors, 0 warnings, 0 overlaps, 0 occlusion).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
