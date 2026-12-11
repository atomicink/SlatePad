"""RetroArch Overlay .cfg generator."""

from __future__ import annotations

from pathlib import Path
from typing import List, Sequence

from .config import DescSpec, OverlayPageSpec


def _fmt_float(v: float) -> str:
    """Format normalized floats cleanly without trailing noise."""
    if abs(v) < 1e-9:
        return "0"
    s = f"{v:.6f}".rstrip("0").rstrip(".")
    return s if s else "0"


def _fmt_bool(v: bool) -> str:
    return "true" if v else "false"


def render_cfg(pages: Sequence[OverlayPageSpec], header_comment: str = "") -> str:
    """Compile OverlayPageSpec list into a valid RetroArch .cfg string."""
    lines: List[str] = []
    if header_comment:
        for line in header_comment.strip().splitlines():
            lines.append(f"# {line}")
        lines.append("")

    lines.append(f"overlays = {len(pages)}")
    lines.append("")

    for idx, page in enumerate(pages):
        prefix = f"overlay{idx}"
        lines.append(f"# === Overlay {idx}: {page.name} ===")
        lines.append(f'{prefix}_name = "{page.name}"')
        lines.append(f"{prefix}_full_screen = {_fmt_bool(page.full_screen)}")
        lines.append(f"{prefix}_normalized = {_fmt_bool(page.normalized)}")
        lines.append(f"{prefix}_aspect_ratio = {_fmt_float(page.aspect_ratio)}")
        lines.append(f"{prefix}_block_x_separation = {_fmt_bool(page.block_x_separation)}")
        lines.append(f"{prefix}_block_y_separation = {_fmt_bool(page.block_y_separation)}")
        lines.append(f"{prefix}_alpha_mod = {_fmt_float(page.alpha_mod)}")
        lines.append(f"{prefix}_range_mod = {_fmt_float(page.range_mod)}")
        lines.append(f"{prefix}_descs = {len(page.descs)}")
        lines.append("")

        for d_idx, desc in enumerate(page.descs):
            dp = f"{prefix}_desc{d_idx}"
            coord_val = (
                f"{desc.action},"
                f"{_fmt_float(desc.x)},"
                f"{_fmt_float(desc.y)},"
                f"{desc.hitbox},"
                f"{_fmt_float(desc.rx)},"
                f"{_fmt_float(desc.ry)}"
            )
            lines.append(f'{dp} = "{coord_val}"')

            if desc.overlay is not None:
                lines.append(f'{dp}_overlay = "{desc.overlay}"')
            if desc.next_target is not None:
                lines.append(f'{dp}_next_target = "{desc.next_target}"')
            if desc.reach_x is not None:
                lines.append(f"{dp}_reach_x = {_fmt_float(desc.reach_x)}")
            if desc.reach_y is not None:
                lines.append(f"{dp}_reach_y = {_fmt_float(desc.reach_y)}")
            if desc.reach_left is not None:
                lines.append(f"{dp}_reach_left = {_fmt_float(desc.reach_left)}")
            if desc.reach_right is not None:
                lines.append(f"{dp}_reach_right = {_fmt_float(desc.reach_right)}")
            if desc.reach_up is not None:
                lines.append(f"{dp}_reach_up = {_fmt_float(desc.reach_up)}")
            if desc.reach_down is not None:
                lines.append(f"{dp}_reach_down = {_fmt_float(desc.reach_down)}")
            if desc.range_mod is not None:
                lines.append(f"{dp}_range_mod = {_fmt_float(desc.range_mod)}")
            if desc.alpha_mod is not None:
                lines.append(f"{dp}_alpha_mod = {_fmt_float(desc.alpha_mod)}")
            if desc.exclusive:
                lines.append(f"{dp}_exclusive = true")
            if desc.range_mod_exclusive:
                lines.append(f"{dp}_range_mod_exclusive = true")

        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def write_cfg(pages: Sequence[OverlayPageSpec], out_path: Path, header_comment: str = "") -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(render_cfg(pages, header_comment=header_comment), encoding="utf-8")
    return out_path
