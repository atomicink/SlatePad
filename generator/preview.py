"""Preview & debug visualization renderer for SlatePad RetroArch overlay (v2).

Generates realistic previews for BOTH Landscape (20:9) and Portrait (9:20):
- landscape-4btn at 2400x1080 & 2800x1260 (4:3 & 10:9 zero-occlusion)
- landscape-gba at 2400x1080 (3:2 GBA zero-occlusion with big ergonomic A/B)
- landscape-4btn-menu & landscape-4btn-hidden
- portrait-4btn, portrait-gba, portrait-4btn-menu (1080x2400 handheld deck)
- Pressed-state comparison showing Frame-1 2-frame APNG + alpha_mod lighting
- Touch hitbox & safe-area debug overlays for landscape & portrait
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional, Sequence, Set

from PIL import Image, ImageDraw

from .assets import load_font
from .config import (
    LANDSCAPE_SAFE_BOTTOM,
    LANDSCAPE_SAFE_TOP,
    LANDSCAPE_SAFE_X,
    OverlayPageSpec,
    PORTRAIT_SAFE_BOTTOM,
    PORTRAIT_SAFE_X,
)

# Recommended RetroArch Overlay Opacity for crisp rest-to-pressed contrast
PREVIEW_RA_OPACITY = 0.56


def _scale_alpha(img: Image.Image, factor: float) -> Image.Image:
    r, g, b, a = img.split()
    a = a.point(lambda v: min(255, int(round(v * factor))))
    return Image.merge("RGBA", (r, g, b, a))


def _load_asset_frame(path: Path, pressed: bool) -> Image.Image:
    with Image.open(path) as im:
        n_frames = getattr(im, "n_frames", 1)
        if pressed and n_frames >= 2:
            im.seek(1)
        else:
            im.seek(0)
        return im.convert("RGBA")


def _draw_mock_game(
    draw: ImageDraw.ImageDraw,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    game_label: str,
) -> None:
    vp_w = x1 - x0
    vp_h = y1 - y0
    draw.rectangle([x0, y0, x1, y1], fill=(24, 38, 50, 255))

    tile = max(24, min(vp_w, vp_h) // 14)
    for gx in range(x0, x1, tile):
        draw.line([(gx, y0), (gx, y1)], fill=(42, 66, 82, 90), width=1)
    for gy in range(y0, y1, tile):
        draw.line([(x0, gy), (x1, gy)], fill=(42, 66, 82, 90), width=1)

    m = max(14, int(min(vp_w, vp_h) * 0.04))
    draw.rounded_rectangle(
        [x0 + m, y0 + m, x0 + int(vp_w * 0.44), y0 + m + int(vp_h * 0.12)],
        radius=10,
        fill=(16, 26, 40, 215),
        outline=(118, 152, 184, 175),
        width=2,
    )
    dlg_top = y0 + int(vp_h * 0.70)
    draw.rounded_rectangle(
        [x0 + m, dlg_top, x1 - m, y1 - m],
        radius=14,
        fill=(14, 22, 36, 228),
        outline=(132, 166, 198, 190),
        width=2,
    )

    f_title = load_font(max(16, int(min(vp_w, vp_h) * 0.032)), weight=600)
    f_body = load_font(max(13, int(min(vp_w, vp_h) * 0.023)), weight=450)
    draw.text((x0 + m + 16, y0 + m + int(vp_h * 0.032)), "LV.24  HP 184/184  MP 62/62", font=f_body, fill=(210, 228, 245, 225))
    draw.text((x0 + m + 20, dlg_top + int(vp_h * 0.045)), f"Game Viewport ({game_label})", font=f_title, fill=(230, 240, 250, 235))
    draw.text((x0 + m + 20, dlg_top + int(vp_h * 0.115)), "Zero-occlusion check around HUD & dialogue edges.", font=f_body, fill=(166, 190, 214, 215))

    draw.rectangle([x0, y0, x1, y1], outline=(120, 170, 210, 145), width=2)


def _make_background(
    width: int,
    height: int,
    game_aspect: Optional[float] = None,
    game_label: str = "",
    portrait: bool = False,
) -> Image.Image:
    canvas = Image.new("RGBA", (width, height), (7, 9, 13, 255))
    draw = ImageDraw.Draw(canvas, "RGBA")

    if game_aspect is None:
        for y in range(0, height, 4):
            t = y / max(1, height - 1)
            c = int(10 + 10 * t)
            draw.rectangle([0, y, width, y + 4], fill=(c, c + 2, c + 6, 255))
        return canvas

    if portrait:
        # Top-aligned portrait viewport (with subtle top status bar inset)
        top_inset = int(height * 0.035)
        vp_w = width
        vp_h = int(round(vp_w / game_aspect))
        _draw_mock_game(draw, 0, top_inset, width, top_inset + vp_h, game_label)
    else:
        vp_h = height
        vp_w = int(round(vp_h * game_aspect))
        vp_x0 = (width - vp_w) // 2
        _draw_mock_game(draw, vp_x0, 0, vp_x0 + vp_w, height, game_label)
    return canvas


def _composite_overlay(
    base: Image.Image,
    page: OverlayPageSpec,
    overlay_dir: Path,
    *,
    opacity: float = PREVIEW_RA_OPACITY,
    pressed_actions: Optional[Set[str]] = None,
    simulate_apng: bool = True,
) -> Image.Image:
    w, h = base.size
    out = base.copy()
    pressed = pressed_actions or set()
    cache: Dict[tuple, Image.Image] = {}

    for desc in page.descs:
        if not desc.overlay:
            continue
        is_pressed = desc.action in pressed
        use_f1 = is_pressed and simulate_apng and desc.group != "dpad_visual"
        key = (desc.overlay, use_f1)
        if key not in cache:
            cache[key] = _load_asset_frame(overlay_dir / desc.overlay, pressed=use_f1)
        src = cache[key]

        bw = max(1, int(round(2.0 * desc.rx * w)))
        bh = max(1, int(round(2.0 * desc.ry * h)))
        x0 = int(round((desc.x - desc.rx) * w))
        y0 = int(round((desc.y - desc.ry) * h))

        resized = src.resize((bw, bh), Image.Resampling.LANCZOS)
        am = desc.alpha_mod if desc.alpha_mod is not None else page.alpha_mod
        eff_opacity = min(1.0, opacity * am) if is_pressed else opacity
        tinted = _scale_alpha(resized, eff_opacity)
        out.alpha_composite(tinted, (x0, y0))

    return out


def _draw_badge(img: Image.Image, text: str) -> None:
    w, h = img.size
    draw = ImageDraw.Draw(img, "RGBA")
    font = load_font(max(14, int(min(w, h) * 0.020)), weight=550)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad_x, pad_y = 16, 8
    x0 = (w - tw) // 2 - pad_x
    y0 = 12
    draw.rounded_rectangle(
        [x0, y0, x0 + tw + 2 * pad_x, y0 + th + 2 * pad_y],
        radius=10,
        fill=(12, 16, 22, 200),
        outline=(160, 180, 205, 110),
        width=1,
    )
    draw.text((x0 + pad_x - bbox[0], y0 + pad_y - bbox[1]), text, font=font, fill=(230, 238, 248, 240))


def render_hitbox_debug(
    page: OverlayPageSpec,
    overlay_dir: Path,
    width: int,
    height: int,
) -> Image.Image:
    portrait = height > width
    base = _make_background(width, height, game_aspect=None, portrait=portrait)
    img = _composite_overlay(base, page, overlay_dir, opacity=0.72)
    layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer, "RGBA")
    font_sm = load_font(max(13, int(min(width, height) * 0.017)), weight=550)

    if portrait:
        # Portrait top game boundary guides (3:2, 4:3, 10:9) + safe margins
        top_inset = int(height * 0.035)
        for ar, col, lbl in [
            (3 / 2, (255, 198, 105, 165), "3:2 GBA bottom"),
            (4 / 3, (110, 235, 175, 165), "4:3 bottom"),
            (10 / 9, (120, 180, 255, 165), "10:9 GB/GBC bottom"),
        ]:
            gy = top_inset + int(round(width / ar))
            draw.line([(0, gy), (width, gy)], fill=col, width=2)
            draw.text((16, gy - 22), lbl, font=font_sm, fill=col)

        sx = int(round(PORTRAIT_SAFE_X * width))
        sb = int(round(PORTRAIT_SAFE_BOTTOM * height))
        draw.rectangle([sx, top_inset, width - sx, height - sb], outline=(255, 120, 120, 130), width=2)
    else:
        for idx, (ar, col, lbl) in enumerate([
            (10 / 9, (120, 180, 255, 130), "10:9 GB/GBC"),
            (4 / 3, (110, 235, 175, 165), "4:3 FC/SFC/PS1/MD/PCE"),
            (3 / 2, (255, 198, 105, 165), "3:2 GBA"),
        ]):
            vp_w = height * ar
            lx = int(round((width - vp_w) / 2.0))
            rx = int(round((width + vp_w) / 2.0))
            draw.line([(lx, 0), (lx, height)], fill=col, width=2)
            draw.line([(rx, 0), (rx, height)], fill=col, width=2)
            draw.text((lx + 8, 66 + idx * 26), lbl, font=font_sm, fill=col)

        sx = int(round(LANDSCAPE_SAFE_X * width))
        st = int(round(LANDSCAPE_SAFE_TOP * height))
        sb = int(round(LANDSCAPE_SAFE_BOTTOM * height))
        draw.rectangle([sx, st, width - sx, height - sb], outline=(255, 120, 120, 130), width=2)

    for desc in page.descs:
        if not desc.has_hitbox():
            continue
        rm = desc.range_mod if desc.range_mod is not None else page.range_mod
        if rm > 1.001:
            xh, yh, rxh, ryh = desc.effective_hitbox(use_range_mod=True)
            box_rm = [(xh - rxh) * width, (yh - ryh) * height, (xh + rxh) * width, (yh + ryh) * height]
            if desc.hitbox == "radial":
                draw.ellipse(box_rm, outline=(255, 186, 72, 165), width=2)
            else:
                draw.rectangle(box_rm, outline=(255, 186, 72, 165), width=2)

        xh, yh, rxh, ryh = desc.effective_hitbox(use_range_mod=False)
        box = [(xh - rxh) * width, (yh - ryh) * height, (xh + rxh) * width, (yh + ryh) * height]
        if desc.group in {"util", "menu"}:
            fill_c, out_c = (150, 140, 255, 42), (176, 168, 255, 225)
        else:
            fill_c, out_c = (64, 224, 208, 42), (84, 240, 224, 225)

        if desc.hitbox == "radial":
            draw.ellipse(box, fill=fill_c, outline=out_c, width=2)
        else:
            draw.rectangle(box, fill=fill_c, outline=out_c, width=2)

        lbl = desc.label or desc.action
        lx = xh * width - 18 if desc.hitbox == "radial" else (xh - rxh) * width + 5
        ly = (yh - ryh) * height + 3
        draw.text((lx, ly), lbl, font=font_sm, fill=(238, 250, 255, 230))

    img.alpha_composite(layer)
    _draw_badge(img, f"HITBOX DEBUG | {page.name} | {width}x{height} | Cyan/Violet=Rest Amber=range_mod")
    return img


def generate_all_previews(
    pages: Sequence[OverlayPageSpec],
    overlay_dir: Path,
    previews_dir: Path,
) -> Sequence[Path]:
    previews_dir.mkdir(parents=True, exist_ok=True)
    for old in previews_dir.glob("*.png"):
        old.unlink()

    by_name = {p.name: p for p in pages}
    written = []

    def _save(img: Image.Image, filename: str) -> None:
        out = previews_dir / filename
        img.convert("RGB").save(out, format="PNG", optimize=True)
        written.append(out)

    l4 = by_name["landscape-4btn"]
    lgba = by_name["landscape-gba"]
    lmenu = by_name["landscape-4btn-menu"]
    lhid = by_name["landscape-4btn-hidden"]
    p4 = by_name["portrait-4btn"]
    pgba = by_name["portrait-gba"]
    pmenu = by_name["portrait-4btn-menu"]

    # 1 & 2. Landscape 4-button (4:3 zero-occlusion) at 2400x1080 & 2800x1260
    for fname, (w, h) in [
        ("01_landscape_4btn_2400x1080.png", (2400, 1080)),
        ("02_landscape_4btn_2800x1260.png", (2800, 1260)),
    ]:
        bg = _make_background(w, h, game_aspect=4.0 / 3.0, game_label="4:3 FC/SFC/PS1/MD/PCE")
        im = _composite_overlay(bg, l4, overlay_dir)
        _draw_badge(im, f"landscape-4btn (Large D-Pad + ABXY) | 4:3 Zero-Occlusion | {w}x{h}")
        _save(im, fname)

    # 3. Landscape GBA (3:2 zero-occlusion with large D-Pad + big ergonomic A/B)
    bg_gba = _make_background(2400, 1080, game_aspect=3.0 / 2.0, game_label="3:2 GBA")
    im_gba = _composite_overlay(bg_gba, lgba, overlay_dir)
    _draw_badge(im_gba, "landscape-gba (Large D-Pad + Big Tilted AB + L/R) | 3:2 GBA Zero-Occlusion")
    _save(im_gba, "03_landscape_gba_3_2.png")

    # 4. Landscape 10:9 GB/GBC check (with GBA 2-button layout)
    bg_gb = _make_background(2400, 1080, game_aspect=10.0 / 9.0, game_label="10:9 GB/GBC")
    im_gb = _composite_overlay(bg_gb, lgba, overlay_dir)
    _draw_badge(im_gb, "landscape-gba | 10:9 GB/GBC Zero-Occlusion Check | 2400x1080")
    _save(im_gb, "04_landscape_gb_10_9.png")

    # 5. Landscape compact Level-2 Dock
    bg_menu = _make_background(2400, 1080, game_aspect=4.0 / 3.0, game_label="4:3 Level-2 Dock")
    im_menu = _composite_overlay(bg_menu, lmenu, overlay_dir)
    _draw_badge(im_menu, "landscape-4btn-menu | Streamlined Level-2 Dock: S- S+ Rewind Slow Shot | Hide")
    _save(im_menu, "05_landscape_menu.png")

    # 6. Landscape Hidden Mode (discoverable eye restore button)
    bg_hid = _make_background(2400, 1080, game_aspect=4.0 / 3.0, game_label="4:3 Hidden Mode")
    im_hid = _composite_overlay(bg_hid, lhid, overlay_dir)
    _draw_badge(im_hid, "landscape-4btn-hidden | Clean Screen + Discoverable Corner Restore")
    _save(im_hid, "06_landscape_hidden.png")

    # 7. Pressed-state feedback demo (2-frame APNG Frame 1 + alpha_mod=2.5x)
    bg_press = _make_background(2400, 1080, game_aspect=4.0 / 3.0, game_label="4:3 Pressed State Demo")
    im_press = _composite_overlay(
        bg_press,
        l4,
        overlay_dir,
        opacity=PREVIEW_RA_OPACITY,
        pressed_actions={"up", "right", "a", "l", "toggle_fast_forward"},
        simulate_apng=True,
    )
    _draw_badge(im_press, "Pressed Feedback (2-Frame APNG + alpha_mod=2.5x): UP+RIGHT, A, L1, FF")
    _save(im_press, "07_pressed_feedback.png")

    # 8-10. Auto-Rotate Portrait layouts (1080x2400)
    bg_p4 = _make_background(1080, 2400, game_aspect=4.0 / 3.0, game_label="4:3 Portrait", portrait=True)
    im_p4 = _composite_overlay(bg_p4, p4, overlay_dir)
    _draw_badge(im_p4, "portrait-4btn (Auto-Rotate) | 1080x2400")
    _save(im_p4, "08_portrait_4btn_4_3.png")

    bg_pgba = _make_background(1080, 2400, game_aspect=3.0 / 2.0, game_label="3:2 GBA Portrait", portrait=True)
    im_pgba = _composite_overlay(bg_pgba, pgba, overlay_dir)
    _draw_badge(im_pgba, "portrait-gba (Auto-Rotate, Big Tilted AB) | 1080x2400")
    _save(im_pgba, "09_portrait_gba_3_2.png")

    bg_pmenu = _make_background(1080, 2400, game_aspect=4.0 / 3.0, game_label="4:3 Portrait Menu", portrait=True)
    im_pmenu = _composite_overlay(bg_pmenu, pmenu, overlay_dir)
    _draw_badge(im_pmenu, "portrait-4btn-menu | Level-2 Dock | 1080x2400")
    _save(im_pmenu, "10_portrait_menu.png")

    # 11-14. Hitbox debug overlays (Landscape & Portrait)
    _save(render_hitbox_debug(l4, overlay_dir, 2400, 1080), "11_debug_hitbox_landscape_4btn.png")
    _save(render_hitbox_debug(lgba, overlay_dir, 2400, 1080), "12_debug_hitbox_landscape_gba.png")
    _save(render_hitbox_debug(p4, overlay_dir, 1080, 2400), "13_debug_hitbox_portrait_4btn.png")
    _save(render_hitbox_debug(pgba, overlay_dir, 1080, 2400), "14_debug_hitbox_portrait_gba.png")

    return written
