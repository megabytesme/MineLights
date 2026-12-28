#!/usr/bin/env python3
"""Render synced Minecraft screenshots + OpenRGB LED frames onto a virtual RGB setup.

Supports two layouts rendered from the exact same captured data (no duplicate runs):
  - desktop (default): Monitor + full-tower PC case (populated DVD,
    5.25" floppy, 3.5" floppy bays, front I/O with static red LEDs, animated
    230mm fan lit by an inner ring of 8 LEDs) + taller rounded RGB mousemat +
    full-size mechanical keyboard + gaming mouse.
  - laptop: Silver/platinum 3:2 laptop (matching top/bottom
    halves, ribbed hinge, authentic compact laptop keyboard, glass trackpad) +
    mouse on a rounded mat set off to the right.

Outputs exact 16:9 3840x2160 (4K) PNG / Horizon-safe JPEG (<= 1 MiB), GIF, or MP4.
"""

import argparse
import bisect
from concurrent.futures import ProcessPoolExecutor
import json
import math
import os
import random
import shutil
import subprocess
from typing import Dict, List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from keyboard_layout import KEY_LAYOUT, KEYBOARD_HEIGHT_UNITS, KEYBOARD_WIDTH_UNITS

RGB = Tuple[int, int, int]

CANVAS_W = 1920
CANVAS_H = 1080
OUTPUT_SCALE = 2  # 3840x2160 (4K 16:9)

# Compact 3:2 laptop keyboard layout (15.0u wide, 6 rows)
# Each entry is (openrgb_led_name, label, x_u, y_u, w_u, h_u)
LAPTOP_KEY_LAYOUT = [
    # Function row (half-height slim row, y = 0.0, h = 0.65)
    ("Key: Escape", "Esc", 0.0, 0.0, 1.0, 0.65),
    ("Key: F1", "F1", 1.0, 0.0, 1.0, 0.65),
    ("Key: F2", "F2", 2.0, 0.0, 1.0, 0.65),
    ("Key: F3", "F3", 3.0, 0.0, 1.0, 0.65),
    ("Key: F4", "F4", 4.0, 0.0, 1.0, 0.65),
    ("Key: F5", "F5", 5.0, 0.0, 1.0, 0.65),
    ("Key: F6", "F6", 6.0, 0.0, 1.0, 0.65),
    ("Key: F7", "F7", 7.0, 0.0, 1.0, 0.65),
    ("Key: F8", "F8", 8.0, 0.0, 1.0, 0.65),
    ("Key: F9", "F9", 9.0, 0.0, 1.0, 0.65),
    ("Key: F10", "F10", 10.0, 0.0, 1.0, 0.65),
    ("Key: F11", "F11", 11.0, 0.0, 1.0, 0.65),
    ("Key: F12", "F12", 12.0, 0.0, 1.0, 0.65),
    ("Key: Insert", "Ins", 13.0, 0.0, 1.0, 0.65),
    ("Key: Delete", "Del", 14.0, 0.0, 1.0, 0.65),

    # Number row (y = 0.72)
    ("Key: `", "`", 0.0, 0.72, 1.0, 1.0),
    ("Key: 1", "1", 1.0, 0.72, 1.0, 1.0),
    ("Key: 2", "2", 2.0, 0.72, 1.0, 1.0),
    ("Key: 3", "3", 3.0, 0.72, 1.0, 1.0),
    ("Key: 4", "4", 4.0, 0.72, 1.0, 1.0),
    ("Key: 5", "5", 5.0, 0.72, 1.0, 1.0),
    ("Key: 6", "6", 6.0, 0.72, 1.0, 1.0),
    ("Key: 7", "7", 7.0, 0.72, 1.0, 1.0),
    ("Key: 8", "8", 8.0, 0.72, 1.0, 1.0),
    ("Key: 9", "9", 9.0, 0.72, 1.0, 1.0),
    ("Key: 0", "0", 10.0, 0.72, 1.0, 1.0),
    ("Key: -", "-", 11.0, 0.72, 1.0, 1.0),
    ("Key: =", "=", 12.0, 0.72, 1.0, 1.0),
    ("Key: Backspace", "Bksp", 13.0, 0.72, 2.0, 1.0),

    # QWERTY row (y = 1.72)
    ("Key: Tab", "Tab", 0.0, 1.72, 1.5, 1.0),
    ("Key: Q", "Q", 1.5, 1.72, 1.0, 1.0),
    ("Key: W", "W", 2.5, 1.72, 1.0, 1.0),
    ("Key: E", "E", 3.5, 1.72, 1.0, 1.0),
    ("Key: R", "R", 4.5, 1.72, 1.0, 1.0),
    ("Key: T", "T", 5.5, 1.72, 1.0, 1.0),
    ("Key: Y", "Y", 6.5, 1.72, 1.0, 1.0),
    ("Key: U", "U", 7.5, 1.72, 1.0, 1.0),
    ("Key: I", "I", 8.5, 1.72, 1.0, 1.0),
    ("Key: O", "O", 9.5, 1.72, 1.0, 1.0),
    ("Key: P", "P", 10.5, 1.72, 1.0, 1.0),
    ("Key: [", "[", 11.5, 1.72, 1.0, 1.0),
    ("Key: ]", "]", 12.5, 1.72, 1.0, 1.0),
    ("Key: \\ (ANSI)", "\\", 13.5, 1.72, 1.5, 1.0),

    # ASDF row (y = 2.72)
    ("Key: Caps Lock", "Caps", 0.0, 2.72, 1.75, 1.0),
    ("Key: A", "A", 1.75, 2.72, 1.0, 1.0),
    ("Key: S", "S", 2.75, 2.72, 1.0, 1.0),
    ("Key: D", "D", 3.75, 2.72, 1.0, 1.0),
    ("Key: F", "F", 4.75, 2.72, 1.0, 1.0),
    ("Key: G", "G", 5.75, 2.72, 1.0, 1.0),
    ("Key: H", "H", 6.75, 2.72, 1.0, 1.0),
    ("Key: J", "J", 7.75, 2.72, 1.0, 1.0),
    ("Key: K", "K", 8.75, 2.72, 1.0, 1.0),
    ("Key: L", "L", 9.75, 2.72, 1.0, 1.0),
    ("Key: ;", ";", 10.75, 2.72, 1.0, 1.0),
    ("Key: '", "'", 11.75, 2.72, 1.0, 1.0),
    ("Key: Enter", "Enter", 12.75, 2.72, 2.25, 1.0),

    # ZXCV row (y = 3.72)
    ("Key: Left Shift", "Shift", 0.0, 3.72, 2.25, 1.0),
    ("Key: Z", "Z", 2.25, 3.72, 1.0, 1.0),
    ("Key: X", "X", 3.25, 3.72, 1.0, 1.0),
    ("Key: C", "C", 4.25, 3.72, 1.0, 1.0),
    ("Key: V", "V", 5.25, 3.72, 1.0, 1.0),
    ("Key: B", "B", 6.25, 3.72, 1.0, 1.0),
    ("Key: N", "N", 7.25, 3.72, 1.0, 1.0),
    ("Key: M", "M", 8.25, 3.72, 1.0, 1.0),
    ("Key: ,", ",", 9.25, 3.72, 1.0, 1.0),
    ("Key: .", ".", 10.25, 3.72, 1.0, 1.0),
    ("Key: /", "/", 11.25, 3.72, 1.0, 1.0),
    ("Key: Right Shift", "Shift", 12.25, 3.72, 2.75, 1.0),

    # Bottom row with compact arrow cluster (y = 4.72)
    ("Key: Left Control", "Ctrl", 0.0, 4.72, 1.25, 1.0),
    ("Key: Right Windows", "Fn", 1.25, 4.72, 1.0, 1.0),
    ("Key: Left Windows", "Win", 2.25, 4.72, 1.0, 1.0),
    ("Key: Left Alt", "Alt", 3.25, 4.72, 1.25, 1.0),
    ("Key: Space", "", 4.5, 4.72, 5.25, 1.0),
    ("Key: Right Alt", "Alt", 9.75, 4.72, 1.0, 1.0),
    ("Key: Menu", "Menu", 10.75, 4.72, 1.25, 1.0),
    ("Key: Left Arrow", "<", 12.0, 4.72, 1.0, 1.0),
    ("Key: Up Arrow", "^", 13.0, 4.72, 1.0, 0.5),
    ("Key: Down Arrow", "v", 13.0, 5.22, 1.0, 0.5),
    ("Key: Right Arrow", ">", 14.0, 4.72, 1.0, 1.0),
]

