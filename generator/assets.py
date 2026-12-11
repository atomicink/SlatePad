"""High-DPI supersampled PNG / 2-frame APNG asset generator for SlatePad overlay.

Press feedback strategy (dual-layer, compatible with ALL RetroArch Android builds):
  1. High-dynamic-range base alpha + alpha_mod=2.5 (universal RetroArch press lighting).
  2. Official RetroArch 2-frame APNG (.png) for every interactive button:
     - Frame 0 (standard PNG IDAT): calm, modern flat slate rest state.
     - Frame 1 (APNG fdAT): crisp luminous highlight + subtle ~5% pressed inset.
     Older RetroArch builds seamlessly decode Frame 0 + alpha_mod; newer builds
     automatically swap Frame 0 <-> Frame 1 on press/release!
"""

from __future__ import annotations

import math
import os
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple, Union

from PIL import Image, ImageDraw, ImageFont

from .config import (
    LANDSCAPE_AR,
    PORTRAIT_AR,
    RGBA,
    SHOULDER_ASPECT,
    SYSTEM_ASPECT,
    THEME,
    Theme,
)

Point = Tuple[float, float]
AssetResult = Union[Image.Image, Tuple[Image.Image, Image.Image]]


# ---------------------------------------------------------------------------
# Font Loading Helper
# ---------------------------------------------------------------------------

_FONT_CANDIDATES: Sequence[Tuple[str, int]] = (
    ("/System/Library/Fonts/SFNS.ttf", 0),
    ("/System/Library/Fonts/HelveticaNeue.ttc", 10),
    ("/System/Library/Fonts/Helvetica.ttc", 0),
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 0),
    ("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", 0),
)


def load_font(size_px: int, weight: int = 580) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path, idx in _FONT_CANDIDATES:
        if os.path.exists(path):
            try:
                font = ImageFont.truetype(path, size_px, index=idx)
                if path.endswith("SFNS.ttf") and hasattr(font, "set_variation_by_axes"):
                    try:
                        font.set_variation_by_axes([100, 32, 400, weight])
                    except Exception:
                        pass
                return font
            except Exception:
                continue
    return ImageFont.load_default()


# ---------------------------------------------------------------------------
# Supersampled Drawing Primitives
# ---------------------------------------------------------------------------

def _new_canvas(w: int, h: int, ss: int) -> Tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img, "RGBA")


def _finish(img: Image.Image, w: int, h: int) -> Image.Image:
    return img.resize((w, h), Image.Resampling.LANCZOS)


def _draw_thick_polyline(
    draw: ImageDraw.ImageDraw,
    pts: Sequence[Point],
    color: RGBA,
    width: float,
    closed: bool = False,
) -> None:
    if len(pts) < 2:
        return
    r = width / 2.0
    pairs = list(zip(pts[:-1], pts[1:]))
    if closed:
        pairs.append((pts[-1], pts[0]))
    for (x0, y0), (x1, y1) in pairs:
        draw.line([(x0, y0), (x1, y1)], fill=color, width=max(1, int(round(width))))
    for x, y in pts:
        draw.ellipse([x - r, y - r, x + r, y + r], fill=color)


def _draw_centered_text(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    text: str,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    color: RGBA,
) -> None:
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = cx - tw / 2.0 - bbox[0]
    ty = cy - th / 2.0 - bbox[1]
    draw.text((tx, ty), text, font=font, fill=color)


def _draw_rounded_triangle(
    draw: ImageDraw.ImageDraw,
    pts: Sequence[Point],
    color: RGBA,
    corner_r: float,
) -> None:
    draw.polygon(list(pts), fill=color)
    if corner_r > 0:
        _draw_thick_polyline(draw, pts, color, corner_r * 2.0, closed=True)


# ---------------------------------------------------------------------------
# Game Control Assets (Rest + Pressed Frame Pairs)
# ---------------------------------------------------------------------------

def render_dpad_center(theme: Theme = THEME) -> Image.Image:
    """Seamless D-pad center tile with subtle pivot circle."""
    size = 160
    ss = theme.supersample
    S = size * ss
    img, draw = _new_canvas(size, size, ss)

    draw.rectangle([0, 0, S, S], fill=theme.dpad_center_fill)
    r = S * 0.16
    cx = cy = S / 2.0
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=theme.dpad_center_dot)
    return _finish(img, size, size)


