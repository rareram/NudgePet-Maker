#!/usr/bin/env python3
"""Layered 2D puppet compositor for NudgeLine (.nudgepet v1).

Composes pet parts (from a folder or a 3x2 parts sheet) into a seamless
160x232 animation loop with:
  - Locked upper-left gripping paw at (0, 62) so hide pivots never drift
  - Behind-body tail root overlap + species presets (feline, canine, tailless)
  - Optional corner-seeded solid background removal + edge defringing (--remove-bg)
  - Optional self-check preview sheet with 4 keyframes + 1x (40x58) light/dark view
  - Exact headTrack4x metadata generated automatically from the head transform

Requires Pillow and NumPy (run directly if installed, or via:
  uv run --with pillow --with numpy scripts/compose_pet.py ...).
"""

from __future__ import annotations

import argparse
from collections import deque
import json
import math
import pathlib
import sys
from typing import Any

try:
    import numpy as np
    from PIL import Image, ImageDraw
except ImportError as exc:
    raise SystemExit(
        "ERROR: compose_pet.py requires Pillow and NumPy.\n"
        "Install with `pip3 install pillow numpy` or run with:\n"
        "  uv run --with pillow --with numpy scripts/compose_pet.py ..."
    ) from exc

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import pack_nudgepet  # noqa: E402

CANVAS_W = 160
CANVAS_H = 232
DEFAULT_Z_ORDER = [
    "tail",
    "hind_leg_l",
    "hind_leg_r",
    "body",
    "grip_paw",
    "free_paw",
    "head",
]
SHEET_DEFAULT_SLOTS = [
    ["head", "body", "grip_paw"],
    ["free_paw", "tail", ""],
]

DEFAULT_RIG: dict[str, Any] = {
    "motion": "canine",
    "frames": 16,
    "fps": 12.0,
    "zOrder": DEFAULT_Z_ORDER,
    "parts": {
        "tail": {
            "pos": [50.0, 166.0],
            "anchor": [0.85, 0.85],
            "targetWidth": 52,
            "waveAxis": "y",
            "rootSide": "right",
        },
        "hind_leg_l": {
            "pos": [62.0, 188.0],
            "anchor": [0.5, 0.15],
            "targetWidth": 28,
        },
        "hind_leg_r": {
            "pos": [94.0, 188.0],
            "anchor": [0.5, 0.15],
            "targetWidth": 28,
        },
        "body": {
            "pos": [76.0, 138.0],
            "anchor": [0.5, 0.35],
            "targetWidth": 96,
        },
        "grip_paw": {
            "pos": [0.0, 62.0],
            "anchor": [0.0, 0.5],
            "targetWidth": 42,
        },
        "free_paw": {
            "pos": [108.0, 118.0],
            "anchor": [0.2, 0.2],
            "targetWidth": 34,
        },
        "head": {
            "pos": [84.0, 74.0],
            "anchor": [0.5, 0.85],
            "targetWidth": 96,
        },
    },
    "animation": {
        "headDx": 2.0,
        "headDy": 2.5,
        "headDeg": 3.5,
        "breathScale": 0.025,
        "tailAmpPx": 10.0,
        "tailWagDeg": 14.0,
        "freePawDeg": 3.0,
        "kickDeg": 9.0,
    },
}


def deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    merged = json.loads(json.dumps(base))
    for k, v in override.items():
        if isinstance(v, dict) and isinstance(merged.get(k), dict):
            merged[k] = deep_merge(merged[k], v)
        else:
            merged[k] = v
    return merged


