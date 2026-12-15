#!/usr/bin/env python3
"""Verify docs/showcase images against showcase.json (CI gate).

Catches the three defects Yang found on 2026-12-16:
1. Big corner radius cutting screenshot text -> radius <= 12 and the
   screenshot must be inset by safe_margin >= 12 inside its card, so
   the radius only ever cuts card background.
2. Scene label lying about size (desktop image labelled "App") ->
   workbench/website panels must come from desktop-width sources with
   landscape crops; the app panel must come from a phone-width source
   with a portrait crop.
3. Panels bleeding to the canvas edge / stretched screenshots ->
   every panel keeps >= 24px from canvas edges and the pasted
   screenshot aspect must match its crop aspect (no stretching).

Also verifies each JPEG's real pixel size matches the manifest canvas
(pure-stdlib JPEG SOF parse; no Pillow needed in CI).

Usage: python3 scripts/check_showcase.py [--manifest PATH]
Exit 0 = pass; non-zero = merge forbidden.
"""
import argparse
import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_RADIUS = 12
MIN_SAFE_MARGIN = 12
MIN_EDGE = 24
DESKTOP_SCENES = {"workbench", "website", "after"}
PHONE_SCENES = {"app"}


def jpeg_size(path):
    data = path.read_bytes()
    if data[:2] != b"\xff\xd8":
        return None
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack(">HH", data[i + 5:i + 9])
            return w, h
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    return None


def check(manifest_path, root=ROOT):
    failures = []
    manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    images = manifest.get("images") or []
    if len(images) != 3:
        failures.append(f"showcase manifest must list 3 images, got {len(images)}")
    for img in images:
        name = img.get("file", "?")
        path = root / name
        if not path.is_file():
            failures.append(f"{name}: image missing")
            continue
        size = jpeg_size(path)
        if size is None or list(size) != img.get("canvas"):
            failures.append(f"{name}: JPEG size {size} != manifest canvas "
                            f"{img.get('canvas')} (stale manifest or image)")
        cw, ch = img.get("canvas") or (0, 0)
        for p in img.get("panels") or []:
            tag = f"{name} [{p.get('label')}]"
            if p.get("radius", 99) > MAX_RADIUS:
                failures.append(f"{tag}: radius {p.get('radius')} > {MAX_RADIUS} "
                                "(big radius cuts screenshot text)")
            if p.get("safe_margin", 0) < MIN_SAFE_MARGIN:
                failures.append(f"{tag}: safe_margin {p.get('safe_margin')} < "
                                f"{MIN_SAFE_MARGIN} (screenshot too close to card edge)")
            x, y, w, h = p.get("panel") or (0, 0, 0, 0)
            if x < MIN_EDGE or y < MIN_EDGE or x + w > cw - MIN_EDGE \
                    or y + h > ch - 8:
                failures.append(f"{tag}: panel {p.get('panel')} bleeds to canvas "
                                f"edge {cw}x{ch} (need >={MIN_EDGE}px margin)")
            sx, sy, sw, sh = p.get("screenshot_box") or (0, 0, 0, 0)
            inset = min(sx - x, sy - y, (x + w) - (sx + sw), (y + h) - (sy + sh))
            if inset < MIN_SAFE_MARGIN:
                failures.append(f"{tag}: screenshot inset {inset}px < "
                                f"{MIN_SAFE_MARGIN}px (radius can reach text)")
            crop, scene, src_w = p.get("crop"), p.get("scene"), p.get("source_width")
            if crop:
                crop_w, crop_h = crop[2] - crop[0], crop[3] - crop[1]
                if sw and sh and abs(sw / sh - crop_w / crop_h) > 0.02:
                    failures.append(f"{tag}: screenshot stretched "
                                    f"{sw}x{sh} vs crop {crop_w}x{crop_h}")
                if scene in DESKTOP_SCENES and (src_w or 0) < 1024:
                    failures.append(f"{tag}: scene {scene} must use desktop "
                                    f"source >=1024 wide, got {src_w}")
                if scene in DESKTOP_SCENES and crop_w <= crop_h:
                    failures.append(f"{tag}: scene {scene} crop must be landscape")
                if scene in PHONE_SCENES and (src_w or 9999) > 480:
                    failures.append(f"{tag}: scene app must use phone source "
                                    f"<=480 wide, got {src_w} (desktop image "
                                    "labelled as App)")
                if scene in PHONE_SCENES and crop_h <= crop_w:
                    failures.append(f"{tag}: scene app crop must be portrait "
                                    f"(phone vertical), got {crop_w}x{crop_h}")
    return failures


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest",
                    default=str(ROOT / "docs" / "showcase" / "showcase.json"))
    args = ap.parse_args()
    failures = check(args.manifest)
    for f in failures:
        print(f"FAIL: {f}")
    if failures:
        print(f"showcase check FAILED: {len(failures)} failure(s)")
        return 1
    print("showcase check PASSED: radius/safe-margin/scene-size/edge margins ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