def _render_dpad_up_frame(pressed: bool, theme: Theme = THEME) -> Image.Image:
    size = 160
    ss = theme.supersample
    S = size * ss
    img, draw = _new_canvas(size, size, ss)

    bw = max(2, int(round(S * 0.025)))
    rad = int(round(S * 0.22))
    fill = theme.game_pressed_fill if pressed else theme.game_fill
    border = theme.game_pressed_border if pressed else theme.game_border
    glyph = theme.game_pressed_glyph if pressed else theme.game_glyph

    draw.rounded_rectangle([0, 0, S - 1, S + rad], radius=rad, fill=fill)

    border_layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    bdraw = ImageDraw.Draw(border_layer, "RGBA")
    bdraw.rounded_rectangle([0, 0, S - 1, S + rad], radius=rad, outline=border, width=bw)
    img.alpha_composite(border_layer)

    cx = S * 0.50
    cy = S * 0.45
    cw = S * 0.21
    ch = S * 0.115
    sw = S * 0.068
    _draw_thick_polyline(draw, [(cx - cw, cy + ch), (cx, cy - ch), (cx + cw, cy + ch)], glyph, sw)
    return _finish(img, size, size)


def render_dpad_up(theme: Theme = THEME) -> Tuple[Image.Image, Image.Image]:
    return _render_dpad_up_frame(False, theme), _render_dpad_up_frame(True, theme)


def render_dpad_down(theme: Theme = THEME) -> Tuple[Image.Image, Image.Image]:
    f0, f1 = render_dpad_up(theme)
    return f0.rotate(180), f1.rotate(180)


def render_dpad_left(theme: Theme = THEME) -> Tuple[Image.Image, Image.Image]:
    f0, f1 = render_dpad_up(theme)
    return f0.rotate(90), f1.rotate(90)


def render_dpad_right(theme: Theme = THEME) -> Tuple[Image.Image, Image.Image]:
    f0, f1 = render_dpad_up(theme)
    return f0.rotate(-90), f1.rotate(-90)


def _render_face_frame(letter: str, pressed: bool, theme: Theme = THEME) -> Image.Image:
    size = 192
    ss = theme.supersample
    S = size * ss
    img, draw = _new_canvas(size, size, ss)

    # Subtle 4.5% inward inset on press gives unmistakable physical depression feel
    pad = int(round(S * (0.068 if pressed else 0.024)))
    bw = max(2, int(round(S * (theme.border_width_ratio * 1.15 if pressed else theme.border_width_ratio))))
    fill = theme.game_pressed_fill if pressed else theme.game_fill
    border = theme.game_pressed_border if pressed else theme.game_border
    glyph = theme.game_pressed_glyph if pressed else theme.game_glyph

    draw.ellipse([pad, pad, S - pad, S - pad], fill=fill, outline=border, width=bw)

    font_scale = 0.395 if pressed else 0.430
    font = load_font(int(round(S * font_scale)), weight=600)
    _draw_centered_text(draw, S / 2.0, S / 2.0, letter, font, glyph)
    return _finish(img, size, size)


def render_face_button(letter: str, theme: Theme = THEME) -> Tuple[Image.Image, Image.Image]:
    return _render_face_frame(letter, False, theme), _render_face_frame(letter, True, theme)


def _render_shoulder_frame(label: str, pressed: bool, theme: Theme = THEME) -> Image.Image:
    h = 96
    w = int(round(h * SHOULDER_ASPECT))
    ss = theme.supersample
    W, H = w * ss, h * ss
    img, draw = _new_canvas(w, h, ss)

    pad_y = int(round(H * (0.095 if pressed else 0.042)))
    pad_x = int(round(H * (0.11 if pressed else 0.042)))
    bw = max(2, int(round(H * (0.042 if pressed else 0.036))))
    rad = int(round((H - 2 * pad_y) * 0.44))
    fill = theme.aux_pressed_fill if pressed else theme.aux_game_fill
    border = theme.aux_pressed_border if pressed else theme.aux_game_border
    glyph = theme.aux_pressed_glyph if pressed else theme.aux_game_glyph

    draw.rounded_rectangle([pad_x, pad_y, W - pad_x, H - pad_y], radius=rad, fill=fill, outline=border, width=bw)

    font = load_font(int(round(H * (0.41 if pressed else 0.45))), weight=600)
    _draw_centered_text(draw, W / 2.0, H / 2.0, label, font, glyph)
    return _finish(img, w, h)