def remove_solid_bg(img: Image.Image, tolerance: float = 36.0) -> Image.Image:
    """Remove exterior solid background via corner-seeded flood-fill + edge defringing."""
    arr = np.asarray(img.convert("RGBA"), dtype=np.float32)
    h, w, _ = arr.shape
    if h < 2 or w < 2:
        return img.convert("RGBA")

    # Skip if corners are already transparent.
    corners = np.array([arr[0, 0], arr[0, w - 1], arr[h - 1, 0], arr[h - 1, w - 1]])
    if np.all(corners[:, 3] < 10.0):
        return img.convert("RGBA")

    opaque_corners = corners[corners[:, 3] >= 10.0][:, :3]
    bg_rgb = np.median(opaque_corners, axis=0)

    rgb = arr[..., :3]
    dist = np.linalg.norm(rgb - bg_rgb[None, None, :], axis=-1)
    candidate = (dist <= tolerance) | (arr[..., 3] < 10.0)

    bg_mask = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()
    for y in range(h):
        for x in (0, w - 1):
            if candidate[y, x] and not bg_mask[y, x]:
                bg_mask[y, x] = True
                q.append((y, x))
    for x in range(w):
        for y in (0, h - 1):
            if candidate[y, x] and not bg_mask[y, x]:
                bg_mask[y, x] = True
                q.append((y, x))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not bg_mask[ny, nx] and candidate[ny, nx]:
                bg_mask[ny, nx] = True
                q.append((ny, nx))

    out = arr.copy()
    out[bg_mask, 3] = 0.0

    # Soft feather & color decontamination on 1px boundary touching removed background.
    padded = np.pad(bg_mask, 1, mode="constant", constant_values=False)
    touches_bg = (
        padded[:-2, 1:-1] | padded[2:, 1:-1] | padded[1:-1, :-2] | padded[1:-1, 2:]
    ) & (~bg_mask)
    soft_band = touches_bg & (dist < tolerance * 1.8)
    if np.any(soft_band):
        t = np.clip((dist[soft_band] - tolerance) / max(1.0, tolerance * 0.8), 0.0, 1.0)
        new_a = (out[soft_band, 3] / 255.0) * t
        safe_a = np.maximum(new_a, 0.05)[:, None]
        # Decontaminate background bleed: rgb_clean = (rgb - (1 - a) * bg) / a
        defringed = (out[soft_band, :3] - (1.0 - new_a[:, None]) * bg_rgb[None, :]) / safe_a
        out[soft_band, :3] = np.clip(defringed, 0.0, 255.0)
        out[soft_band, 3] = np.clip(new_a * 255.0, 0.0, 255.0)

    return Image.fromarray(np.round(out).astype(np.uint8), mode="RGBA")


def trim_alpha(img: Image.Image, pad: int = 1) -> Image.Image:
    rgba = img.convert("RGBA")
    bbox = rgba.getbbox()
    if bbox is None:
        return rgba
    x0 = max(0, bbox[0] - pad)
    y0 = max(0, bbox[1] - pad)
    x1 = min(rgba.width, bbox[2] + pad)
    y1 = min(rgba.height, bbox[3] + pad)
    return rgba.crop((x0, y0, x1, y1))


def to_premul(img: Image.Image) -> np.ndarray:
    arr = np.asarray(img.convert("RGBA"), dtype=np.float32) / 255.0
    out = arr.copy()
    out[..., :3] *= out[..., 3:4]
    return out


def from_premul(arr: np.ndarray) -> Image.Image:
    alpha = np.clip(arr[..., 3:4], 0.0, 1.0)
    rgb = np.zeros_like(arr[..., :3])
    mask = alpha[..., 0] > 1e-5
    rgb[mask] = np.clip(arr[..., :3][mask] / alpha[mask], 0.0, 1.0)
    out = np.concatenate([rgb, alpha], axis=-1)
    return Image.fromarray(np.round(out * 255.0).astype(np.uint8), mode="RGBA")


def resize_premul(img: Image.Image, new_w: int, new_h: int) -> Image.Image:
    new_w = max(1, int(round(new_w)))
    new_h = max(1, int(round(new_h)))
    if img.width == new_w and img.height == new_h:
        return img.convert("RGBA")
    pm = to_premul(img)
    channels = [
        Image.fromarray(np.clip(np.round(pm[..., c] * 255.0), 0, 255).astype(np.uint8), mode="L").resize(
            (new_w, new_h), Image.Resampling.LANCZOS
        )
        for c in range(4)
    ]
    resized = np.stack([np.asarray(ch, dtype=np.float32) / 255.0 for ch in channels], axis=-1)
    return from_premul(resized)


