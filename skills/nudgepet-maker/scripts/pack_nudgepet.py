#!/usr/bin/env python3
"""Zero-dependency .nudgepet v1 packer and 5-stage security validator.

Uses only the Python 3 standard library so any macOS user can run it without pip installs.
"""

from __future__ import annotations

import argparse
import base64
import json
import math
import pathlib
import struct
import sys
from typing import Any

SCHEMA_VERSION = 1
MAX_PACKAGE_BYTES = 10 * 1024 * 1024  # 10 MB
MAX_FRAME_COUNT = 30
MAX_FRAME_DIMENSION = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def clamp(value: Any, lo: float, hi: float, fallback: float) -> float:
    try:
        num = float(value)
    except (TypeError, ValueError):
        return fallback
    if not math.isfinite(num):
        return fallback
    return max(lo, min(hi, num))


def sanitize_text(raw: Any, max_len: int, fallback: str) -> str:
    if not isinstance(raw, str):
        return fallback
    cleaned = "".join(ch for ch in raw if ord(ch) >= 32 and ord(ch) != 127).strip()
    if not cleaned:
        return fallback
    return cleaned[:max_len]


def strip_data_url_prefix(raw: str) -> str:
    marker = "base64,"
    idx = raw.find(marker)
    return raw[idx + len(marker) :] if idx != -1 else raw