def render_shoulder_button(label: str, theme: Theme = THEME) -> Tuple[Image.Image, Image.Image]:
    return _render_shoulder_frame(label, False, theme), _render_shoulder_frame(label, True, theme)


def _render_system_frame(label: str, pressed: bool, theme: Theme = THEME) -> Image.Image:
    h = 84
    w = int(round(h * SYSTEM_ASPECT))
    ss = theme.supersample
    W, H = w * ss, h * ss
    img, draw = _new_canvas(w, h, ss)

    pad_y = int(round(H * (0.10 if pressed else 0.05)))
    pad_x = int(round(H * (0.11 if pressed else 0.05)))
    bw = max(2, int(round(H * 0.042)))
    rad = (H - 2 * pad_y) // 2
    fill = theme.aux_pressed_fill if pressed else theme.aux_game_fill
    border = theme.aux_pressed_border if pressed else theme.aux_game_border
    glyph = theme.aux_pressed_glyph if pressed else theme.aux_game_glyph

    draw.rounded_rectangle([pad_x, pad_y, W - pad_x, H - pad_y], radius=rad, fill=fill, outline=border, width=bw)

    font = load_font(int(round(H * (0.32 if pressed else 0.35))), weight=600)
    _draw_centered_text(draw, W / 2.0, H / 2.0, label, font, glyph)
    return _finish(img, w, h)


def render_system_capsule(label: str, theme: Theme = THEME) -> Tuple[Image.Image, Image.Image]:
    return _render_system_frame(label, False, theme), _render_system_frame(label, True, theme)


# ---------------------------------------------------------------------------
# Emulator Utility Button Base & Icon Glyphs (2-Frame APNG)
# ---------------------------------------------------------------------------

def _render_util_pair(
    draw_icon: Callable[[ImageDraw.ImageDraw, float, RGBA], None],
    *,
    fill: RGBA = THEME.util_fill,
    border: RGBA = THEME.util_border,
    glyph: RGBA = THEME.util_glyph,
    pressed_fill: RGBA = THEME.util_pressed_fill,
    pressed_border: RGBA = THEME.util_pressed_border,
    pressed_glyph: RGBA = THEME.util_pressed_glyph,
    theme: Theme = THEME,
) -> Tuple[Image.Image, Image.Image]:
    size = theme.base_icon_px
    ss = theme.supersample
    S = size * ss

    def _frame(pressed: bool) -> Image.Image:
        img, draw = _new_canvas(size, size, ss)
        pad = int(round(S * (0.080 if pressed else 0.036)))
        bw = max(2, int(round(S * (theme.util_border_width_ratio * 1.15 if pressed else theme.util_border_width_ratio))))
        rad = int(round((S - 2 * pad) * 0.28))
        draw.rounded_rectangle(
            [pad, pad, S - pad, S - pad],
            radius=rad,
            fill=pressed_fill if pressed else fill,
            outline=pressed_border if pressed else border,
            width=bw,
        )
        draw_icon(draw, float(S), pressed_glyph if pressed else glyph)
        return _finish(img, size, size)

    return _frame(False), _frame(True)


def _icon_menu(draw: ImageDraw.ImageDraw, S: float, color: RGBA) -> None:
    sw = S * 0.068
    x0, x1 = S * 0.29, S * 0.71
    for yf in (0.35, 0.50, 0.65):
        _draw_thick_polyline(draw, [(x0, S * yf), (x1, S * yf)], color, sw)


def _icon_fast_forward(draw: ImageDraw.ImageDraw, S: float, color: RGBA) -> None:
    cr = S * 0.024
    cy = S * 0.50
    hh = S * 0.165
    tw = S * 0.20
    _draw_rounded_triangle(draw, [(S * 0.27, cy - hh), (S * 0.27 + tw, cy), (S * 0.27, cy + hh)], color, cr)
    _draw_rounded_triangle(draw, [(S * 0.50, cy - hh), (S * 0.50 + tw, cy), (S * 0.50, cy + hh)], color, cr)


def _icon_more(draw: ImageDraw.ImageDraw, S: float, color: RGBA) -> None:
    r = S * 0.056
    cy = S * 0.50
    for xf in (0.31, 0.50, 0.69):
        cx = S * xf
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)


def _icon_close(draw: ImageDraw.ImageDraw, S: float, color: RGBA) -> None:
    sw = S * 0.068
    _draw_thick_polyline(draw, [(S * 0.33, S * 0.33), (S * 0.67, S * 0.67)], color, sw)
    _draw_thick_polyline(draw, [(S * 0.67, S * 0.33), (S * 0.33, S * 0.67)], color, sw)