def sample_bilinear(arr: np.ndarray, sx: np.ndarray, sy: np.ndarray) -> np.ndarray:
    h, w, _ = arr.shape
    x0 = np.floor(sx).astype(np.int32)
    y0 = np.floor(sy).astype(np.int32)
    x1 = x0 + 1
    y1 = y0 + 1

    fx = (sx - x0)[..., None]
    fy = (sy - y0)[..., None]

    def fetch(ix: np.ndarray, iy: np.ndarray) -> np.ndarray:
        valid = (ix >= 0) & (ix < w) & (iy >= 0) & (iy < h)
        cx = np.clip(ix, 0, w - 1)
        cy = np.clip(iy, 0, h - 1)
        vals = arr[cy, cx]
        return np.where(valid[..., None], vals, 0.0)

    v00 = fetch(x0, y0)
    v10 = fetch(x1, y0)
    v01 = fetch(x0, y1)
    v11 = fetch(x1, y1)
    return (v00 * (1.0 - fx) + v10 * fx) * (1.0 - fy) + (v01 * (1.0 - fx) + v11 * fx) * fy


def warp_tail_swave(
    img: Image.Image,
    phase: float,
    amp_px: float,
    root_side: str = "right",
    wave_axis: str = "y",
) -> tuple[Image.Image, tuple[int, int]]:
    """Apply root-locked traveling S-wave to a tail part. Returns (warped_img, (pad_x, pad_y))."""
    pad = int(math.ceil(abs(amp_px))) + 4
    w, h = img.size
    out_w, out_h = w + pad * 2, h + pad * 2
    pm = to_premul(img)

    yy, xx = np.mgrid[0:out_h, 0:out_w].astype(np.float32)
    sx = xx - pad
    sy = yy - pad

    if root_side == "right":
        u = np.clip(1.0 - (sx / max(1.0, float(w))), 0.0, 1.0)
    elif root_side == "left":
        u = np.clip(sx / max(1.0, float(w)), 0.0, 1.0)
    elif root_side == "top":
        u = np.clip(sy / max(1.0, float(h)), 0.0, 1.0)
    else:  # bottom
        u = np.clip(1.0 - (sy / max(1.0, float(h))), 0.0, 1.0)

    # Root-locked envelope: u=0 stays 0 so the root inside the body never tears.
    disp = amp_px * (u ** 1.6) * np.sin(phase - u * 2.4)
    if wave_axis == "x":
        sx = sx - disp
    else:
        sy = sy - disp

    sampled = sample_bilinear(pm, sx, sy)
    return from_premul(sampled), (pad, pad)


def blit_part(
    canvas: Image.Image,
    part_img: Image.Image,
    anchor_px: tuple[float, float],
    dest_xy: tuple[float, float],
    ccw_deg: float = 0.0,
    scale_x: float = 1.0,
    scale_y: float = 1.0,
) -> None:
    """Composite a part onto canvas using inverse-mapped premultiplied bilinear sampling."""
    if scale_x <= 0.0 or scale_y <= 0.0:
        return
    pm_part = to_premul(part_img)
    pm_canvas = to_premul(canvas)

    yy, xx = np.mgrid[0:CANVAS_H, 0:CANVAS_W].astype(np.float32)
    dx = xx - float(dest_xy[0])
    dy = yy - float(dest_xy[1])

    rad = math.radians(ccw_deg)
    c = math.cos(rad)
    s = math.sin(rad)

    rx = (dx * c - dy * s) / float(scale_x) + float(anchor_px[0])
    ry = (dx * s + dy * c) / float(scale_y) + float(anchor_px[1])

    sampled = sample_bilinear(pm_part, rx, ry)
    src_a = sampled[..., 3:4]
    out = sampled + pm_canvas * (1.0 - src_a)
    canvas.paste(from_premul(out), (0, 0))