LAPTOP_KB_W_UNITS = 15.0
LAPTOP_KB_H_UNITS = 5.72

# Map full-size OpenRGB LED name -> index in kb_colors
KEY_NAME_TO_IDX = {entry[0]: idx for idx, entry in enumerate(KEY_LAYOUT)}


def load_font(size: int) -> ImageFont.ImageFont:
    for candidate in (
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if os.path.exists(candidate):
            try:
                return ImageFont.truetype(candidate, size)
            except OSError:
                pass
    return ImageFont.load_default()


def avg_rgb(colors: List[RGB]) -> RGB:
    lit = [c for c in colors if max(c) > 8]
    if not lit:
        return (20, 24, 34)
    return (
        sum(c[0] for c in lit) // len(lit),
        sum(c[1] for c in lit) // len(lit),
        sum(c[2] for c in lit) // len(lit),
    )


def blend_rgb(a: RGB, b: RGB, t: float) -> RGB:
    return (
        int(a[0] + (b[0] - a[0]) * t),
        int(a[1] + (b[1] - a[1]) * t),
        int(a[2] + (b[2] - a[2]) * t),
    )


def draw_mouse(
    base: Image.Image,
    mx: int,
    my: int,
    mw: int,
    mh: int,
    mouse_colors: List[RGB],
    ambient: RGB,
) -> Image.Image:
    m_logo = mouse_colors[0] if len(mouse_colors) > 0 else ambient
    m_wheel = mouse_colors[1] if len(mouse_colors) > 1 else m_logo
    m_fl = mouse_colors[2] if len(mouse_colors) > 2 else m_logo
    m_fr = mouse_colors[3] if len(mouse_colors) > 3 else m_logo

    mouse_glow = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    mdg = ImageDraw.Draw(mouse_glow)
    arc_box = [mx + 2, my + 2, mx + mw - 2, my + int(mh * 0.63)]
    if max(m_logo) > 10:
        mdg.ellipse([mx + int(mw * 0.28), my + int(mh * 0.59), mx + mw - int(mw * 0.28), my + int(mh * 0.86)], fill=(*m_logo, 180))
    if max(m_wheel) > 10:
        mdg.rounded_rectangle([mx + mw // 2 - 10, my + 24, mx + mw // 2 + 10, my + 60], radius=6, fill=(*m_wheel, 220))
    if max(m_fl) > 10:
        mdg.arc(arc_box, start=188, end=258, fill=(*m_fl, 220), width=10)
    if max(m_fr) > 10:
        mdg.arc(arc_box, start=282, end=352, fill=(*m_fr, 220), width=10)
    mouse_glow = mouse_glow.filter(ImageFilter.GaussianBlur(10))
    base = Image.alpha_composite(base, mouse_glow)

    draw = ImageDraw.Draw(base)
    draw.rounded_rectangle([mx, my, mx + mw, my + mh], radius=mw // 2 - 6, fill=(24, 27, 35, 255), outline=(58, 65, 82, 255), width=2)
    draw.line([(mx + mw // 2, my + 2), (mx + mw // 2, my + int(mh * 0.43))], fill=(45, 50, 64, 255), width=2)
    draw.line([(mx + 6, my + int(mh * 0.43)), (mx + mw - 6, my + int(mh * 0.43))], fill=(45, 50, 64, 255), width=2)
    draw.arc(arc_box, start=188, end=258, fill=(*m_fl, 255), width=4)
    draw.arc(arc_box, start=282, end=352, fill=(*m_fr, 255), width=4)
    draw.rounded_rectangle([mx + mw // 2 - 6, my + 24, mx + mw // 2 + 6, my + 56], radius=5, fill=(*m_wheel, 255))
    draw.ellipse(
        [mx + int(mw * 0.36), my + int(mh * 0.64), mx + mw - int(mw * 0.36), my + int(mh * 0.83)],
        fill=(*blend_rgb((24, 27, 35), m_logo, 0.8), 255),
        outline=(*m_logo, 255),
        width=2,
    )
    return base


def draw_rounded_rgb_mousemat(
    base: Image.Image,
    mat_x: int,
    mat_y: int,
    mat_w: int,
    mat_h: int,
    radius: int,
    mat_colors: List[RGB],
    ambient: RGB,
) -> Image.Image:
    n_mat = max(1, len(mat_colors))
    left_col = mat_colors[0] if mat_colors else ambient
    right_col = mat_colors[n_mat // 2] if mat_colors else ambient

    mask = Image.new("L", (CANVAS_W, CANVAS_H), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([mat_x, mat_y, mat_x + mat_w, mat_y + mat_h], radius=radius, outline=255, width=10)

    grad = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for x in range(mat_x - 10, mat_x + mat_w + 10, 4):
        t = max(0.0, min(1.0, (x - mat_x) / max(1, mat_w)))
        if len(mat_colors) >= 2:
            pos = t * (len(mat_colors) - 1)
            lo = int(pos)
            hi = min(len(mat_colors) - 1, lo + 1)
            col = blend_rgb(mat_colors[lo], mat_colors[hi], pos - lo)
        else:
            col = blend_rgb(left_col, right_col, t)
        gd.line([(x, mat_y - 10), (x, mat_y + mat_h + 10)], fill=(*col, 255), width=4)

    glow_layer = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    glow_layer.paste(grad, (0, 0), mask)
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(14))
    base = Image.alpha_composite(base, glow_layer)

    draw = ImageDraw.Draw(base)
    draw.rounded_rectangle([mat_x, mat_y, mat_x + mat_w, mat_y + mat_h], radius=radius, fill=(21, 23, 30, 255))

    crisp_mask = Image.new("L", (CANVAS_W, CANVAS_H), 0)
    cmd = ImageDraw.Draw(crisp_mask)
    cmd.rounded_rectangle([mat_x, mat_y, mat_x + mat_w, mat_y + mat_h], radius=radius, outline=255, width=4)
    crisp_layer = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    crisp_layer.paste(grad, (0, 0), crisp_mask)
    base = Image.alpha_composite(base, crisp_layer)
    return base


def draw_keyboard(
    base: Image.Image,
    kb_x: int,
    kb_y: int,
    unit: float,
    kb_colors: List[RGB],
    layout_spec=None,
    frame_fill: RGB = (18, 20, 26),
    frame_outline: RGB = (48, 54, 68),
    key_base: RGB = (28, 31, 40),
    show_bezel: bool = True,
) -> Image.Image:
    spec = layout_spec if layout_spec is not None else KEY_LAYOUT
    w_units = max(x + w for _, _, x, _, w, _ in spec)
    h_units = max(y + h for _, _, _, y, _, h in spec)
    kb_w = int(w_units * unit)
    kb_h = int(h_units * unit)

    draw = ImageDraw.Draw(base)
    if show_bezel:
        draw.rounded_rectangle(
            [kb_x - 14, kb_y - 14, kb_x + kb_w + 14, kb_y + kb_h + 14],
            radius=12,
            fill=(*frame_fill, 255),
            outline=(*frame_outline, 255),
            width=2,
        )

    key_glow = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    kg = ImageDraw.Draw(key_glow)
    font_small = load_font(max(9, int(unit * 0.25)))

    for led_name, _key_label, ux, uy, uw, uh in spec:
        idx = KEY_NAME_TO_IDX.get(led_name, -1)
        rgb = kb_colors[idx] if 0 <= idx < len(kb_colors) else (0, 0, 0)
        x0 = kb_x + int(ux * unit) + 2
        y0 = kb_y + int(uy * unit) + 2
        x1 = kb_x + int((ux + uw) * unit) - 2
        y1 = kb_y + int((uy + uh) * unit) - 2
        if max(rgb) > 10:
            kg.rounded_rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], radius=5, fill=(*rgb, 140))

    key_glow = key_glow.filter(ImageFilter.GaussianBlur(7))
    base = Image.alpha_composite(base, key_glow)
    draw = ImageDraw.Draw(base)

    for led_name, key_label, ux, uy, uw, uh in spec:
        idx = KEY_NAME_TO_IDX.get(led_name, -1)
        rgb = kb_colors[idx] if 0 <= idx < len(kb_colors) else (0, 0, 0)
        x0 = kb_x + int(ux * unit) + 2
        y0 = kb_y + int(uy * unit) + 2
        x1 = kb_x + int((ux + uw) * unit) - 2
        y1 = kb_y + int((uy + uh) * unit) - 2
        fill = blend_rgb(key_base, rgb, 0.36) if max(rgb) > 10 else key_base
        outline = blend_rgb((62, 68, 82), rgb, 0.85) if max(rgb) > 10 else (50, 56, 68)
        draw.rounded_rectangle([x0, y0, x1, y1], radius=5, fill=(*fill, 255), outline=(*outline, 255), width=2)
        if key_label:
            text_col = blend_rgb((215, 222, 232), rgb, 0.6) if max(rgb) > 10 else (122, 130, 148)
            tx_off = 5 if uh >= 0.7 else 4
            ty_off = 4 if uh >= 0.7 else 2
            draw.text((x0 + tx_off, y0 + ty_off), key_label, fill=(*text_col, 255), font=font_small)
    return base


def draw_desktop_tower(
    base: Image.Image,
    tx: int,
    ty: int,
    tw: int,
    th: int,
    ambient: RGB,
    fan_colors: Optional[List[RGB]] = None,
    fan_angle_deg: float = 0.0,
    hdd_active: bool = True,
) -> Image.Image:
    """Full-tower PC case with front I/O, static red LEDs,
    proportionally accurate 5.25"/3.5" drive bays, and an animated 230mm intake
    fan lit by 8 individually sampled LEDs around the outer edge of the hub ring."""
    fan_cx = tx + tw // 2
    fan_cy = ty + int(th * 0.77)
    fan_r = int(tw * 0.34)
    hub_r = 22
    # 8 LEDs placed tightly on the outer edge of the innermost hub ring
    led_ring_r = hub_r + 6

    # Sample 8 distinct LEDs across the live keyboard + mousemat so per-key effects
    # (like rain droplets, fire flicker, and portal swirls) animate each fan LED individually
    if fan_colors and len(fan_colors) >= 16:
        sample_idxs = [int(i * len(fan_colors) / 8) % len(fan_colors) for i in range(8)]
        ring_cols = [fan_colors[idx] for idx in sample_idxs]
    elif fan_colors:
        ring_cols = [fan_colors[i % len(fan_colors)] for i in range(8)]
    else:
        ring_cols = [ambient] * 8

    glow = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([fan_cx - fan_r, fan_cy - fan_r, fan_cx + fan_r, fan_cy + fan_r], fill=(*ambient, 65))
    for i in range(8):
        ang = math.radians(i * 45)
        lx = fan_cx + math.cos(ang) * led_ring_r
        ly = fan_cy + math.sin(ang) * led_ring_r
        gd.ellipse([lx - 15, ly - 15, lx + 15, ly + 15], fill=(*ring_cols[i], 235))
    glow = glow.filter(ImageFilter.GaussianBlur(13))
    base = Image.alpha_composite(base, glow)

    draw = ImageDraw.Draw(base)
    # Chunky tower feet
    draw.rounded_rectangle([tx + 18, ty + th - 14, tx + 68, ty + th + 6], radius=4, fill=(16, 18, 22, 255))
    draw.rounded_rectangle([tx + tw - 68, ty + th - 14, tx + tw - 18, ty + th + 6], radius=4, fill=(16, 18, 22, 255))

    # Main armored chassis
    draw.rounded_rectangle([tx, ty, tx + tw, ty + th - 8], radius=14, fill=(24, 26, 32, 255), outline=(58, 63, 76, 255), width=3)
    # Chamfered top front I/O panel (no RGB strip)
    draw.polygon(
        [(tx + 16, ty), (tx + tw - 16, ty), (tx + tw - 4, ty + 38), (tx + 4, ty + 38)],
        fill=(30, 33, 41, 255),
        outline=(64, 70, 84, 255),
    )
    # Front I/O ports: 2x USB 3.0 (blue), 2x USB 2.0, audio jacks
    io_y = ty + 18
    for ux in (tx + 38, tx + 60):
        draw.rectangle([ux, io_y, ux + 14, io_y + 8], fill=(14, 16, 22, 255), outline=(66, 128, 210, 255), width=1)
    for ux in (tx + 84, tx + 106):
        draw.rectangle([ux, io_y, ux + 14, io_y + 8], fill=(14, 16, 22, 255), outline=(72, 78, 92, 255), width=1)
    for ax in (tx + 136, tx + 150):
        draw.ellipse([ax, io_y, ax + 8, io_y + 8], fill=(12, 14, 18, 255), outline=(80, 86, 100, 255), width=1)
    # Static plain red status LEDs: Power (always on) + HDD activity (flickers in animations)
    draw.ellipse([tx + tw - 62, io_y, tx + tw - 54, io_y + 8], fill=(220, 32, 32, 255))
    hdd_col = (220, 32, 32, 255) if hdd_active else (70, 22, 22, 255)
    draw.ellipse([tx + tw - 46, io_y, tx + tw - 38, io_y + 8], fill=hdd_col)
    # Power button silhouette
    draw.ellipse([tx + tw - 30, io_y - 3, tx + tw - 16, io_y + 11], fill=(20, 22, 28, 255), outline=(92, 98, 112, 255), width=1)

    # Armored side ribs
    for rx in (tx + 12, tx + tw - 20):
        draw.rounded_rectangle([rx, ty + 48, rx + 8, ty + th - 28], radius=3, fill=(38, 42, 52, 255))

    # Proportionally accurate 5.25" bays: 226px wide x 64px tall (~3.53:1, real 146mm x 41.3mm)
    bay_x0, bay_x1 = tx + 32, tx + tw - 32
    bay_mid = (bay_x0 + bay_x1) // 2
    bay_y = ty + 52
    bay_h = 64
    gap = 6

    # Bay 1: 5.25" DVD optical drive
    y0 = bay_y
    draw.rounded_rectangle([bay_x0, y0, bay_x1, y0 + bay_h], radius=4, fill=(20, 22, 28, 255), outline=(62, 68, 82, 255), width=2)
    draw.rounded_rectangle([bay_x0 + 12, y0 + 14, bay_x1 - 12, y0 + 36], radius=2, fill=(14, 16, 20, 255), outline=(50, 56, 68, 255), width=1)
    draw.ellipse([bay_x0 + 20, y0 + 46, bay_x0 + 25, y0 + 51], fill=(10, 12, 16, 255), outline=(72, 78, 92, 255), width=1)  # pinhole eject
    draw.rectangle([bay_x0 + 38, y0 + 46, bay_x0 + 52, y0 + 52], fill=(42, 168, 74, 255))  # green activity LED
    draw.rounded_rectangle([bay_x1 - 52, y0 + 44, bay_x1 - 14, y0 + 54], radius=2, fill=(46, 52, 66, 255), outline=(66, 72, 88, 255), width=1)  # eject button

    # Bay 2: 5.25" floppy diskette drive (full-width slot + central notch + rotary latch)
    y1 = bay_y + (bay_h + gap)
    draw.rounded_rectangle([bay_x0, y1, bay_x1, y1 + bay_h], radius=4, fill=(22, 24, 30, 255), outline=(62, 68, 82, 255), width=2)
    draw.rectangle([bay_x0 + 14, y1 + 26, bay_x1 - 14, y1 + 33], fill=(8, 10, 14, 255))  # wide 5.25" slot
    draw.rounded_rectangle([bay_mid - 20, y1 + 14, bay_mid + 20, y1 + 46], radius=2, fill=(14, 16, 22, 255), outline=(48, 54, 66, 255), width=1)  # central recess
    draw.rounded_rectangle([bay_mid - 26, y1 + 25, bay_mid + 26, y1 + 35], radius=2, fill=(60, 66, 80, 255), outline=(82, 88, 104, 255), width=1)  # turn latch
    draw.rectangle([bay_x0 + 20, y1 + 46, bay_x0 + 34, y1 + 52], fill=(205, 148, 32, 255))  # amber activity LED

    # Bay 3: 3.5" floppy diskette drive inside a 5.25" adapter bezel (~158px x 40px, ~3.95:1)
    y2 = bay_y + 2 * (bay_h + gap)
    draw.rounded_rectangle([bay_x0, y2, bay_x1, y2 + bay_h], radius=4, fill=(17, 19, 24, 255), outline=(52, 58, 70, 255), width=2)
    f35_w, f35_h = 158, 40
    f35_x0 = bay_mid - f35_w // 2
    f35_y0 = y2 + (bay_h - f35_h) // 2
    draw.rounded_rectangle([f35_x0, f35_y0, f35_x0 + f35_w, f35_y0 + f35_h], radius=3, fill=(24, 27, 34, 255), outline=(66, 72, 86, 255), width=1)
    draw.rectangle([f35_x0 + 12, f35_y0 + 11, f35_x0 + f35_w - 12, f35_y0 + 17], fill=(8, 10, 14, 255))  # narrow 3.5" slot
    draw.rectangle([bay_mid - 16, f35_y0 + 17, bay_mid + 16, f35_y0 + 23], fill=(12, 14, 18, 255))  # shutter notch
    draw.rectangle([f35_x0 + 16, f35_y0 + 27, f35_x0 + 26, f35_y0 + 32], fill=(42, 168, 74, 255))  # green LED
    draw.rounded_rectangle([f35_x0 + f35_w - 38, f35_y0 + 25, f35_x0 + f35_w - 14, f35_y0 + 34], radius=1, fill=(60, 66, 80, 255))  # eject button

    # Bay 4: Mesh blank cover
    y3 = bay_y + 3 * (bay_h + gap)
    draw.rounded_rectangle([bay_x0, y3, bay_x1, y3 + bay_h], radius=4, fill=(16, 18, 23, 255), outline=(46, 52, 64, 255), width=2)
    for mx in range(bay_x0 + 10, bay_x1 - 6, 12):
        draw.line([(mx, y3 + 8), (mx, y3 + bay_h - 8)], fill=(28, 32, 40, 255), width=1)
    for my in range(y3 + 12, y3 + bay_h - 6, 12):
        draw.line([(bay_x0 + 8, my), (bay_x1 - 8, my)], fill=(28, 32, 40, 255), width=1)

    # Recessed lower intake grille housing the giant 230mm animated fan
    grille_top = bay_y + 4 * (bay_h + gap) + 12
    draw.rounded_rectangle([tx + 26, grille_top, tx + tw - 26, ty + th - 26], radius=12, fill=(14, 16, 20, 255), outline=(46, 52, 66, 255), width=2)

    # Fan outer shroud ring
    draw.ellipse([fan_cx - fan_r, fan_cy - fan_r, fan_cx + fan_r, fan_cy + fan_r], fill=(16, 18, 24, 255), outline=(52, 58, 72, 255), width=3)

    # 9 rotating translucent fan blades, each tinted by its nearest hub LED
    blade_layer = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(blade_layer)
    for b in range(9):
        deg = (fan_angle_deg + b * 40) % 360.0
        nearest_led = int(((deg + 22.5) % 360.0) // 45.0) % 8
        b_rgb = ring_cols[nearest_led]
        blade_col = (*blend_rgb((24, 28, 36), b_rgb, 0.58), 215)
        a0 = math.radians(deg)
        a1 = a0 + math.radians(24)
        a2 = a0 + math.radians(34)
        pts = [
            (fan_cx + math.cos(a0) * hub_r, fan_cy + math.sin(a0) * hub_r),
            (fan_cx + math.cos(a1) * (fan_r - 5), fan_cy + math.sin(a1) * (fan_r - 5)),
            (fan_cx + math.cos(a2) * (fan_r - 7), fan_cy + math.sin(a2) * (fan_r - 7)),
            (fan_cx + math.cos(a0 + math.radians(16)) * (hub_r + 2), fan_cy + math.sin(a0 + math.radians(16)) * (hub_r + 2)),
        ]
        bd.polygon(pts, fill=blade_col)
    base = Image.alpha_composite(base, blade_layer)
    draw = ImageDraw.Draw(base)

    # Fan centre hub ring
    draw.ellipse([fan_cx - hub_r, fan_cy - hub_r, fan_cx + hub_r, fan_cy + hub_r], fill=(22, 24, 30, 255), outline=(72, 78, 94, 255), width=3)

    # 8 discrete LEDs seated snugly on the outer edge of the innermost hub ring
    for i in range(8):
        ang = math.radians(i * 45)
        lx = fan_cx + math.cos(ang) * led_ring_r
        ly = fan_cy + math.sin(ang) * led_ring_r
        c = ring_cols[i]
        draw.ellipse([lx - 4, ly - 4, lx + 4, ly + 4], fill=(*blend_rgb(c, (255, 255, 255), 0.45), 255), outline=(*c, 255), width=2)

    # Subtle horizontal mesh slats across the fan grille
    for gy in range(grille_top + 10, ty + th - 30, 12):
        draw.line([(tx + 32, gy), (tx + tw - 32, gy)], fill=(18, 20, 26, 165), width=2)

    return base


def draw_desktop_scene(
    game_img: Optional[Image.Image],
    kb_colors: List[RGB],
    mat_colors: List[RGB],
    mouse_colors: List[RGB],
    fan_colors: Optional[List[RGB]] = None,
    label: str = "",
    monitor_glow: bool = False,
    fan_angle_deg: float = 0.0,
    hdd_active: bool = True,
) -> Image.Image:
    base = Image.new("RGBA", (CANVAS_W, CANVAS_H), (12, 14, 19, 255))
    bg_draw = ImageDraw.Draw(base)

    desk_y = 636
    bg_draw.rectangle([0, desk_y, CANVAS_W, CANVAS_H], fill=(18, 20, 27, 255))
    bg_draw.line([(0, desk_y), (CANVAS_W, desk_y)], fill=(40, 46, 60, 255), width=2)

    all_colors = kb_colors + mat_colors + mouse_colors
    ambient = avg_rgb(all_colors)

    if monitor_glow:
        glow = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.rounded_rectangle([220, 40, 1340, 620], radius=120, fill=(*ambient, 85))
        glow = glow.filter(ImageFilter.GaussianBlur(70))
        base = Image.alpha_composite(base, glow)

    mon_x, mon_y, mon_w, mon_h = 260, 48, 960, 540
    draw = ImageDraw.Draw(base)
    draw.polygon([(700, 594), (780, 594), (796, 658), (684, 658)], fill=(30, 34, 44, 255))
    draw.rounded_rectangle([610, 652, 870, 666], radius=6, fill=(36, 40, 52, 255))
    draw.rounded_rectangle(
        [mon_x - 14, mon_y - 14, mon_x + mon_w + 14, mon_y + mon_h + 14],
        radius=16,
        fill=(22, 25, 33, 255),
        outline=(55, 62, 78, 255),
        width=2,
    )
    if game_img is not None:
        resized = game_img.convert("RGB").resize((mon_w, mon_h), Image.Resampling.LANCZOS)
        base.paste(resized, (mon_x, mon_y))
    else:
        draw.rectangle([mon_x, mon_y, mon_x + mon_w, mon_y + mon_h], fill=(24, 28, 38, 255))

    # Use the dedicated 8-LED Virtual Case Fan device (device 3) when present,
    # falling back to mousemat LEDs (never keyboard status-bar keys like XP).
    fan_src = fan_colors if fan_colors else mat_colors
    base = draw_desktop_tower(base, tx=1480, ty=106, tw=290, th=632, ambient=ambient, fan_colors=fan_src, fan_angle_deg=fan_angle_deg, hdd_active=hdd_active)

    mat_x, mat_y, mat_w, mat_h = 150, 676, 1240, 342
    base = draw_rounded_rgb_mousemat(base, mat_x, mat_y, mat_w, mat_h, radius=42, mat_colors=mat_colors, ambient=ambient)
    base = draw_keyboard(base, kb_x=mat_x + 56, kb_y=mat_y + 56, unit=36, kb_colors=kb_colors)
    base = draw_mouse(base, mx=mat_x + 995, my=mat_y + 82, mw=124, mh=176, mouse_colors=mouse_colors, ambient=ambient)

    if label:
        draw = ImageDraw.Draw(base)
        lfont = load_font(22)
        bbox = draw.textbbox((0, 0), label, font=lfont)
        tw = bbox[2] - bbox[0]
        draw.text(((CANVAS_W - tw) // 2, 1036), label, fill=(205, 213, 228, 255), font=lfont)

    return base


def draw_laptop_scene(
    game_img: Optional[Image.Image],
    kb_colors: List[RGB],
    mat_colors: List[RGB],
    mouse_colors: List[RGB],
    label: str = "",
    monitor_glow: bool = False,
) -> Image.Image:
    """Silver/platinum 3:2 laptop with matching top & bottom
    halves (identical width, height, and aspect ratio), compact laptop keyboard,
    trackpad, and mouse set off to the right."""
    base = Image.new("RGBA", (CANVAS_W, CANVAS_H), (12, 14, 19, 255))
    bg_draw = ImageDraw.Draw(base)

    desk_y = 514
    bg_draw.rectangle([0, desk_y, CANVAS_W, CANVAS_H], fill=(18, 20, 27, 255))
    bg_draw.line([(0, desk_y), (CANVAS_W, desk_y)], fill=(40, 46, 60, 255), width=2)

    all_colors = kb_colors + mat_colors + mouse_colors
    ambient = avg_rgb(all_colors)

    plat_main = (182, 186, 194)
    plat_edge = (128, 134, 144)
    plat_hinge = (104, 110, 120)

    # Identical top & bottom halves: 720 x 465 (3:2 laptop proportion)
    half_x = 390
    half_w = 720
    half_h = 465
    top_y = 36
    hinge_y0, hinge_y1 = top_y + half_h + 2, top_y + half_h + 18
    bot_y = hinge_y1 + 2

    if monitor_glow:
        glow = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.rounded_rectangle([half_x - 60, top_y - 20, half_x + half_w + 60, top_y + half_h + 20], radius=100, fill=(*ambient, 80))
        glow = glow.filter(ImageFilter.GaussianBlur(70))
        base = Image.alpha_composite(base, glow)

    # Rounded compact mousemat area off to the right for the mouse
    rmat_x, rmat_y, rmat_w, rmat_h = 1280, bot_y + 42, 375, 380
    base = draw_rounded_rgb_mousemat(base, rmat_x, rmat_y, rmat_w, rmat_h, radius=42, mat_colors=mat_colors, ambient=ambient)
    base = draw_mouse(base, mx=rmat_x + 125, my=rmat_y + 102, mw=124, mh=176, mouse_colors=mouse_colors, ambient=ambient)

    draw = ImageDraw.Draw(base)

    # Top half: platinum lid + dark glass bezel + screen
    draw.rounded_rectangle([half_x, top_y, half_x + half_w, top_y + half_h], radius=22, fill=(*plat_main, 255), outline=(*plat_edge, 255), width=3)
    scr_pad = 16
    draw.rounded_rectangle(
        [half_x + scr_pad, top_y + scr_pad, half_x + half_w - scr_pad, top_y + half_h - scr_pad],
        radius=12,
        fill=(14, 16, 20, 255),
    )
    in_x, in_y = half_x + scr_pad + 10, top_y + scr_pad + 14
    in_w, in_h = half_w - 2 * (scr_pad + 10), half_h - 2 * (scr_pad + 14)
    if game_img is not None:
        resized = game_img.convert("RGB").resize((in_w, in_h), Image.Resampling.LANCZOS)
        base.paste(resized, (in_x, in_y))
    else:
        draw.rectangle([in_x, in_y, in_x + in_w, in_y + in_h], fill=(24, 28, 38, 255))

    # Ribbed laptop hinge
    draw = ImageDraw.Draw(base)
    hinge_x0, hinge_x1 = half_x + 68, half_x + half_w - 68
    draw.rounded_rectangle([hinge_x0, hinge_y0, hinge_x1, hinge_y1], radius=6, fill=(*plat_hinge, 255), outline=(76, 82, 92, 255), width=2)
    for hx in range(hinge_x0 + 36, hinge_x1 - 24, 56):
        draw.line([(hx, hinge_y0 + 2), (hx, hinge_y1 - 2)], fill=(70, 75, 85, 255), width=2)

    # Bottom half: identical dimensions & corner radius to top half
    draw.rounded_rectangle([half_x, bot_y, half_x + half_w, bot_y + half_h], radius=22, fill=(*plat_main, 255), outline=(*plat_edge, 255), width=3)

    # Recessed compact keyboard well
    unit = 40.0
    kb_px_w = int(LAPTOP_KB_W_UNITS * unit)
    kb_px_h = int(LAPTOP_KB_H_UNITS * unit)
    kb_x = half_x + (half_w - kb_px_w) // 2
    kb_y = bot_y + 42
    draw.rounded_rectangle([kb_x - 10, kb_y - 10, kb_x + kb_px_w + 10, kb_y + kb_px_h + 10], radius=10, fill=(140, 145, 156, 255), outline=(112, 118, 128, 255), width=2)

    base = draw_keyboard(
        base,
        kb_x=kb_x,
        kb_y=kb_y,
        unit=unit,
        kb_colors=kb_colors,
        layout_spec=LAPTOP_KEY_LAYOUT,
        key_base=(34, 37, 44),
        show_bezel=False,
    )

    # Centered glass precision trackpad
    draw = ImageDraw.Draw(base)
    tp_w, tp_h = 260, 144
    tp_x = half_x + (half_w - tp_w) // 2
    tp_y = bot_y + half_h - tp_h - 28
    draw.rounded_rectangle(
        [tp_x, tp_y, tp_x + tp_w, tp_y + tp_h],
        radius=12,
        fill=(158, 163, 172, 255),
        outline=(118, 124, 134, 255),
        width=2,
    )

    if label:
        lfont = load_font(22)
        bbox = draw.textbbox((0, 0), label, font=lfont)
        tw = bbox[2] - bbox[0]
        draw.text(((CANVAS_W - tw) // 2, 1026), label, fill=(205, 213, 228, 255), font=lfont)

    return base


def draw_desk_frame(
    game_img: Optional[Image.Image],
    kb_colors: List[RGB],
    mat_colors: List[RGB],
    mouse_colors: List[RGB],
    fan_colors: Optional[List[RGB]] = None,
    label: str = "",
    monitor_glow: bool = False,
    layout: str = "desktop",
    fan_angle_deg: float = 0.0,
    hdd_active: bool = True,
    out_width: Optional[int] = None,
) -> Image.Image:
    if layout == "laptop":
        base = draw_laptop_scene(game_img, kb_colors, mat_colors, mouse_colors, label=label, monitor_glow=monitor_glow)
    else:
        base = draw_desktop_scene(
            game_img, kb_colors, mat_colors, mouse_colors,
            fan_colors=fan_colors, label=label, monitor_glow=monitor_glow,
            fan_angle_deg=fan_angle_deg, hdd_active=hdd_active,
        )

    out = base.convert("RGB")
    if out_width:
        h = int(CANVAS_H * (out_width / CANVAS_W))
        if out.size != (out_width, h):
            out = out.resize((out_width, h), Image.Resampling.LANCZOS)
    elif OUTPUT_SCALE != 1:
        out = out.resize((CANVAS_W * OUTPUT_SCALE, CANVAS_H * OUTPUT_SCALE), Image.Resampling.LANCZOS)
    return out


def load_rgb_timeline(jsonl_path: str) -> Tuple[List[int], Dict[int, List[Tuple[int, List[RGB]]]]]:
    per_dev: Dict[int, List[Tuple[int, List[RGB]]]] = {0: [], 1: [], 2: [], 3: []}
    all_ts: List[int] = []
    if not jsonl_path or not os.path.exists(jsonl_path):
        return all_ts, per_dev
    with open(jsonl_path, encoding="utf-8") as fp:
        for line in fp:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            ts = int(row["ts_ms"])
            dev = int(row["device"])
            leds = [tuple(c[:3]) for c in row["leds"]]
            per_dev.setdefault(dev, []).append((ts, leds))
            all_ts.append(ts)
    for dev in per_dev:
        per_dev[dev].sort(key=lambda x: x[0])
    return sorted(all_ts), per_dev


def sample_device(timeline: List[Tuple[int, List[RGB]]], ts_ms: int) -> List[RGB]:
    if not timeline:
        return []
    keys = [t for t, _ in timeline]
    idx = bisect.bisect_right(keys, ts_ms) - 1
    if idx < 0:
        return timeline[0][1]
    return timeline[idx][1]


def save_image_auto(img: Image.Image, out_path: str) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    ext = os.path.splitext(out_path)[1].lower()
    if ext in (".jpg", ".jpeg"):
        for q in (90, 84, 78, 72):
            img.save(out_path, "JPEG", quality=q, optimize=True)
            if os.path.getsize(out_path) <= 1048576:
                return
    else:
        img.save(out_path)


def _render_frame_worker(task):
    gpath, kb, mat, mouse, fan, label, monitor_glow, layout, fan_angle, hdd_active, width = task
    gimg = Image.open(gpath) if gpath and os.path.exists(gpath) else None
    return draw_desk_frame(
        gimg, kb, mat, mouse, fan_colors=fan,
        label=label, monitor_glow=monitor_glow, layout=layout,
        fan_angle_deg=fan_angle, hdd_active=hdd_active, out_width=width,
    )


def cmd_still(args) -> None:
    game_img = Image.open(args.game) if args.game and os.path.exists(args.game) else None
    all_ts, per_dev = load_rgb_timeline(args.rgb)
    ts = args.ts_ms if args.ts_ms is not None else (all_ts[-1] if all_ts else 0)
    kb = sample_device(per_dev.get(0, []), ts)
    mat = sample_device(per_dev.get(1, []), ts)
    mouse = sample_device(per_dev.get(2, []), ts)
    fan = sample_device(per_dev.get(3, []), ts)
    frame = draw_desk_frame(
        game_img, kb, mat, mouse, fan_colors=fan,
        label=args.label, monitor_glow=args.monitor_glow, layout=args.layout,
        fan_angle_deg=args.fan_angle,
    )
    save_image_auto(frame, args.out)
    print(f"Saved {args.out} ({frame.size[0]}x{frame.size[1]}, {os.path.getsize(args.out) // 1024} KB)")


def cmd_animate(args) -> None:
    manifest_path = os.path.join(args.scenario, "frames.jsonl")
    rgb_path = os.path.join(args.scenario, "rgb_frames.jsonl")
    _, per_dev = load_rgb_timeline(rgb_path)
    entries = []
    with open(manifest_path, encoding="utf-8") as fp:
        for line in fp:
            line = line.strip()
            if line:
                entries.append(json.loads(line))
    if not entries:
        raise RuntimeError(f"No frames found in {manifest_path}")

    rng = random.Random(42)
    ts0 = int(entries[0]["ts_ms"])
    tasks = []
    for i, entry in enumerate(entries):
        gpath = os.path.join(args.scenario, entry["file"])
        ts = int(entry["ts_ms"])
        kb = sample_device(per_dev.get(0, []), ts)
        mat = sample_device(per_dev.get(1, []), ts)
        mouse = sample_device(per_dev.get(2, []), ts)
        fan = sample_device(per_dev.get(3, []), ts)
        elapsed_s = max(0.0, (ts - ts0) / 1000.0)
        fan_angle = (elapsed_s * 144.0) % 360.0
        hdd_active = rng.random() < 0.45
        tasks.append((
            gpath, kb, mat, mouse, fan,
            args.label or entry.get("label", ""),
            args.monitor_glow, args.layout, fan_angle, hdd_active, args.gif_width or None,
        ))

    workers = min(len(tasks), max(1, os.cpu_count() or 4))
    if workers > 1:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            rendered = list(pool.map(_render_frame_worker, tasks))
    else:
        rendered = [_render_frame_worker(t) for t in tasks]

    if args.fps and args.fps > 0:
        durations = [max(40, int(1000 / args.fps))] * len(rendered)
    else:
        ts_list = [int(e["ts_ms"]) for e in entries]
        if len(ts_list) >= 2:
            raw_deltas = [max(40, min(1500, ts_list[i + 1] - ts_list[i])) for i in range(len(ts_list) - 1)]
            med = int(sorted(raw_deltas)[len(raw_deltas) // 2])
            durations = raw_deltas + [med]
        else:
            durations = [200] * len(rendered)
    total_s = sum(durations) / 1000.0
    eff_fps = len(rendered) / max(0.1, total_s)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    ext = os.path.splitext(args.out)[1].lower()

    def _save_webp_fit(frames_in: List[Image.Image], path: str) -> None:
        max_bytes = int(args.max_mb * 1024 * 1024) if args.max_mb and args.max_mb > 0 else 0
        cur_frames = frames_in
        for q in (86, 76, 66, 56, 46):
            cur_frames[0].save(
                path,
                format="WEBP",
                save_all=True,
                append_images=cur_frames[1:],
                duration=durations,
                loop=0,
                quality=q,
                method=4,
            )
            sz = os.path.getsize(path)
            if not max_bytes or sz <= max_bytes:
                print(f"Saved WebP {path} ({len(cur_frames)} frames, {total_s:.1f}s @ {eff_fps:.1f}fps, q={q}, {sz // 1024} KB)")
                return
        # Still over budget: downscale to 960x540
        small = [fr.resize((960, 540), Image.Resampling.LANCZOS) for fr in frames_in]
        for q in (78, 68, 58, 48):
            small[0].save(
                path,
                format="WEBP",
                save_all=True,
                append_images=small[1:],
                duration=durations,
                loop=0,
                quality=q,
                method=4,
            )
            sz = os.path.getsize(path)
            if not max_bytes or sz <= max_bytes:
                print(f"Saved WebP {path} ({len(small)} frames, 960x540, {total_s:.1f}s @ {eff_fps:.1f}fps, q={q}, {sz // 1024} KB)")
                return
        print(f"Saved WebP {path} ({len(small)} frames, 960x540, {total_s:.1f}s @ {eff_fps:.1f}fps, {os.path.getsize(path) // 1024} KB)")

    if ext == ".webp":
        _save_webp_fit(rendered, args.out)
    else:
        max_bytes = int(args.max_mb * 1024 * 1024) if args.max_mb and args.max_mb > 0 else 0
        # Try native width first, then step down resolution + frame decimation if needed to stay under max_bytes
        attempts = [
            (rendered, durations, rendered[0].size[0]),
            ([fr.resize((960, 540), Image.Resampling.LANCZOS) for fr in rendered], durations, 960),
            ([fr.resize((800, 450), Image.Resampling.LANCZOS) for fr in rendered], durations, 800),
            ([fr.resize((640, 360), Image.Resampling.LANCZOS) for fr in rendered], durations, 640),
        ]
        for cand_frames, cand_durs, w_tag in attempts:
            palette_src = cand_frames[len(cand_frames) // 2].quantize(colors=256, method=Image.Quantize.MEDIANCUT)
            quantized = [fr.quantize(palette=palette_src, dither=Image.Dither.NONE) for fr in cand_frames]
            quantized[0].save(
                args.out,
                save_all=True,
                append_images=quantized[1:],
                duration=cand_durs,
                loop=0,
                optimize=True,
            )
            sz = os.path.getsize(args.out)
            if not max_bytes or sz <= max_bytes:
                print(f"Saved GIF {args.out} ({len(cand_frames)} frames, {w_tag}px, {sum(cand_durs)/1000:.1f}s @ {eff_fps:.1f}fps, {sz // 1024} KB)")
                break
        else:
            print(f"Saved GIF {args.out} ({len(rendered)} frames, {os.path.getsize(args.out) // 1024} KB)")

    if args.webp and ext != ".webp":
        os.makedirs(os.path.dirname(os.path.abspath(args.webp)), exist_ok=True)
        _save_webp_fit(rendered, args.webp)

    if args.mp4 and shutil.which("ffmpeg"):
        os.makedirs(os.path.dirname(os.path.abspath(args.mp4)), exist_ok=True)
        tmp_dir = os.path.join(args.scenario, f"_mp4_frames_{args.layout}")
        os.makedirs(tmp_dir, exist_ok=True)
        for i, fr in enumerate(rendered):
            fr.save(os.path.join(tmp_dir, f"{i:04d}.png"))
        subprocess.run(
            [
                "ffmpeg", "-y", "-framerate", f"{eff_fps:.3f}",
                "-i", os.path.join(tmp_dir, "%04d.png"),
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                args.mp4,
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        shutil.rmtree(tmp_dir, ignore_errors=True)
        print(f"Saved MP4 {args.mp4} ({os.path.getsize(args.mp4) // 1024} KB)")


def main():
    p = argparse.ArgumentParser(description="Render virtual RGB desk/laptop showcase stills, GIFs, and MP4s")
    sub = p.add_subparsers(dest="cmd", required=True)

    ps = sub.add_parser("still")
    ps.add_argument("--game", default="", help="Path to Minecraft/Horizon screenshot PNG")
    ps.add_argument("--rgb", default="", help="Path to rgb_frames.jsonl")
    ps.add_argument("--ts-ms", type=int, default=None, help="Timestamp to sample (default: latest)")
    ps.add_argument("--layout", choices=["desktop", "laptop"], default="desktop")
    ps.add_argument("--fan-angle", type=float, default=0.0, help="Initial fan blade angle in degrees (desktop layout)")
    ps.add_argument("--label", default="")
    ps.add_argument("--monitor-glow", action="store_true", help="Add ambient wall glow behind the monitor")
    ps.add_argument("--out", required=True)
    ps.set_defaults(func=cmd_still)

    pa = sub.add_parser("animate")
    pa.add_argument("--scenario", required=True, help="Scenario folder with frames.jsonl + rgb_frames.jsonl")
    pa.add_argument("--layout", choices=["desktop", "laptop"], default="desktop")
    pa.add_argument("--fps", type=float, default=0, help="Fixed playback FPS (0 = use real recorded frame timestamps)")
    pa.add_argument("--gif-width", type=int, default=1280)
    pa.add_argument("--max-mb", type=float, default=4.8, help="Max WebP size in MiB (0 = unlimited; default 4.8 for Modrinth's 5 MiB limit)")
    pa.add_argument("--label", default="")
    pa.add_argument("--monitor-glow", action="store_true", help="Add ambient wall glow behind the monitor")
    pa.add_argument("--out", required=True, help="Output .webp or .gif path")
    pa.add_argument("--webp", default="", help="Optional additional animated .webp output path")
    pa.add_argument("--mp4", default="", help="Optional output .mp4 path (requires ffmpeg)")
    pa.set_defaults(func=cmd_animate)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