def _icon_save(draw: ImageDraw.ImageDraw, S: float, color: RGBA) -> None:
    sw = S * 0.064
    cx = S * 0.50
    _draw_thick_polyline(
        draw,
        [(S * 0.26, S * 0.57), (S * 0.26, S * 0.72), (S * 0.74, S * 0.72), (S * 0.74, S * 0.57)],
        color,
        sw,
    )
    _draw_thick_polyline(draw, [(cx, S * 0.26), (cx, S * 0.57)], color, sw)
    _draw_thick_polyline(draw, [(cx - S * 0.13, S * 0.45), (cx, S * 0.58), (cx + S * 0.13, S * 0.45)], color, sw)


def _icon_load(draw: ImageDraw.ImageDraw, S: float, color: RGBA) -> None:
    sw = S * 0.064
    cx = S * 0.50
    _draw_thick_polyline(
        draw,
        [(S * 0.26, S * 0.57), (S * 0.26, S * 0.72), (S * 0.74, S * 0.72), (S * 0.74, S * 0.57)],
        color,
        sw,
    )
    _draw_thick_polyline(draw, [(cx, S * 0.58), (cx, S * 0.27)], color, sw)
    _draw_thick_polyline(draw, [(cx - S * 0.13, S * 0.39), (cx, S * 0.26), (cx + S * 0.13, S * 0.39)], color, sw)


def _icon_layout_4(draw: ImageDraw.ImageDraw, S: float, color: RGBA) -> None:
    cx, cy = S * 0.50, S * 0.50
    d = S * 0.175
    r = S * 0.070
    for dx, dy in ((0, -d), (d, 0), (0, d), (-d, 0)):
        draw.ellipse([cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r], fill=color)


def _icon_layout_2lr(draw: ImageDraw.ImageDraw, S: float, color: RGBA) -> None:
    sw = S * 0.064
    _draw_thick_polyline(draw, [(S * 0.27, S * 0.30), (S * 0.73, S * 0.30)], color, sw)
    r = S * 0.082
    for x, y in ((S * 0.38, S * 0.68), (S * 0.62, S * 0.54)):
        draw.ellipse([x - r, y - r, x + r, y + r], fill=color)


def _icon_slot_text(label: str) -> Callable[[ImageDraw.ImageDraw, float, RGBA], None]:
    def _draw(draw: ImageDraw.ImageDraw, S: float, color: RGBA) -> None:
        font = load_font(int(round(S * 0.36)), weight=620)
        _draw_centered_text(draw, S * 0.50, S * 0.50, label, font, color)

    return _draw


def _icon_rewind(draw: ImageDraw.ImageDraw, S: float, color: RGBA) -> None:
    cr = S * 0.024
    cy = S * 0.50
    hh = S * 0.165
    tw = S * 0.20
    _draw_rounded_triangle(draw, [(S * 0.73, cy - hh), (S * 0.73 - tw, cy), (S * 0.73, cy + hh)], color, cr)
    _draw_rounded_triangle(draw, [(S * 0.50, cy - hh), (S * 0.50 - tw, cy), (S * 0.50, cy + hh)], color, cr)


def _icon_slowmo(draw: ImageDraw.ImageDraw, S: float, color: RGBA) -> None:
    sw = S * 0.068
    cy = S * 0.50
    _draw_thick_polyline(draw, [(S * 0.32, S * 0.32), (S * 0.32, S * 0.68)], color, sw)
    _draw_rounded_triangle(draw, [(S * 0.45, cy - S * 0.17), (S * 0.71, cy), (S * 0.45, cy + S * 0.17)], color, S * 0.024)


def _icon_screenshot(draw: ImageDraw.ImageDraw, S: float, color: RGBA) -> None:
    sw = max(2, int(round(S * 0.056)))
    draw.rounded_rectangle([S * 0.23, S * 0.34, S * 0.77, S * 0.71], radius=int(round(S * 0.08)), outline=color, width=sw)
    _draw_thick_polyline(
        draw,
        [(S * 0.38, S * 0.34), (S * 0.43, S * 0.26), (S * 0.57, S * 0.26), (S * 0.62, S * 0.34)],
        color,
        sw,
    )
    cx, cy, r = S * 0.50, S * 0.525, S * 0.105
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=sw)