def load_parts_from_dir(
    parts_dir: pathlib.Path,
    do_remove_bg: bool = False,
    bg_tolerance: float = 36.0,
) -> dict[str, Image.Image]:
    if not parts_dir.is_dir():
        raise ValueError(f"Parts directory not found: {parts_dir}")
    parts: dict[str, Image.Image] = {}
    for p in sorted(parts_dir.iterdir()):
        if p.is_file() and p.suffix.lower() == ".png":
            im = Image.open(p).convert("RGBA")
            if do_remove_bg:
                im = remove_solid_bg(im, tolerance=bg_tolerance)
            parts[p.stem] = trim_alpha(im)
    return parts


def load_parts_from_sheet(
    sheet_path: pathlib.Path,
    slots: list[list[str]] | None = None,
    do_remove_bg: bool = False,
    bg_tolerance: float = 36.0,
) -> dict[str, Image.Image]:
    if not sheet_path.is_file():
        raise ValueError(f"Parts sheet not found: {sheet_path}")
    layout = slots or SHEET_DEFAULT_SLOTS
    rows = len(layout)
    cols = max(len(r) for r in layout)
    sheet = Image.open(sheet_path).convert("RGBA")
    cell_w = sheet.width / cols
    cell_h = sheet.height / rows

    parts: dict[str, Image.Image] = {}
    for r_idx, row in enumerate(layout):
        for c_idx, name in enumerate(row):
            if not name:
                continue
            x0 = int(round(c_idx * cell_w))
            y0 = int(round(r_idx * cell_h))
            x1 = int(round((c_idx + 1) * cell_w))
            y1 = int(round((r_idx + 1) * cell_h))
            cell = sheet.crop((x0, y0, x1, y1))
            if do_remove_bg:
                cell = remove_solid_bg(cell, tolerance=bg_tolerance)
            if cell.getbbox() is not None:
                parts[name] = trim_alpha(cell)
    return parts


def prepare_scaled_parts(
    raw_parts: dict[str, Image.Image],
    rig_parts: dict[str, Any],
) -> dict[str, Image.Image]:
    scaled: dict[str, Image.Image] = {}
    for name, img in raw_parts.items():
        cfg = rig_parts.get(name, {})
        target_w = cfg.get("targetWidth")
        scale = cfg.get("scale")
        if target_w:
            ratio = float(target_w) / max(1, img.width)
            scaled[name] = resize_premul(img, int(round(img.width * ratio)), int(round(img.height * ratio)))
        elif scale:
            scaled[name] = resize_premul(
                img, int(round(img.width * float(scale))), int(round(img.height * float(scale)))
            )
        else:
            scaled[name] = img.convert("RGBA")
    return scaled