def inspect_png_bytes(data: bytes, label: str) -> tuple[int, int]:
    if len(data) < 24 or data[:8] != PNG_SIGNATURE:
        raise ValueError(f"{label}: invalid PNG signature")
    chunk_len, chunk_type = struct.unpack(">I4s", data[8:16])
    if chunk_type != b"IHDR" or chunk_len < 13:
        raise ValueError(f"{label}: missing or malformed PNG IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if width <= 0 or height <= 0:
        raise ValueError(f"{label}: non-positive dimensions ({width}x{height})")
    if width > MAX_FRAME_DIMENSION or height > MAX_FRAME_DIMENSION:
        raise ValueError(
            f"{label}: resolution {width}x{height} exceeds {MAX_FRAME_DIMENSION}x{MAX_FRAME_DIMENSION} limit"
        )
    return width, height


def parse_socket_point(raw: Any) -> dict[str, float]:
    if not isinstance(raw, dict):
        return {"x": 0.0, "y": 0.0}
    pt: dict[str, float] = {
        "x": clamp(raw.get("x", 0.0), -40.0, 40.0, 0.0),
        "y": clamp(raw.get("y", 0.0), -40.0, 40.0, 0.0),
    }
    angle = clamp(raw.get("angleDeg", 0.0), -45.0, 45.0, 0.0)
    if angle != 0.0:
        pt["angleDeg"] = angle
    return pt


def build_package(frames_dir: pathlib.Path, config_path: pathlib.Path, output_path: pathlib.Path) -> None:
    if not frames_dir.is_dir():
        raise ValueError(f"Frames directory not found: {frames_dir}")
    if not config_path.is_file():
        raise ValueError(f"Config JSON not found: {config_path}")

    config = json.loads(config_path.read_text(encoding="utf-8"))
    if not isinstance(config, dict):
        raise ValueError("Config JSON root must be an object")

    png_files = sorted(
        p for p in frames_dir.iterdir() if p.is_file() and p.suffix.lower() == ".png"
    )
    if not png_files:
        raise ValueError(f"No .png files found in {frames_dir}")
    if len(png_files) > MAX_FRAME_COUNT:
        raise ValueError(
            f"Found {len(png_files)} PNG frames, but maximum allowed is {MAX_FRAME_COUNT}"
        )

    frames_b64: list[str] = []
    dimensions: set[tuple[int, int]] = set()
    for idx, png_path in enumerate(png_files):
        raw_bytes = png_path.read_bytes()
        dims = inspect_png_bytes(raw_bytes, f"frame[{idx}] ({png_path.name})")
        dimensions.add(dims)
        frames_b64.append(base64.b64encode(raw_bytes).decode("ascii"))

    acc_cfg = config.get("accessories") if isinstance(config.get("accessories"), dict) else {}
    hat_pt = parse_socket_point(acc_cfg.get("hat") or config.get("headSocket4x"))
    eyes_pt = parse_socket_point(acc_cfg.get("eyes"))
    paw_pt = parse_socket_point(acc_cfg.get("paw"))

    raw_item_offsets = acc_cfg.get("itemOffsets") if isinstance(acc_cfg.get("itemOffsets"), dict) else {}
    clean_item_offsets: dict[str, dict[str, float]] = {}
    for raw_key, raw_pt in list(raw_item_offsets.items())[:32]:
        key = sanitize_text(raw_key, 32, "")
        if not key:
            continue
        pt = parse_socket_point(raw_pt)
        if pt["x"] != 0.0 or pt["y"] != 0.0 or pt.get("angleDeg", 0.0) != 0.0:
            clean_item_offsets[key] = pt

    accessories_obj: dict[str, Any] = {
        "enabled": bool(acc_cfg.get("enabled", True)),
        "hat": hat_pt,
        "eyes": eyes_pt,
        "paw": paw_pt,
    }
    if clean_item_offsets:
        accessories_obj["itemOffsets"] = clean_item_offsets

    raw_track = config.get("headTrack4x") if isinstance(config.get("headTrack4x"), list) else []
    clean_track: list[dict[str, float]] = []
    for entry in raw_track[:MAX_FRAME_COUNT]:
        if isinstance(entry, dict):
            clean_track.append(
                {
                    "dx": clamp(entry.get("dx", 0.0), -40.0, 40.0, 0.0),
                    "dy": clamp(entry.get("dy", 0.0), -40.0, 40.0, 0.0),
                    "ccwDeg": clamp(entry.get("ccwDeg", 0.0), -45.0, 45.0, 0.0),
                }
            )

    package: dict[str, Any] = {
        "schemaVersion": SCHEMA_VERSION,
        "name": sanitize_text(config.get("name"), 40, "Custom Pet"),
        "fps": clamp(config.get("fps", 8.0), 1.0, 60.0, 8.0),
        "leftHideOffset": clamp(config.get("leftHideOffset", -23.0), -60.0, 60.0, -23.0),
        "rightHideOffset": clamp(config.get("rightHideOffset", 6.0), -60.0, 60.0, 6.0),
        "accessories": accessories_obj,
        "headSocket4x": hat_pt,
        "snackEmoji": sanitize_text(config.get("snackEmoji", "🐾"), 4, "🐾"),
        "sound": sanitize_text(config.get("sound", ""), 20, ""),
        "framesBase64": frames_b64,
    }
    if clean_track:
        package["headTrack4x"] = clean_track

    payload = (json.dumps(package, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    if len(payload) > MAX_PACKAGE_BYTES:
        raise ValueError(
            f"Encoded bundle is {len(payload):,} bytes, exceeding the {MAX_PACKAGE_BYTES:,}-byte (10 MB) limit"
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(payload)

    dim_summary = ", ".join(f"{w}x{h}" for w, h in sorted(dimensions))
    print(f"OK: wrote {output_path} ({len(payload):,} bytes, {len(frames_b64)} frames, resolution: {dim_summary})")
    if len(dimensions) > 1:
        print("Warning: frames have mixed resolutions; uniform 160x232 px is recommended.")


def verify_package(package_path: pathlib.Path) -> None:
    if not package_path.is_file():
        raise ValueError(f"File not found: {package_path}")

    raw_bytes = package_path.read_bytes()
    if len(raw_bytes) > MAX_PACKAGE_BYTES:
        raise ValueError(
            f"Stage 1 failed: file size {len(raw_bytes):,} bytes exceeds 10 MB limit"
        )

    try:
        pkg = json.loads(raw_bytes.decode("utf-8"))
    except Exception as exc:
        raise ValueError(f"Stage 2 failed: invalid UTF-8 JSON ({exc})") from exc

    if not isinstance(pkg, dict):
        raise ValueError("Stage 2 failed: root JSON must be an object")

    schema_ver = pkg.get("schemaVersion")
    if schema_ver != SCHEMA_VERSION:
        raise ValueError(f"Stage 2 failed: unsupported schemaVersion {schema_ver!r} (expected {SCHEMA_VERSION})")

    name = pkg.get("name")
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Stage 2 failed: missing non-empty 'name'")

    fps = pkg.get("fps")
    if not isinstance(fps, (int, float)) or not math.isfinite(float(fps)):
        raise ValueError("Stage 2 failed: missing numeric 'fps'")

    frames = pkg.get("framesBase64")
    if not isinstance(frames, list) or not (1 <= len(frames) <= MAX_FRAME_COUNT):
        count = len(frames) if isinstance(frames, list) else 0
        raise ValueError(f"Stage 3 failed: invalid frame count {count} (expected 1..{MAX_FRAME_COUNT})")

    dimensions: set[tuple[int, int]] = set()
    for idx, entry in enumerate(frames):
        if not isinstance(entry, str):
            raise ValueError(f"Stage 4 failed: frame[{idx}] is not a string")
        cleaned = strip_data_url_prefix(entry)
        try:
            png_bytes = base64.b64decode(cleaned, validate=False)
        except Exception as exc:
            raise ValueError(f"Stage 4 failed: frame[{idx}] invalid Base64 ({exc})") from exc
        dims = inspect_png_bytes(png_bytes, f"Stage 4 failed: frame[{idx}]")
        dimensions.add(dims)

    dim_summary = ", ".join(f"{w}x{h}" for w, h in sorted(dimensions))
    print(
        f"VALID: {package_path.name} "
        f"(name={name!r}, fps={fps}, frames={len(frames)}, size={len(raw_bytes):,} bytes, resolution={dim_summary})"
    )


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Pack PNG frames into a .nudgepet v1 bundle or verify an existing .nudgepet file."
    )
    parser.add_argument("--frames", type=pathlib.Path, help="Directory containing transparent PNG frames")
    parser.add_argument("--config", type=pathlib.Path, help="Path to pet metadata JSON file")
    parser.add_argument("--output", type=pathlib.Path, help="Destination .nudgepet file path")
    parser.add_argument("--verify", type=pathlib.Path, help="Verify an existing .nudgepet file")

    args = parser.parse_args(argv)
    try:
        if args.verify is not None:
            verify_package(args.verify)
            return 0
        if args.frames and args.config and args.output:
            build_package(args.frames, args.config, args.output)
            return 0
        parser.print_help()
        return 2
    except ValueError as err:
        print(f"ERROR: {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