def _icon_full_hide(draw: ImageDraw.ImageDraw, S: float, color: RGBA) -> None:
    sw = S * 0.058
    rad = int(round(S * 0.08))
    draw.rounded_rectangle([S * 0.24, S * 0.30, S * 0.76, S * 0.70], radius=rad, outline=color, width=max(2, int(round(sw))))
    _draw_thick_polyline(draw, [(S * 0.25, S * 0.74), (S * 0.75, S * 0.26)], color, sw * 1.05)


def _icon_eye(draw: ImageDraw.ImageDraw, S: float, color: RGBA) -> None:
    sw = S * 0.062
    cx, cy = S * 0.50, S * 0.50
    n = 24
    rx, ry = S * 0.25, S * 0.155
    top_pts = []
    bot_pts = []
    for i in range(n + 1):
        t = i / n
        x = cx - rx + 2.0 * rx * t
        arch = math.sin(math.pi * t)
        top_pts.append((x, cy - ry * arch))
        bot_pts.append((x, cy + ry * arch))
    _draw_thick_polyline(draw, top_pts, color, sw)
    _draw_thick_polyline(draw, bot_pts, color, sw)
    pr = S * 0.072
    draw.ellipse([cx - pr, cy - pr, cx + pr, cy + pr], fill=color)


def render_hidden_restore(theme: Theme = THEME) -> Tuple[Image.Image, Image.Image]:
    """Calm yet clearly discoverable circular eye button for restoring from Full Hidden mode."""
    size = 112
    ss = theme.supersample
    S = size * ss

    def _frame(pressed: bool) -> Image.Image:
        img, draw = _new_canvas(size, size, ss)
        pad = int(round(S * (0.08 if pressed else 0.04)))
        bw = max(2, int(round(S * 0.032)))
        draw.ellipse(
            [pad, pad, S - pad, S - pad],
            fill=theme.util_pressed_fill if pressed else theme.hidden_handle_fill,
            outline=theme.util_pressed_border if pressed else theme.hidden_handle_border,
            width=bw,
        )
        _icon_eye(draw, float(S), theme.util_pressed_glyph if pressed else theme.hidden_handle_glyph)
        return _finish(img, size, size)

    return _frame(False), _frame(True)


def render_dock_bg(ratio: float, divider_t: float, theme: Theme = THEME) -> Image.Image:
    """Translucent floating dock backdrop with exact aspect ratio and subtle divider."""
    h = 112
    w = int(round(h * ratio))
    ss = theme.supersample
    W, H = w * ss, h * ss
    img, draw = _new_canvas(w, h, ss)

    pad = int(round(H * 0.04))
    bw = max(2, int(round(H * 0.024)))
    rad = int(round((H - 2 * pad) * 0.34))
    draw.rounded_rectangle(
        [pad, pad, W - pad, H - pad],
        radius=rad,
        fill=theme.dock_bg_fill,
        outline=theme.dock_bg_border,
        width=bw,
    )

    div_x = int(round(W * divider_t))
    draw.line(
        [(div_x, int(H * 0.24)), (div_x, int(H * 0.76))],
        fill=(210, 222, 238, 76),
        width=max(2, int(round(H * 0.018))),
    )
    return _finish(img, w, h)


# ---------------------------------------------------------------------------
# Asset Registry & Batch Generation (Writes 2-Frame APNGs for Buttons)
# ---------------------------------------------------------------------------