def compose_frames(
    raw_parts: dict[str, Image.Image],
    rig: dict[str, Any],
) -> tuple[list[Image.Image], list[dict[str, float]]]:
    for req in ("body", "head", "grip_paw"):
        if req not in raw_parts:
            raise ValueError(f"Missing required part '{req}'. Found parts: {sorted(raw_parts)}")

    motion = str(rig.get("motion", "canine")).lower()
    if motion not in ("feline", "canine", "tailless"):
        raise ValueError(f"Unsupported motion preset '{motion}' (expected feline, canine, or tailless)")

    n_frames = int(max(1, min(30, int(rig.get("frames", 16)))))
    z_order: list[str] = list(rig.get("zOrder", DEFAULT_Z_ORDER))
    rig_parts: dict[str, Any] = rig.get("parts", {})
    anim: dict[str, Any] = rig.get("animation", {})

    scaled_parts = prepare_scaled_parts(raw_parts, rig_parts)

    head_dx_amp = float(anim.get("headDx", 2.0))
    head_dy_amp = float(anim.get("headDy", 2.5))
    head_deg_amp = float(anim.get("headDeg", 3.5))
    breath_amp = float(anim.get("breathScale", 0.025))
    tail_amp_px = float(anim.get("tailAmpPx", 10.0))
    tail_wag_deg = float(anim.get("tailWagDeg", 14.0))
    free_paw_deg = float(anim.get("freePawDeg", 3.0))
    kick_deg = float(anim.get("kickDeg", 9.0))

    frames: list[Image.Image] = []
    head_track: list[dict[str, float]] = []

    for i in range(n_frames):
        t = (2.0 * math.pi * i / n_frames) if n_frames > 1 else 0.0
        canvas = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))

        h_dx = head_dx_amp * math.sin(t)
        h_dy = head_dy_amp * (1.0 - math.cos(t)) * 0.5
        h_deg = head_deg_amp * math.sin(t)
        head_track.append(
            {
                "dx": round(h_dx, 2),
                "dy": round(h_dy, 2),
                "ccwDeg": round(h_deg, 2),
            }
        )

        for name in z_order:
            if name not in scaled_parts:
                continue
            if name == "tail" and motion == "tailless":
                continue

            part_img = scaled_parts[name]
            pcfg = rig_parts.get(name, {})
            pos = pcfg.get("pos", [CANVAS_W * 0.5, CANVAS_H * 0.5])
            anc = pcfg.get("anchor", [0.5, 0.5])
            px, py = float(pos[0]), float(pos[1])
            ax = float(anc[0]) * part_img.width
            ay = float(anc[1]) * part_img.height

            if name == "grip_paw":
                blit_part(canvas, part_img, (ax, ay), (px, py))

            elif name == "head":
                blit_part(canvas, part_img, (ax, ay), (px + h_dx, py + h_dy), ccw_deg=h_deg)

            elif name == "body":
                sy = 1.0 + breath_amp * math.sin(t)
                sx = 1.0 - breath_amp * 0.35 * math.sin(t)
                body_deg = 2.0 * math.sin(t) if motion == "tailless" else 0.6 * math.sin(t)
                blit_part(canvas, part_img, (ax, ay), (px, py), ccw_deg=body_deg, scale_x=sx, scale_y=sy)

            elif name == "free_paw":
                fp_deg = free_paw_deg * math.sin(t - 0.4)
                fp_dy = 1.0 * (1.0 - math.cos(t)) * 0.5
                blit_part(canvas, part_img, (ax, ay), (px, py + fp_dy), ccw_deg=fp_deg)

            elif name == "hind_leg_l":
                leg_deg = kick_deg * math.sin(t) if motion == "tailless" else 2.5 * math.sin(t)
                blit_part(canvas, part_img, (ax, ay), (px, py), ccw_deg=leg_deg)

            elif name == "hind_leg_r":
                leg_deg = -kick_deg * math.sin(t) if motion == "tailless" else -2.5 * math.sin(t)
                blit_part(canvas, part_img, (ax, ay), (px, py), ccw_deg=leg_deg)

            elif name == "tail":
                root_side = str(pcfg.get("rootSide", "right"))
                wave_axis = str(pcfg.get("waveAxis", "y"))
                if motion == "feline":
                    warped, (pad_x, pad_y) = warp_tail_swave(
                        part_img, phase=t, amp_px=tail_amp_px, root_side=root_side, wave_axis=wave_axis
                    )
                    blit_part(canvas, warped, (ax + pad_x, ay + pad_y), (px, py))
                else:
                    wag = tail_wag_deg * math.sin(2.0 * t)
                    warped, (pad_x, pad_y) = warp_tail_swave(
                        part_img, phase=2.0 * t, amp_px=tail_amp_px * 0.35, root_side=root_side, wave_axis=wave_axis
                    )
                    blit_part(canvas, warped, (ax + pad_x, ay + pad_y), (px, py), ccw_deg=wag)
            else:
                blit_part(canvas, part_img, (ax, ay), (px, py))

        frames.append(canvas)

    return frames, head_track


