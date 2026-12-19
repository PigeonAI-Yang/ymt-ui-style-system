#!/usr/bin/env python3
"""Fidelity numeric-layer guardrail for ymt-ui-style-system (2026-12-19).

Every style definition must carry a `fidelity` section that pins the
style down numerically, per style, so a renderer cannot drift into a
generic recoloured skeleton:

  fidelity:
    source_basis: where the numbers come from (tokens/design_tokens/
                  evidence manifest; inferred tiers labelled 推定)
    measured:
      spacing_scale / type_scale / radius_scale / border_width /
      shadow_levels / icon_scale / touch_target / reading_column
    material_recipe: executable CSS values for the material
    motion_curve: duration + cubic-bezier + trigger + reduced-motion
    neighbour_distinction: >=2 "vs <neighbour>: ..." mask-test points
    fidelity_checklist: >=6 item-by-item checks against the original

Checks:
1. All registry styles have fidelity with every subfield non-empty.
2. measured values carry px numbers; type_scale names
   display/title/body/caption with px+weight+line-height shape;
   radius_scale names sm/md/lg/pill.
3. icon_scale carries the three stroke tiers (>=24px / <=22px /
   <=21px) and a stroke/glyph ratio cap.
4. material_recipe contains executable CSS (property:value pairs).
5. motion_curve contains a ms duration, a cubic-bezier(...) curve and
   a reduced-motion downgrade.
6. neighbour_distinction >= 2 entries naming real registry neighbours;
   fidelity_checklist 6-10 entries.
7. No two styles' fidelity sections are near-duplicates: pairwise
   token Jaccard similarity must stay below SIMILARITY_LIMIT, so
   copy-paste-with-renaming fails.

Usage: python3 scripts/check_fidelity.py
Exit 0 = pass; non-zero = merge forbidden.
"""
import itertools
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MEASURED_KEYS = ["spacing_scale", "type_scale", "radius_scale",
                 "border_width", "shadow_levels", "icon_scale",
                 "touch_target", "reading_column"]
SIMILARITY_LIMIT = 0.55
CSS_PROP_RE = re.compile(
    r"(background|border|box-shadow|backdrop-filter|filter|color|"
    r"border-radius|outline|transform|image-rendering|clip-path|"
    r"text-shadow|drop-shadow)(?:-[a-z]+)*\s*:")
BEZIER_RE = re.compile(
    r"cubic-bezier\(\s*-?[\d.]+\s*,\s*-?[\d.]+\s*,"
    r"\s*-?[\d.]+\s*,\s*-?[\d.]+\s*\)")

failures = []


def fail(msg):
    failures.append(msg)
    print(f"FAIL: {msg}")


def tokens(text):
    # Character bigrams over CJK + word tokens: robust for mixed
    # Chinese/number/CSS text without a segmenter.
    text = re.sub(r"\s+", "", text.lower())
    grams = {text[i:i + 2] for i in range(len(text) - 1)}
    words = set(re.findall(r"[a-z][a-z0-9-]{2,}|\d+(?:\.\d+)?(?:px|ms|%)?",
                           text))
    return grams | words


def flatten(value):
    if isinstance(value, dict):
        return " ".join(flatten(v) for v in value.values())
    if isinstance(value, list):
        return " ".join(flatten(v) for v in value)
    return str(value)