def get_asset_builders(theme: Theme = THEME) -> Dict[str, Callable[[], AssetResult]]:
    land_dock_ratio = (0.228 * LANDSCAPE_AR) / 0.048
    port_dock_ratio = (0.460 * PORTRAIT_AR) / 0.036

    return {
        # D-Pad modular tiles
        "dpad_up.png": lambda: render_dpad_up(theme),
        "dpad_down.png": lambda: render_dpad_down(theme),
        "dpad_left.png": lambda: render_dpad_left(theme),
        "dpad_right.png": lambda: render_dpad_right(theme),
        "dpad_center.png": lambda: render_dpad_center(theme),
        # Face buttons
        "btn_a.png": lambda: render_face_button("A", theme),
        "btn_b.png": lambda: render_face_button("B", theme),
        "btn_x.png": lambda: render_face_button("X", theme),
        "btn_y.png": lambda: render_face_button("Y", theme),
        # Shoulder buttons
        "btn_l1.png": lambda: render_shoulder_button("L1", theme),
        "btn_l2.png": lambda: render_shoulder_button("L2", theme),
        "btn_r1.png": lambda: render_shoulder_button("R1", theme),
        "btn_r2.png": lambda: render_shoulder_button("R2", theme),
        "btn_l.png": lambda: render_shoulder_button("L", theme),
        "btn_r.png": lambda: render_shoulder_button("R", theme),
        # System capsules
        "btn_select.png": lambda: render_system_capsule("SELECT", theme),
        "btn_start.png": lambda: render_system_capsule("START", theme),
        # Primary utilities
        "util_menu.png": lambda: _render_util_pair(_icon_menu, theme=theme),
        "util_ff.png": lambda: _render_util_pair(_icon_fast_forward, theme=theme),
        "util_more.png": lambda: _render_util_pair(_icon_more, theme=theme),
        "util_more_active.png": lambda: _render_util_pair(
            _icon_close,
            fill=theme.active_fill,
            border=theme.active_border,
            glyph=theme.active_glyph,
            theme=theme,
        ),
        "util_save.png": lambda: _render_util_pair(
            _icon_save,
            fill=theme.save_fill,
            border=theme.save_border,
            glyph=theme.save_glyph,
            pressed_fill=theme.save_pressed_fill,
            pressed_glyph=theme.save_pressed_glyph,
            theme=theme,
        ),
        "util_load.png": lambda: _render_util_pair(
            _icon_load,
            fill=theme.load_fill,
            border=theme.load_border,
            glyph=theme.load_glyph,
            pressed_fill=theme.load_pressed_fill,
            pressed_glyph=theme.load_pressed_glyph,
            theme=theme,
        ),
        "util_layout_4.png": lambda: _render_util_pair(_icon_layout_4, theme=theme),
        "util_layout_2lr.png": lambda: _render_util_pair(_icon_layout_2lr, theme=theme),
        # Compact Level-2 secondary dock
        "util_dock_bg_land.png": lambda: render_dock_bg(land_dock_ratio, divider_t=0.794, theme=theme),
        "util_dock_bg_port.png": lambda: render_dock_bg(port_dock_ratio, divider_t=0.799, theme=theme),
        "util_slot_dec.png": lambda: _render_util_pair(
            _icon_slot_text("S−"),
            fill=theme.save_fill,
            border=theme.save_border,
            glyph=theme.save_glyph,
            pressed_fill=theme.save_pressed_fill,
            pressed_glyph=theme.save_pressed_glyph,
            theme=theme,
        ),
        "util_slot_inc.png": lambda: _render_util_pair(
            _icon_slot_text("S+"),
            fill=theme.save_fill,
            border=theme.save_border,
            glyph=theme.save_glyph,
            pressed_fill=theme.save_pressed_fill,
            pressed_glyph=theme.save_pressed_glyph,
            theme=theme,
        ),
        "util_rewind.png": lambda: _render_util_pair(_icon_rewind, theme=theme),
        "util_slowmo.png": lambda: _render_util_pair(_icon_slowmo, theme=theme),
        "util_screenshot.png": lambda: _render_util_pair(_icon_screenshot, theme=theme),
        "util_full_hide.png": lambda: _render_util_pair(_icon_full_hide, theme=theme),
        "util_hidden_restore.png": lambda: render_hidden_restore(theme),
    }


def _save_asset(result: AssetResult, out_path: Path) -> bool:
    """Save single PNG or 2-frame APNG. Returns True if saved as 2-frame APNG."""
    if isinstance(result, tuple):
        f0, f1 = result
        f0.save(
            out_path,
            format="PNG",
            save_all=True,
            append_images=[f1],
            duration=100,
            loop=0,
            disposal=1,
            blend=0,
        )
        return True
    result.save(out_path, format="PNG", optimize=True)
    return False


def generate_assets(
    assets_dir: Path,
    required_files: Optional[Iterable[str]] = None,
    theme: Theme = THEME,
) -> Tuple[List[Path], int]:
    """Generate PNG/APNG assets into assets_dir. Returns (written paths, apng_count)."""
    assets_dir.mkdir(parents=True, exist_ok=True)
    builders = get_asset_builders(theme)

    if required_files is not None:
        names = sorted({Path(f).name for f in required_files})
    else:
        names = sorted(builders.keys())

    written: List[Path] = []
    apng_count = 0
    for name in names:
        if name not in builders:
            raise KeyError(f"No asset builder registered for '{name}'")
        out_path = assets_dir / name
        if _save_asset(builders[name](), out_path):
            apng_count += 1
        written.append(out_path)
    return written, apng_count