def build_preview_sheet(frames: list[Image.Image]) -> Image.Image:
    """Build diagnostic preview: 4 keyframes on light/dark backgrounds + 1x (40x58) scale check."""
    n = len(frames)
    idxs = sorted({0, n // 4, n // 2, (3 * n) // 4}) if n >= 4 else list(range(n))
    panel_w = CANVAS_W * len(idxs)
    sidebar_w = 88
    out_w = panel_w + sidebar_w
    out_h = CANVAS_H

    bg = Image.new("RGBA", (out_w, out_h), (242, 242, 245, 255))
    draw = ImageDraw.Draw(bg)

    # Alternate light and dark tiles across keyframe slots to expose both white and dark halos.
    for slot, f_idx in enumerate(idxs):
        ox = slot * CANVAS_W
        is_dark = (slot % 2) == 1
        c1 = (32, 34, 40, 255) if is_dark else (244, 244, 247, 255)
        c2 = (44, 46, 54, 255) if is_dark else (228, 228, 234, 255)
        tile = 16
        for ty in range(0, CANVAS_H, tile):
            for tx in range(0, CANVAS_W, tile):
                col = c1 if ((tx // tile + ty // tile) % 2 == 0) else c2
                draw.rectangle((ox + tx, ty, ox + min(tx + tile, CANVAS_W) - 1, min(ty + tile, CANVAS_H) - 1), fill=col)

        bg.alpha_composite(frames[f_idx], (ox, 0))
        # Mark left bezel pivot line (x=0, y=62) on every slot for quick alignment check.
        draw.line((ox, 62, ox + 10, 62), fill=(255, 64, 64, 255), width=2)
        draw.line((ox, 0, ox, CANVAS_H), fill=(120, 120, 130, 180), width=1)

    # Right sidebar: actual 1x screen-edge size (40x58) on Light and Dark swatches.
    sx = panel_w
    draw.rectangle((sx, 0, out_w - 1, out_h // 2 - 1), fill=(248, 248, 250, 255))
    draw.rectangle((sx, out_h // 2, out_w - 1, out_h - 1), fill=(26, 28, 34, 255))
    thumb_1x = resize_premul(frames[0], 40, 58)
    bg.alpha_composite(thumb_1x, (sx + (sidebar_w - 40) // 2, (out_h // 2 - 58) // 2))
    bg.alpha_composite(thumb_1x, (sx + (sidebar_w - 40) // 2, out_h // 2 + (out_h // 2 - 58) // 2))
    return bg


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Compose layered pet parts (folder or 3x2 sheet) into NudgeLine animation frames and .nudgepet."
    )
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--parts-dir", type=pathlib.Path, help="Directory with body.png, head.png, grip_paw.png, etc.")
    src.add_argument("--sheet", type=pathlib.Path, help="Single 3x2 parts sheet PNG")

    parser.add_argument("--rig", type=pathlib.Path, help="Optional rig JSON overriding part positions/anchors/motion")
    parser.add_argument("--motion", choices=["feline", "canine", "tailless"], help="Species motion preset")
    parser.add_argument("--frames-count", type=int, help="Number of loop frames (1..30, default 16)")
    parser.add_argument("--fps", type=float, help="Playback FPS (default 12)")
    parser.add_argument(
        "--remove-bg",
        action="store_true",
        help="Remove solid exterior background via corner flood-fill and edge defringing",
    )
    parser.add_argument(
        "--bg-tolerance",
        type=float,
        default=36.0,
        help="RGB Euclidean distance tolerance for --remove-bg (default 36.0)",
    )

    parser.add_argument("--out-frames", type=pathlib.Path, required=True, help="Output directory for PNG frames")
    parser.add_argument("--out-preview", type=pathlib.Path, help="Optional self-check preview PNG (keyframes + 1x size)")
    parser.add_argument("--base-config", type=pathlib.Path, help="Optional starter pet_config.json to merge into")
    parser.add_argument("--out-config", type=pathlib.Path, help="Output path for generated pet_config.json")
    parser.add_argument("--out-nudgepet", type=pathlib.Path, help="Optional destination .nudgepet bundle path")
    parser.add_argument("--name", type=str, help="Override pet display name")
    parser.add_argument("--snack-emoji", type=str, help="Override snackEmoji")
    parser.add_argument("--sound", type=str, help="Override speech bubble sound")

    args = parser.parse_args(argv)

    try:
        rig = json.loads(json.dumps(DEFAULT_RIG))
        if args.rig is not None:
            user_rig = json.loads(args.rig.read_text(encoding="utf-8"))
            if not isinstance(user_rig, dict):
                raise ValueError("Rig JSON root must be an object")
            rig = deep_merge(rig, user_rig)

        if args.motion:
            rig["motion"] = args.motion
        if args.frames_count is not None:
            rig["frames"] = args.frames_count
        if args.fps is not None:
            rig["fps"] = args.fps

        if args.parts_dir is not None:
            raw_parts = load_parts_from_dir(
                args.parts_dir, do_remove_bg=args.remove_bg, bg_tolerance=args.bg_tolerance
            )
        else:
            slots = rig.get("sheetLayout")
            raw_parts = load_parts_from_sheet(
                args.sheet, slots=slots, do_remove_bg=args.remove_bg, bg_tolerance=args.bg_tolerance
            )

        frames, head_track = compose_frames(raw_parts, rig)

        args.out_frames.mkdir(parents=True, exist_ok=True)
        for old in args.out_frames.glob("frame_*.png"):
            old.unlink()
        for idx, frame in enumerate(frames):
            frame.save(args.out_frames / f"frame_{idx:03d}.png", format="PNG")

        print(
            f"OK: composed {len(frames)} frames ({CANVAS_W}x{CANVAS_H}, motion={rig['motion']}) -> {args.out_frames}"
        )

        if args.out_preview is not None:
            preview = build_preview_sheet(frames)
            args.out_preview.parent.mkdir(parents=True, exist_ok=True)
            preview.save(args.out_preview, format="PNG")
            print(f"OK: wrote preview ({preview.width}x{preview.height}) -> {args.out_preview}")

        config_path = args.out_config
        if args.out_nudgepet is not None and config_path is None:
            config_path = args.out_frames / "pet_config.generated.json"

        if config_path is not None:
            cfg: dict[str, Any] = {}
            if args.base_config is not None:
                cfg = json.loads(args.base_config.read_text(encoding="utf-8"))
            cfg.setdefault("name", "Custom Pet")
            cfg["fps"] = float(rig.get("fps", 12.0))
            cfg.setdefault("leftHideOffset", -23.0)
            cfg.setdefault("rightHideOffset", 6.0)
            cfg.setdefault(
                "accessories",
                {
                    "enabled": True,
                    "hat": {"x": 0.0, "y": 0.0},
                    "eyes": {"x": 0.0, "y": 0.0},
                    "paw": {"x": 0.0, "y": 0.0},
                    "itemOffsets": {},
                },
            )
            cfg["headTrack4x"] = head_track
            cfg.setdefault("snackEmoji", "🐾")
            cfg.setdefault("sound", "")

            if args.name is not None:
                cfg["name"] = args.name
            if args.snack_emoji is not None:
                cfg["snackEmoji"] = args.snack_emoji
            if args.sound is not None:
                cfg["sound"] = args.sound

            config_path.parent.mkdir(parents=True, exist_ok=True)
            config_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"OK: wrote config with {len(head_track)} headTrack4x entries -> {config_path}")

            if args.out_nudgepet is not None:
                pack_nudgepet.build_package(args.out_frames, config_path, args.out_nudgepet)
                pack_nudgepet.verify_package(args.out_nudgepet)

        return 0
    except ValueError as err:
        print(f"ERROR: {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
