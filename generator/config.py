"""Centralized parametric configuration for the SlatePad RetroArch overlay (v2).

Designed for Android 20:9 smartphones (2400x1080, 2800x1260) in BOTH landscape
and portrait orientations with native RetroArch auto-rotate support.

Architecture (12 linked pages, 100% shared 2-frame APNG/PNG assets):
  Landscape (aspect_ratio = 20/9 = 2.222222):
    - landscape-4btn         (4:3 / 10:9 universal: large D-Pad + large ABXY + L1/L2/R1/R2)
    - landscape-gba          (3:2 GBA zero-occlusion: large D-Pad + big ergonomic AB + L/R)
    - landscape-4btn-menu    (Compact 6-item Level-2 dock over 4btn)
    - landscape-gba-menu     (Compact 6-item Level-2 dock over GBA)
    - landscape-4btn-hidden  (Clean full-screen hidden mode + visible corner restore)
    - landscape-gba-hidden   (Clean full-screen hidden mode + visible corner restore)

  Portrait (aspect_ratio = 9/20 = 0.45, auto-rotated by RetroArch):
    - portrait-4btn          (Handheld lower-deck layout: zero occlusion on 10:9/4:3/3:2)
    - portrait-gba           (Handheld GBA lower-deck layout with large tilted AB)
    - portrait-4btn-menu     (Compact 6-item Level-2 dock)
    - portrait-gba-menu      (Compact 6-item Level-2 dock)
    - portrait-4btn-hidden   (Clean hidden mode + corner restore)
    - portrait-gba-hidden    (Clean hidden mode + corner restore)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Tuple

RGBA = Tuple[int, int, int, int]

# ---------------------------------------------------------------------------
# Reference Screen & Geometry Constants
# ---------------------------------------------------------------------------

OVERLAY_NAME = "SlatePad"
LANDSCAPE_AR = 20.0 / 9.0  # 2.2222222... (2400x1080, 2800x1260)
PORTRAIT_AR = 9.0 / 20.0   # 0.4500000... (1080x2400, 1260x2800)

# High-contrast press multiplier (paired with 2-frame APNG + recommended 0.45-0.60 RA opacity)
DEFAULT_ALPHA_MOD = 2.5
DEFAULT_RANGE_MOD = 1.0
BLOCK_X_SEPARATION = False
BLOCK_Y_SEPARATION = True

# Safe area guides (normalized)
LANDSCAPE_SAFE_X = 0.020
LANDSCAPE_SAFE_TOP = 0.044
LANDSCAPE_SAFE_BOTTOM = 0.056

PORTRAIT_SAFE_X = 0.040
PORTRAIT_SAFE_BOTTOM = 0.048


def rx_from_ry(ry: float, ar: float = LANDSCAPE_AR) -> float:
    """Convert normalized vertical radius to horizontal radius for square/circular shapes."""
    return ry / ar


def ry_from_rx(rx: float, ar: float = PORTRAIT_AR) -> float:
    """Convert normalized horizontal radius to vertical radius for square/circular shapes."""
    return rx * ar


# ---------------------------------------------------------------------------
# Visual Design Tokens (High-Dynamic-Range Slate Palette + Pressed State)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Theme:
    supersample: int = 4
    base_icon_px: int = 128

    # Rest state (higher alpha like RGPad so RA opacity 0.45-0.60 + alpha_mod=2.5 pops clearly!)
    # Primary game controls (D-Pad, A/B/X/Y)
    game_fill: RGBA = (46, 54, 68, 178)
    game_border: RGBA = (212, 222, 236, 196)
    game_glyph: RGBA = (244, 248, 254, 250)

    # Pressed Frame-1 for 2-frame APNG (crisp luminous highlight + subtle pressed inset)
    game_pressed_fill: RGBA = (176, 196, 224, 224)
    game_pressed_border: RGBA = (255, 255, 255, 255)
    game_pressed_glyph: RGBA = (16, 22, 32, 255)

    # D-pad center tile (seamless match with rest arm fill)
    dpad_center_fill: RGBA = (46, 54, 68, 178)
    dpad_center_dot: RGBA = (212, 222, 236, 92)

    # Secondary game controls (L1/L2/R1/R2/L/R/SELECT/START)
    aux_game_fill: RGBA = (38, 46, 58, 162)
    aux_game_border: RGBA = (196, 208, 224, 172)
    aux_game_glyph: RGBA = (236, 242, 250, 242)

    aux_pressed_fill: RGBA = (164, 184, 214, 220)
    aux_pressed_border: RGBA = (255, 255, 255, 255)
    aux_pressed_glyph: RGBA = (16, 22, 32, 255)

    # Emulator utility buttons (cooler recessed slate tone)
    util_fill: RGBA = (30, 38, 50, 166)
    util_border: RGBA = (176, 192, 214, 158)
    util_glyph: RGBA = (224, 234, 246, 240)

    util_pressed_fill: RGBA = (146, 172, 208, 224)
    util_pressed_border: RGBA = (246, 250, 255, 255)
    util_pressed_glyph: RGBA = (14, 20, 30, 255)

    # Secondary floating dock backdrop
    dock_bg_fill: RGBA = (16, 22, 32, 218)
    dock_bg_border: RGBA = (186, 202, 224, 124)

    # Save State & Slot +/- (calm sage/teal semantic accent)
    save_fill: RGBA = (26, 58, 54, 180)
    save_border: RGBA = (126, 222, 194, 204)
    save_glyph: RGBA = (182, 248, 228, 252)
    save_pressed_fill: RGBA = (120, 224, 192, 232)
    save_pressed_glyph: RGBA = (12, 30, 26, 255)

    # Load State (warm amber/sand semantic accent)
    load_fill: RGBA = (62, 48, 28, 180)
    load_border: RGBA = (242, 196, 126, 204)
    load_glyph: RGBA = (254, 228, 184, 252)
    load_pressed_fill: RGBA = (244, 196, 122, 232)
    load_pressed_glyph: RGBA = (32, 22, 10, 255)

    # Active toggle accent (open secondary menu close button)
    active_fill: RGBA = (46, 78, 122, 200)
    active_border: RGBA = (162, 204, 254, 226)
    active_glyph: RGBA = (242, 248, 255, 255)

    # Full-hidden corner restore handle (calm yet clearly discoverable on real screens)
    hidden_handle_fill: RGBA = (38, 48, 62, 128)
    hidden_handle_border: RGBA = (206, 218, 236, 168)
    hidden_handle_glyph: RGBA = (232, 240, 250, 212)

    border_width_ratio: float = 0.028
    util_border_width_ratio: float = 0.032


THEME = Theme()


# ---------------------------------------------------------------------------
# Descriptor & Overlay Page Data Model
# ---------------------------------------------------------------------------

@dataclass
class DescSpec:
    """Single RetroArch overlay descriptor."""

    action: str
    x: float
    y: float
    hitbox: str  # "radial" or "rect"
    rx: float
    ry: float
    overlay: Optional[str] = None
    reach_x: Optional[float] = None
    reach_y: Optional[float] = None
    reach_left: Optional[float] = None
    reach_right: Optional[float] = None
    reach_up: Optional[float] = None
    reach_down: Optional[float] = None
    range_mod: Optional[float] = None
    alpha_mod: Optional[float] = None
    exclusive: bool = False
    range_mod_exclusive: bool = False
    next_target: Optional[str] = None
    group: str = "game"  # "game", "dpad_area", "dpad_visual", "util", "menu", "hidden", "rotate"
    label: str = ""

    def has_hitbox(self) -> bool:
        rl = self.reach_left if self.reach_left is not None else (
            self.reach_x if self.reach_x is not None else 1.0
        )
        rr = self.reach_right if self.reach_right is not None else (
            self.reach_x if self.reach_x is not None else 1.0
        )
        ru = self.reach_up if self.reach_up is not None else (
            self.reach_y if self.reach_y is not None else 1.0
        )
        rd = self.reach_down if self.reach_down is not None else (
            self.reach_y if self.reach_y is not None else 1.0
        )
        if (rl == 0.0 and rr == 0.0) or (ru == 0.0 and rd == 0.0):
            return False
        return self.rx > 0.0 and self.ry > 0.0

    def effective_hitbox(self, use_range_mod: bool = False) -> Tuple[float, float, float, float]:
        """Exact RetroArch input_overlay_desc_init_hitbox math."""
        rl = self.reach_left if self.reach_left is not None else (
            self.reach_x if self.reach_x is not None else 1.0
        )
        rr = self.reach_right if self.reach_right is not None else (
            self.reach_x if self.reach_x is not None else 1.0
        )
        ru = self.reach_up if self.reach_up is not None else (
            self.reach_y if self.reach_y is not None else 1.0
        )
        rd = self.reach_down if self.reach_down is not None else (
            self.reach_y if self.reach_y is not None else 1.0
        )
        x_hb = ((self.x + self.rx * rr) + (self.x - self.rx * rl)) / 2.0
        y_hb = ((self.y + self.ry * rd) + (self.y - self.ry * ru)) / 2.0
        rx_hb = (self.rx * rr + self.rx * rl) / 2.0
        ry_hb = (self.ry * rd + self.ry * ru) / 2.0
        if use_range_mod:
            rm = self.range_mod if self.range_mod is not None else DEFAULT_RANGE_MOD
            rx_hb *= rm
            ry_hb *= rm
        return x_hb, y_hb, rx_hb, ry_hb


@dataclass
class OverlayPageSpec:
    """Single named RetroArch overlay page."""

    name: str
    descs: List[DescSpec] = field(default_factory=list)
    aspect_ratio: float = LANDSCAPE_AR
    alpha_mod: float = DEFAULT_ALPHA_MOD
    range_mod: float = DEFAULT_RANGE_MOD
    full_screen: bool = True
    normalized: bool = True
    block_x_separation: bool = BLOCK_X_SEPARATION
    block_y_separation: bool = BLOCK_Y_SEPARATION


# ---------------------------------------------------------------------------
# Asset Aspect Ratios (used by assets.py so PNGs match rendered aspect cleanly)
# ---------------------------------------------------------------------------

SHOULDER_ASPECT = 3.50  # width / height of shoulder pills
SYSTEM_ASPECT = 2.65    # width / height of SELECT / START capsules
DOCK_ASPECT = 5.45      # width / height of compact 6-item Level-2 dock


# ---------------------------------------------------------------------------
# Common Primitive Builders
# ---------------------------------------------------------------------------

def _auto_rotate_desc(target_page: str) -> DescSpec:
    """Zero-hitbox descriptor used by RetroArch input_overlay_auto_rotate_()."""
    return DescSpec(
        action="overlay_next",
        x=0.0,
        y=0.0,
        hitbox="rect",
        rx=0.0,
        ry=0.0,
        reach_x=0.0,
        next_target=target_page,
        group="rotate",
        label="AUTO-ROTATE",
    )


def _build_dpad(
    cx: float,
    cy: float,
    ry: float,
    ar: float,
    *,
    reach_x: float = 1.24,
    reach_y: float = 1.24,
    range_mod: float = 1.30,
) -> List[DescSpec]:
    """8-way sliding dpad_area + 5 seamless visual arm/center tiles."""
    rx = rx_from_ry(ry, ar)
    tile_rx = rx / 3.0
    tile_ry = ry / 3.0
    step_x = 2.0 * tile_rx
    step_y = 2.0 * tile_ry

    return [
        DescSpec(
            action="dpad_area",
            x=cx,
            y=cy,
            hitbox="radial",
            rx=rx,
            ry=ry,
            overlay=None,
            reach_x=reach_x,
            reach_y=reach_y,
            range_mod=range_mod,
            range_mod_exclusive=True,
            group="dpad_area",
            label="D-PAD",
        ),
        DescSpec("up", cx, cy - step_y, "rect", tile_rx, tile_ry, "assets/dpad_up.png", reach_x=0.0, group="dpad_visual", label="UP"),
        DescSpec("down", cx, cy + step_y, "rect", tile_rx, tile_ry, "assets/dpad_down.png", reach_x=0.0, group="dpad_visual", label="DOWN"),
        DescSpec("left", cx - step_x, cy, "rect", tile_rx, tile_ry, "assets/dpad_left.png", reach_x=0.0, group="dpad_visual", label="LEFT"),
        DescSpec("right", cx + step_x, cy, "rect", tile_rx, tile_ry, "assets/dpad_right.png", reach_x=0.0, group="dpad_visual", label="RIGHT"),
        DescSpec("nul", cx, cy, "rect", tile_rx, tile_ry, "assets/dpad_center.png", reach_x=0.0, group="dpad_visual", label="CENTER"),
    ]


def _make_square_util(
    action: str,
    x: float,
    y: float,
    ry: float,
    ar: float,
    overlay: str,
    label: str,
    *,
    next_target: Optional[str] = None,
    reach: float = 1.45,
    group: str = "util",
) -> DescSpec:
    return DescSpec(
        action=action,
        x=x,
        y=y,
        hitbox="rect",
        rx=rx_from_ry(ry, ar),
        ry=ry,
        overlay=overlay,
        reach_x=reach,
        reach_y=reach,
        exclusive=True,
        next_target=next_target,
        group=group,
        label=label,
    )


# ---------------------------------------------------------------------------
# LANDSCAPE Builders (20:9, AR = 2.222222)
# ---------------------------------------------------------------------------

def _landscape_4btn_controls(
    *,
    more_active: bool,
    more_target: str,
) -> List[DescSpec]:
    """Landscape 4:3 / 10:9 universal layout: enlarged D-Pad & ABXY strictly outside 4:3 [0.20, 0.80]."""
    ar = LANDSCAPE_AR
    lcx, rcx = 0.106, 0.894  # Centers inside 4:3 pillars [0, 0.200] & [0.800, 1.000]
    top_y = 0.090
    l2_y, l1_y = 0.202, 0.304
    main_y = 0.608
    bot_y = 0.902

    descs: List[DescSpec] = []

    # 1. Enlarged D-Pad (visual height 397px @ 1080p = ~25.5mm; X in [0.023, 0.189] < 0.200)
    descs.extend(_build_dpad(lcx, main_y, ry=0.184, ar=ar, reach_x=1.22, reach_y=1.20, range_mod=1.28))

    # 2. Enlarged ABXY diamond (visual diameter 130px @ 1080p = ~8.3mm; X in [0.812, 0.976] > 0.800)
    face_ry = 0.060
    face_rx = rx_from_ry(face_ry, ar)
    off_y = 0.122
    off_x = rx_from_ry(off_y, ar)
    for act, bx, by, img, lbl in [
        ("a", rcx + off_x, main_y, "assets/btn_a.png", "A"),
        ("b", rcx, main_y + off_y, "assets/btn_b.png", "B"),
        ("x", rcx, main_y - off_y, "assets/btn_x.png", "X"),
        ("y", rcx - off_x, main_y, "assets/btn_y.png", "Y"),
    ]:
        descs.append(
            DescSpec(act, bx, by, "radial", face_rx, face_ry, img, reach_x=1.28, reach_y=1.28, range_mod=1.12, exclusive=True, group="game", label=lbl)
        )

    # 3. Shoulders (L1/L2/R1/R2) — sleek wide triggers strictly outside 4:3
    sh_ry = 0.032
    sh_rx = (sh_ry * SHOULDER_ASPECT) / ar  # 0.0504 -> [0.0556, 0.1564]
    for act, bx, by, img, lbl in [
        ("l", lcx, l1_y, "assets/btn_l1.png", "L1"),
        ("l2", lcx, l2_y, "assets/btn_l2.png", "L2"),
        ("r", rcx, l1_y, "assets/btn_r1.png", "R1"),
        ("r2", rcx, l2_y, "assets/btn_r2.png", "R2"),
    ]:
        descs.append(
            DescSpec(act, bx, by, "rect", sh_rx, sh_ry, img, reach_x=1.20, reach_y=1.24, range_mod=1.12, exclusive=True, group="game", label=lbl)
        )

    # 4. Bottom-Left SELECT & START capsules
    sys_ry = 0.025
    sys_rx = (sys_ry * SYSTEM_ASPECT) / ar  # 0.0298
    descs.append(DescSpec("select", 0.064, bot_y, "rect", sys_rx, sys_ry, "assets/btn_select.png", reach_x=1.18, reach_y=1.50, exclusive=True, group="game", label="SELECT"))
    descs.append(DescSpec("start", 0.148, bot_y, "rect", sys_rx, sys_ry, "assets/btn_start.png", reach_x=1.18, reach_y=1.50, exclusive=True, group="game", label="START"))

    # 5. Symmetric Level-1 Utilities (2 Top-Left | 2 Top-Right | 2 Bottom-Right)
    u_ry = 0.033
    descs.extend([
        _make_square_util("menu_toggle", 0.056, top_y, u_ry, ar, "assets/util_menu.png", "MENU"),
        _make_square_util("toggle_fast_forward", 0.152, top_y, u_ry, ar, "assets/util_ff.png", "FF"),
        _make_square_util("save_state", 0.848, top_y, u_ry, ar, "assets/util_save.png", "SAVE"),
        _make_square_util("load_state", 0.944, top_y, u_ry, ar, "assets/util_load.png", "LOAD"),
        _make_square_util("overlay_next", 0.850, bot_y, u_ry, ar, "assets/util_layout_4.png", "GBA", next_target="landscape-gba"),
        _make_square_util(
            "overlay_next",
            0.942,
            bot_y,
            u_ry,
            ar,
            "assets/util_more_active.png" if more_active else "assets/util_more.png",
            "CLOSE" if more_active else "MORE",
            next_target=more_target,
        ),
    ])
    return descs


def _landscape_gba_controls(
    *,
    more_active: bool,
    more_target: str,
) -> List[DescSpec]:
    """Landscape 3:2 GBA layout: enlarged D-Pad + BIG ergonomic tilted A/B + L/R, 0% GBA occlusion."""
    ar = LANDSCAPE_AR
    lcx, rcx = 0.089, 0.911  # Strictly inside 3:2 pillars [0, 0.1625] & [0.8375, 1.000]
    top_y = 0.090
    sh_y = 0.275
    main_y = 0.605
    bot_y = 0.902

    descs: List[DescSpec] = []

    # 1. Enlarged GBA D-Pad (visual height 341px @ 1080p = ~21.9mm; X in [0.018, 0.160] < 0.1625!)
    descs.extend(_build_dpad(lcx, main_y, ry=0.158, ar=ar, reach_x=1.24, reach_y=1.24, range_mod=1.30))

    # 2. BIG Ergonomic GBA A & B (147px diameter @ 1080p = ~9.4mm, classic 33 deg upward-right diagonal!)
    # B left edge = 0.878 - 0.0306 = 0.8474 > 0.8375 (0% GBA occlusion!)
    face_ry = 0.068
    face_rx = rx_from_ry(face_ry, ar)  # 0.0306
    descs.extend([
        DescSpec("b", 0.878, 0.660, "radial", face_rx, face_ry, "assets/btn_b.png", reach_x=1.26, reach_y=1.26, range_mod=1.14, exclusive=True, group="game", label="B"),
        DescSpec("a", 0.948, 0.560, "radial", face_rx, face_ry, "assets/btn_a.png", reach_x=1.26, reach_y=1.26, range_mod=1.14, exclusive=True, group="game", label="A"),
    ])

    # 3. Single roomy L & R triggers strictly outside 3:2 GBA
    sh_ry = 0.034
    sh_rx = (sh_ry * SHOULDER_ASPECT) / ar  # 0.05355 -> [0.0355, 0.1426] < 0.1625!
    descs.extend([
        DescSpec("l", lcx, sh_y, "rect", sh_rx, sh_ry, "assets/btn_l.png", reach_x=1.20, reach_y=1.35, range_mod=1.14, exclusive=True, group="game", label="L"),
        DescSpec("r", rcx, sh_y, "rect", sh_rx, sh_ry, "assets/btn_r.png", reach_x=1.20, reach_y=1.35, range_mod=1.14, exclusive=True, group="game", label="R"),
    ])

    # 4. Bottom-Left SELECT & START strictly inside 3:2 left pillar (<= 0.154 < 0.1625!)
    sys_ry = 0.023
    sys_rx = (sys_ry * SYSTEM_ASPECT) / ar  # 0.0274
    descs.append(DescSpec("select", 0.052, bot_y, "rect", sys_rx, sys_ry, "assets/btn_select.png", reach_x=1.12, reach_y=1.55, exclusive=True, group="game", label="SELECT"))
    descs.append(DescSpec("start", 0.122, bot_y, "rect", sys_rx, sys_ry, "assets/btn_start.png", reach_x=1.12, reach_y=1.55, exclusive=True, group="game", label="START"))

    # 5. Symmetric Level-1 Utilities strictly inside 3:2 pillars
    u_ry = 0.031
    descs.extend([
        _make_square_util("menu_toggle", 0.048, top_y, u_ry, ar, "assets/util_menu.png", "MENU"),
        _make_square_util("toggle_fast_forward", 0.130, top_y, u_ry, ar, "assets/util_ff.png", "FF"),
        _make_square_util("save_state", 0.870, top_y, u_ry, ar, "assets/util_save.png", "SAVE"),
        _make_square_util("load_state", 0.952, top_y, u_ry, ar, "assets/util_load.png", "LOAD"),
        _make_square_util("overlay_next", 0.870, bot_y, u_ry, ar, "assets/util_layout_2lr.png", "4BTN", next_target="landscape-4btn"),
        _make_square_util(
            "overlay_next",
            0.950,
            bot_y,
            u_ry,
            ar,
            "assets/util_more_active.png" if more_active else "assets/util_more.png",
            "CLOSE" if more_active else "MORE",
            next_target=more_target,
        ),
    ])
    return descs


def _landscape_secondary_dock(hidden_target: str) -> List[DescSpec]:
    """Streamlined 6-item Level-2 floating dock at top-center (Slot-, Slot+, Rewind, Slow, Shot | Hide)."""
    ar = LANDSCAPE_AR
    dock_y = 0.090
    dock_ry = 0.048
    dock_rx = (dock_ry * DOCK_ASPECT) / ar  # 0.1177? Wait: make spacious dock spanning ~0.46 width!
    # 6 items from x=0.320 to x=0.680 (width 0.36 + padding -> rx = 0.228, ratio = 0.228*2.222/0.048 = 10.55)
    dock_rx = 0.228
    u_ry = 0.031

    descs: List[DescSpec] = [
        DescSpec("nul", 0.500, dock_y, "rect", dock_rx, dock_ry, "assets/util_dock_bg_land.png", reach_x=0.0, group="menu", label="DOCK")
    ]
    items = [
        ("state_slot_decrease", 0.312, "assets/util_slot_dec.png", "SLOT-", None),
        ("state_slot_increase", 0.380, "assets/util_slot_inc.png", "SLOT+", None),
        ("rewind", 0.448, "assets/util_rewind.png", "REWIND", None),
        ("toggle_slowmotion", 0.516, "assets/util_slowmo.png", "SLOW", None),
        ("screenshot", 0.584, "assets/util_screenshot.png", "SHOT", None),
        ("overlay_next", 0.684, "assets/util_full_hide.png", "HIDE", hidden_target),
    ]
    for action, ix, icon, label, target in items:
        descs.append(_make_square_util(action, ix, dock_y, u_ry, ar, icon, label, next_target=target, reach=1.35, group="menu"))
    return descs


def _landscape_hidden_restore(restore_target: str) -> List[DescSpec]:
    """Clean hidden mode with discoverable bottom-right restore button."""
    ry = 0.026
    rx = rx_from_ry(ry, LANDSCAPE_AR)
    return [
        DescSpec(
            action="overlay_next",
            x=0.946,
            y=0.902,
            hitbox="radial",
            rx=rx,
            ry=ry,
            overlay="assets/util_hidden_restore.png",
            reach_x=2.20,
            reach_y=2.20,
            alpha_mod=2.8,
            exclusive=True,
            next_target=restore_target,
            group="hidden",
            label="RESTORE",
        )
    ]


# ---------------------------------------------------------------------------
# PORTRAIT Builders (9:20, AR = 0.45 — Auto-Rotate Handheld Deck)
# All controls sit below y >= 0.47 so 3:2 / 4:3 / 10:9 game viewports stay 100% clear!
# ---------------------------------------------------------------------------

def _portrait_common_chrome(
    *,
    layout_icon: str,
    next_layout_target: str,
    more_active: bool,
    more_target: str,
) -> List[DescSpec]:
    ar = PORTRAIT_AR
    top_bar_y = 0.525
    bot_y = 0.905
    u_rx = 0.056
    u_ry = ry_from_rx(u_rx, ar)  # 0.0252

    # Bottom-center SELECT & START capsules
    sys_rx = 0.095
    sys_ry = (sys_rx / SYSTEM_ASPECT) * ar  # 0.0161

    return [
        # Utility strip cleanly below game viewport
        _make_square_util("menu_toggle", 0.115, top_bar_y, u_ry, ar, "assets/util_menu.png", "MENU", reach=1.35),
        _make_square_util("toggle_fast_forward", 0.275, top_bar_y, u_ry, ar, "assets/util_ff.png", "FF", reach=1.35),
        _make_square_util("save_state", 0.725, top_bar_y, u_ry, ar, "assets/util_save.png", "SAVE", reach=1.35),
        _make_square_util("load_state", 0.885, top_bar_y, u_ry, ar, "assets/util_load.png", "LOAD", reach=1.35),
        # Bottom handheld utility + system row (balanced symmetry, zero hitbox overlap)
        DescSpec("select", 0.185, bot_y, "rect", sys_rx, sys_ry, "assets/btn_select.png", reach_x=1.16, reach_y=1.75, exclusive=True, group="game", label="SELECT"),
        DescSpec("start", 0.435, bot_y, "rect", sys_rx, sys_ry, "assets/btn_start.png", reach_x=1.16, reach_y=1.75, exclusive=True, group="game", label="START"),
        _make_square_util("overlay_next", 0.725, bot_y, u_ry, ar, layout_icon, "LAYOUT", next_target=next_layout_target, reach=1.30),
        _make_square_util(
            "overlay_next",
            0.885,
            bot_y,
            u_ry,
            ar,
            "assets/util_more_active.png" if more_active else "assets/util_more.png",
            "CLOSE" if more_active else "MORE",
            next_target=more_target,
            reach=1.30,
        ),
    ]


def _portrait_4btn_controls(*, more_active: bool, more_target: str) -> List[DescSpec]:
    ar = PORTRAIT_AR
    sh_y = 0.605
    main_y = 0.755
    descs: List[DescSpec] = []

    # Generous handheld D-Pad (width 390px @ 1080w ≈ 25mm!)
    dpad_ry = ry_from_rx(0.180, ar)  # 0.081
    descs.extend(_build_dpad(0.245, main_y, ry=dpad_ry, ar=ar, reach_x=1.22, reach_y=1.22, range_mod=1.28))

    # Generous ABXY diamond (142px diameter @ 1080w ≈ 9.1mm!)
    face_rx = 0.066
    face_ry = ry_from_rx(face_rx, ar)  # 0.0297
    off_x = 0.134
    off_y = ry_from_rx(off_x, ar)      # 0.0603
    rcx = 0.755
    for act, bx, by, img, lbl in [
        ("a", rcx + off_x, main_y, "assets/btn_a.png", "A"),
        ("b", rcx, main_y + off_y, "assets/btn_b.png", "B"),
        ("x", rcx, main_y - off_y, "assets/btn_x.png", "X"),
        ("y", rcx - off_x, main_y, "assets/btn_y.png", "Y"),
    ]:
        descs.append(
            DescSpec(act, bx, by, "radial", face_rx, face_ry, img, reach_x=1.26, reach_y=1.26, range_mod=1.12, exclusive=True, group="game", label=lbl)
        )

    # Shoulders L2 / L1 / R1 / R2 in one crisp horizontal row
    sh_rx = 0.095
    sh_ry = (sh_rx / SHOULDER_ASPECT) * ar  # 0.0122
    for act, bx, img, lbl in [
        ("l2", 0.145, "assets/btn_l2.png", "L2"),
        ("l", 0.365, "assets/btn_l1.png", "L1"),
        ("r", 0.635, "assets/btn_r1.png", "R1"),
        ("r2", 0.855, "assets/btn_r2.png", "R2"),
    ]:
        descs.append(
            DescSpec(act, bx, sh_y, "rect", sh_rx, sh_ry, img, reach_x=1.10, reach_y=1.65, range_mod=1.12, exclusive=True, group="game", label=lbl)
        )

    descs.extend(
        _portrait_common_chrome(
            layout_icon="assets/util_layout_4.png",
            next_layout_target="portrait-gba",
            more_active=more_active,
            more_target=more_target,
        )
    )
    return descs


def _portrait_gba_controls(*, more_active: bool, more_target: str) -> List[DescSpec]:
    ar = PORTRAIT_AR
    sh_y = 0.605
    main_y = 0.755
    descs: List[DescSpec] = []

    # Generous handheld D-Pad
    dpad_ry = ry_from_rx(0.185, ar)
    descs.extend(_build_dpad(0.245, main_y, ry=dpad_ry, ar=ar, reach_x=1.24, reach_y=1.24, range_mod=1.30))

    # Huge classic Game Boy / GBA tilted B & A (168px diameter @ 1080w ≈ 10.8mm!)
    face_rx = 0.078
    face_ry = ry_from_rx(face_rx, ar)  # 0.0351
    descs.extend([
        DescSpec("b", 0.645, 0.785, "radial", face_rx, face_ry, "assets/btn_b.png", reach_x=1.24, reach_y=1.24, range_mod=1.14, exclusive=True, group="game", label="B"),
        DescSpec("a", 0.845, 0.720, "radial", face_rx, face_ry, "assets/btn_a.png", reach_x=1.24, reach_y=1.24, range_mod=1.14, exclusive=True, group="game", label="A"),
    ])

    # Wide comfortable L & R triggers
    sh_rx = 0.145
    sh_ry = (sh_rx / SHOULDER_ASPECT) * ar  # 0.0186
    descs.extend([
        DescSpec("l", 0.235, sh_y, "rect", sh_rx, sh_ry, "assets/btn_l.png", reach_x=1.15, reach_y=1.50, range_mod=1.14, exclusive=True, group="game", label="L"),
        DescSpec("r", 0.765, sh_y, "rect", sh_rx, sh_ry, "assets/btn_r.png", reach_x=1.15, reach_y=1.50, range_mod=1.14, exclusive=True, group="game", label="R"),
    ])

    descs.extend(
        _portrait_common_chrome(
            layout_icon="assets/util_layout_2lr.png",
            next_layout_target="portrait-4btn",
            more_active=more_active,
            more_target=more_target,
        )
    )
    return descs


def _portrait_secondary_dock(hidden_target: str) -> List[DescSpec]:
    """Compact 6-item Level-2 dock hovering right above the portrait utility strip."""
    ar = PORTRAIT_AR
    dock_y = 0.455
    u_rx = 0.054
    u_ry = ry_from_rx(u_rx, ar)  # 0.0243
    dock_rx = 0.460
    dock_ry = 0.036

    descs: List[DescSpec] = [
        DescSpec("nul", 0.500, dock_y, "rect", dock_rx, dock_ry, "assets/util_dock_bg_port.png", reach_x=0.0, group="menu", label="DOCK")
    ]
    items = [
        ("state_slot_decrease", 0.115, "assets/util_slot_dec.png", "SLOT-", None),
        ("state_slot_increase", 0.255, "assets/util_slot_inc.png", "SLOT+", None),
        ("rewind", 0.395, "assets/util_rewind.png", "REWIND", None),
        ("toggle_slowmotion", 0.535, "assets/util_slowmo.png", "SLOW", None),
        ("screenshot", 0.675, "assets/util_screenshot.png", "SHOT", None),
        ("overlay_next", 0.875, "assets/util_full_hide.png", "HIDE", hidden_target),
    ]
    for action, ix, icon, label, target in items:
        descs.append(_make_square_util(action, ix, dock_y, u_ry, ar, icon, label, next_target=target, reach=1.22, group="menu"))
    return descs


def _portrait_hidden_restore(restore_target: str) -> List[DescSpec]:
    rx = 0.048
    ry = ry_from_rx(rx, PORTRAIT_AR)
    return [
        DescSpec(
            action="overlay_next",
            x=0.895,
            y=0.905,
            hitbox="radial",
            rx=rx,
            ry=ry,
            overlay="assets/util_hidden_restore.png",
            reach_x=2.00,
            reach_y=2.00,
            alpha_mod=2.8,
            exclusive=True,
            next_target=restore_target,
            group="hidden",
            label="RESTORE",
        )
    ]


# ---------------------------------------------------------------------------
# Complete 12-Page Overlay State Machine (Landscape + Portrait Auto-Rotate)
# ---------------------------------------------------------------------------

def build_all_pages(default_page: str = "landscape-4btn") -> List[OverlayPageSpec]:
    pages: List[OverlayPageSpec] = [
        # --- Landscape pages (AR = 20/9) ---
        OverlayPageSpec(
            name="landscape-4btn",
            aspect_ratio=LANDSCAPE_AR,
            descs=[_auto_rotate_desc("portrait-4btn")]
            + _landscape_4btn_controls(more_active=False, more_target="landscape-4btn-menu"),
        ),
        OverlayPageSpec(
            name="landscape-gba",
            aspect_ratio=LANDSCAPE_AR,
            descs=[_auto_rotate_desc("portrait-gba")]
            + _landscape_gba_controls(more_active=False, more_target="landscape-gba-menu"),
        ),
        OverlayPageSpec(
            name="landscape-4btn-menu",
            aspect_ratio=LANDSCAPE_AR,
            descs=[_auto_rotate_desc("portrait-4btn-menu")]
            + _landscape_4btn_controls(more_active=True, more_target="landscape-4btn")
            + _landscape_secondary_dock(hidden_target="landscape-4btn-hidden"),
        ),
        OverlayPageSpec(
            name="landscape-gba-menu",
            aspect_ratio=LANDSCAPE_AR,
            descs=[_auto_rotate_desc("portrait-gba-menu")]
            + _landscape_gba_controls(more_active=True, more_target="landscape-gba")
            + _landscape_secondary_dock(hidden_target="landscape-gba-hidden"),
        ),
        OverlayPageSpec(
            name="landscape-4btn-hidden",
            aspect_ratio=LANDSCAPE_AR,
            descs=[_auto_rotate_desc("portrait-4btn-hidden")]
            + _landscape_hidden_restore(restore_target="landscape-4btn"),
        ),
        OverlayPageSpec(
            name="landscape-gba-hidden",
            aspect_ratio=LANDSCAPE_AR,
            descs=[_auto_rotate_desc("portrait-gba-hidden")]
            + _landscape_hidden_restore(restore_target="landscape-gba"),
        ),
        # --- Portrait pages (AR = 9/20, auto-rotated by RetroArch) ---
        OverlayPageSpec(
            name="portrait-4btn",
            aspect_ratio=PORTRAIT_AR,
            descs=[_auto_rotate_desc("landscape-4btn")]
            + _portrait_4btn_controls(more_active=False, more_target="portrait-4btn-menu"),
        ),
        OverlayPageSpec(
            name="portrait-gba",
            aspect_ratio=PORTRAIT_AR,
            descs=[_auto_rotate_desc("landscape-gba")]
            + _portrait_gba_controls(more_active=False, more_target="portrait-gba-menu"),
        ),
        OverlayPageSpec(
            name="portrait-4btn-menu",
            aspect_ratio=PORTRAIT_AR,
            descs=[_auto_rotate_desc("landscape-4btn-menu")]
            + _portrait_4btn_controls(more_active=True, more_target="portrait-4btn")
            + _portrait_secondary_dock(hidden_target="portrait-4btn-hidden"),
        ),
        OverlayPageSpec(
            name="portrait-gba-menu",
            aspect_ratio=PORTRAIT_AR,
            descs=[_auto_rotate_desc("landscape-gba-menu")]
            + _portrait_gba_controls(more_active=True, more_target="portrait-gba")
            + _portrait_secondary_dock(hidden_target="portrait-gba-hidden"),
        ),
        OverlayPageSpec(
            name="portrait-4btn-hidden",
            aspect_ratio=PORTRAIT_AR,
            descs=[_auto_rotate_desc("landscape-4btn-hidden")]
            + _portrait_hidden_restore(restore_target="portrait-4btn"),
        ),
        OverlayPageSpec(
            name="portrait-gba-hidden",
            aspect_ratio=PORTRAIT_AR,
            descs=[_auto_rotate_desc("landscape-gba-hidden")]
            + _portrait_hidden_restore(restore_target="portrait-gba"),
        ),
    ]
    if default_page != pages[0].name:
        idx = next((i for i, p in enumerate(pages) if p.name == default_page), None)
        if idx is None:
            raise ValueError(f"Unknown default_page: '{default_page}'")
        pages.insert(0, pages.pop(idx))
    return pages