def main():
    try:
        import yaml
    except ImportError:
        print("FAIL: PyYAML not installed (pip install pyyaml)")
        return 1

    registry = yaml.safe_load(
        (ROOT / "styles" / "registry.yaml").read_text(encoding="utf-8"))
    names = [r["name"] for r in registry.get("styles") or []
             if isinstance(r, dict) and r.get("name")]
    print(f"registry: {len(names)} styles")

    blobs = {}
    for name in names:
        path = ROOT / "styles" / f"{name}.yaml"
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        fid = (data or {}).get("fidelity")
        if not isinstance(fid, dict):
            fail(f"{name}: fidelity section missing/not a mapping")
            continue
        if not str(fid.get("source_basis") or "").strip():
            fail(f"{name}: fidelity.source_basis missing")
        measured = fid.get("measured")
        if not isinstance(measured, dict):
            fail(f"{name}: fidelity.measured missing/not a mapping")
            measured = {}
        for key in MEASURED_KEYS:
            val = str(measured.get(key) or "").strip()
            if len(val) < 8:
                fail(f"{name}: fidelity.measured.{key} missing/too short")
            elif "px" not in val and key != "shadow_levels":
                fail(f"{name}: fidelity.measured.{key} has no px value: "
                     f"{val[:60]}")
        type_scale = str(measured.get("type_scale") or "")
        for tier in ("display", "title", "body", "caption"):
            if not re.search(rf"{tier}[^;]*\d+(?:\.\d+)?px/\d{{3}}/[\d.]+",
                             type_scale):
                fail(f"{name}: type_scale {tier} must be "
                     f"'{tier} Npx/weight/line-height'")
        radius = str(measured.get("radius_scale") or "")
        for tier in ("sm", "md", "lg", "pill"):
            if tier not in radius:
                fail(f"{name}: radius_scale missing {tier} tier")
        icon = str(measured.get("icon_scale") or "")
        for tier in ("≥24px", "≤22px", "≤21px"):
            if tier not in icon:
                fail(f"{name}: icon_scale missing stroke tier {tier}")
        if not re.search(r"线宽/字形比\s*(?:≤|上限|0\.)", icon) \
                and "比≤" not in icon and "比0." not in icon:
            fail(f"{name}: icon_scale missing stroke/glyph ratio cap")
        if not re.search(r"线宽\s*[\d.]+px", icon):
            fail(f"{name}: icon_scale stroke tiers need numeric px widths")

        material = str(fid.get("material_recipe") or "")
        if len(material) < 40 or len(CSS_PROP_RE.findall(material)) < 2:
            fail(f"{name}: material_recipe needs >=2 executable CSS "
                 f"property:value pairs")
        motion = str(fid.get("motion_curve") or "")
        if not re.search(r"\d+(?:\.\d+)?ms", motion):
            fail(f"{name}: motion_curve missing ms duration")
        if not BEZIER_RE.search(motion):
            fail(f"{name}: motion_curve missing cubic-bezier(...) curve")
        if "reduced-motion" not in motion:
            fail(f"{name}: motion_curve missing reduced-motion downgrade")

        neighbours = fid.get("neighbour_distinction")
        if not isinstance(neighbours, list) or len(neighbours) < 2:
            fail(f"{name}: neighbour_distinction needs >=2 entries")
        else:
            for entry in neighbours:
                m = re.match(r"vs\s+([a-z0-9-]+)\s*:", str(entry))
                if not m:
                    fail(f"{name}: neighbour entry must start "
                         f"'vs <style>:': {str(entry)[:50]}")
                elif m.group(1) not in names or m.group(1) == name:
                    fail(f"{name}: neighbour {m.group(1)} is not another "
                         f"registry style")
        checklist = fid.get("fidelity_checklist")
        if not isinstance(checklist, list) or not 6 <= len(checklist) <= 10:
            fail(f"{name}: fidelity_checklist needs 6-10 entries, got "
                 f"{len(checklist) if isinstance(checklist, list) else checklist}")
        elif any(len(str(c).strip()) < 6 for c in checklist):
            fail(f"{name}: fidelity_checklist entry too short")
        blobs[name] = tokens(flatten(fid))

    worst = (0.0, None)
    for a, b in itertools.combinations(sorted(blobs), 2):
        union = blobs[a] | blobs[b]
        sim = len(blobs[a] & blobs[b]) / len(union) if union else 0.0
        if sim > worst[0]:
            worst = (sim, (a, b))
        if sim >= SIMILARITY_LIMIT:
            fail(f"{a} vs {b}: fidelity similarity {sim:.3f} >= "
                 f"{SIMILARITY_LIMIT} (copy-paste suspected)")
    if worst[1]:
        print(f"fidelity similarity: worst pair {worst[1][0]} vs "
              f"{worst[1][1]} = {worst[0]:.3f} (limit {SIMILARITY_LIMIT})")

    if failures:
        print(f"\nFIDELITY FAILED: {len(failures)} failure(s). "
              f"Merge forbidden.")
        return 1
    print(f"FIDELITY PASSED: {len(names)} styles, measured scales + "
          f"material CSS + motion curves + neighbours + checklists, "
          f"no near-duplicates.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
