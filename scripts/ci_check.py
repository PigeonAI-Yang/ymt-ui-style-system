#!/usr/bin/env python3
"""CI checks for ymt-ui-style-system (run by .github/workflows/ci.yml).

What this checks, on every push and pull request:
1. Every style definition YAML parses and has all required fields,
   including a complete 14-state execution contract.
2. styles/registry.yaml and styles/*.yaml correspond exactly
   (no registry row without a file, no orphan definition file).
3. tests/styles/<style>.json exists and parses for every style.
4. Every style's evidence package passes
   scripts/check_state_machine.py --ci.
5. Showcase images (scripts/check_showcase.py): small radius only,
   screenshot inset safe margin, scene labels match real source size
   (App = phone portrait, workbench/website = desktop landscape).
6. Table rules in every definition (column floors/scroll/phone cards;
   enforced in detail by check_state_machine.py via item 4).
6b. Text restraint (2026-12-17): text_restraint budget in every
   definition (item 1/4) + scripts/check_text_restraint.py budgets
   and meta-explanation blacklist over the 6 docs/cases products.
6c. Fidelity numeric layer (2026-12-19): scripts/check_fidelity.py
   requires a per-style fidelity section (measured spacing/type/
   radius/border/shadow/icon-stroke tiers/touch/reading column,
   executable material CSS recipe, motion duration+cubic-bezier+
   reduced-motion, >=2 neighbour distinctions, 6-10 checklist
   items) and rejects near-duplicate fidelity sections.
7. GitHub maintenance consistency (MAINTENANCE.md): style count in
   README/README.en/llms.txt/docs/seo.md matches registry, gallery
   images exist and are referenced, llms lists every style, and
   VERSION == CHANGELOG latest == README highlights version.
   Repo About text and the Release page cannot be checked from the
   repo; those stay manual checklist items in MAINTENANCE.md.

Honest limit: evidence screenshots are not committed to the repo
(binary, large), so --ci skips only screenshot/image file existence.
Screenshot paths must still be recorded, and every other check runs
(14 states, contract terms, contrast report, frontend test results,
waivers). A CI pass is NOT the full delivery gate; the full gate,
with screenshots present, must pass locally before delivery.

Usage: python3 scripts/ci_check.py
Exit 0 = all CI checks passed; non-zero = merge forbidden.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REQUIRED_FIELDS = [
    "name", "label", "best_for", "keywords", "original_reference",
    "signature_layout", "signature_components", "tokens", "typography",
    "material", "icon_system", "components", "motion", "readability",
    "donts", "acceptance", "execution", "table_rules", "text_restraint",
    "layout_grammar",
]
STATES = ["intake", "brief", "reference", "layout", "components",
          "typography", "material", "icons", "motion", "render",
          "contrast_audit", "signature_check", "fix_loop", "deliver"]

failures = []


def fail(msg):
    failures.append(msg)
    print(f"FAIL: {msg}")


def main():
    try:
        import yaml
    except ImportError:
        print("FAIL: PyYAML not installed (pip install pyyaml)")
        return 1

    registry = yaml.safe_load(
        (ROOT / "styles" / "registry.yaml").read_text(encoding="utf-8"))
    rows = registry.get("styles") or []
    names = [r.get("name") for r in rows if isinstance(r, dict)]
    if len(names) != len(set(names)):
        fail(f"registry has duplicate style names: {names}")
    print(f"registry: {len(names)} styles")

    # 1+2. Definitions parse, required fields, registry <-> files match.
    files = {p.stem for p in (ROOT / "styles").glob("*.yaml")
             if p.stem not in ("registry", "_template")}
    if set(names) != files:
        fail(f"registry/files mismatch: registry-only="
             f"{sorted(set(names) - files)} file-only="
             f"{sorted(files - set(names))}")
    for row in rows:
        name = row.get("name")
        rel = row.get("file") or f"styles/{name}.yaml"
        path = ROOT / rel
        if not path.is_file():
            fail(f"{name}: registry file missing: {rel}")
            continue
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        except Exception as exc:
            fail(f"{name}: YAML does not parse: {exc}")
            continue
        if not isinstance(data, dict):
            fail(f"{name}: definition is not a mapping")
            continue
        for field in REQUIRED_FIELDS:
            if not data.get(field):
                fail(f"{name}: required field missing/empty: {field}")
        if data.get("name") != name:
            fail(f"{name}: definition name={data.get('name')!r} "
                 "does not match registry")
        states = ((data.get("execution") or {}).get("states") or {})
        if list(states.keys()) != STATES:
            fail(f"{name}: execution contract states must be the 14 in "
                 f"order; got {list(states.keys())}")
        for state, spec in states.items():
            if not isinstance(spec, dict) or not spec.get("in") \
                    or not spec.get("out"):
                fail(f"{name}: execution.{state} needs non-empty in/out")
    print("definitions: parsed, required fields, execution contracts")

    # 3. Frontend test configs complete.
    for name in names:
        path = ROOT / "tests" / "styles" / f"{name}.json"
        if not path.is_file():
            fail(f"{name}: tests/styles/{name}.json missing")
            continue
        try:
            cfg = json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            fail(f"{name}: test config is not valid JSON: {exc}")
            continue
        if cfg.get("style") != name:
            fail(f"{name}: test config style={cfg.get('style')!r}")
    print("test configs: one per style, valid JSON")

    # 4. Evidence packages pass the state-machine gate in CI mode.
    for name in names:
        evidence = ROOT / "evidence" / name / "evidence.json"
        if not evidence.is_file():
            fail(f"{name}: evidence/{name}/evidence.json missing")
            continue
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "check_state_machine.py"),
             "--style", name, "--evidence", str(evidence), "--ci"],
            capture_output=True, text=True)
        last = (proc.stdout.strip().splitlines() or [""])[-1]
        print(f"  {name}: exit={proc.returncode} {last}")
        # Surface checker WARNINGs (e.g. pre-2026-12-17 evidence not
        # yet measured by text-restraint cases): a transition warning
        # hidden in captured output would be a silent pass.
        for line in proc.stdout.splitlines():
            if "WARNING" in line:
                print(f"  {name}: {line.strip()}")
        if proc.returncode != 0:
            fail(f"{name}: state-machine CI gate failed\n{proc.stdout}")
    print("evidence: state-machine gate (CI mode, screenshots not in "
          "repo and NOT verified here)")

    # 5. Showcase guardrail: radius / safe margin / scene-size truth.
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_showcase.py")],
        capture_output=True, text=True)
    print(proc.stdout.strip())
    if proc.returncode != 0:
        fail(f"showcase guardrail failed\n{proc.stdout}")

    # 5b. Real case library guardrail.
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_cases.py")],
        capture_output=True, text=True)
    print(proc.stdout.strip())
    if proc.returncode != 0:
        fail(f"case library guardrail failed\n{proc.stdout}")

    # 5c. Growth surfaces: try page / first screen / install / share.
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_growth.py")],
        capture_output=True, text=True)
    print(proc.stdout.strip())
    if proc.returncode != 0:
        fail(f"growth guardrail failed\n{proc.stdout}")

    # 5d. Text restraint: 6 real cases within per-scene text budgets,
    # no meta-explanation phrases (2026-12-17).
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_text_restraint.py")],
        capture_output=True, text=True)
    print(proc.stdout.strip())
    if proc.returncode != 0:
        fail(f"text-restraint guardrail failed\n{proc.stdout}")

    # 5e. Fidelity numeric layer: per-style measured scales, material
    # CSS recipe, motion curve, neighbour distinction, checklist;
    # near-duplicate fidelity sections fail (2026-12-19).
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_fidelity.py")],
        capture_output=True, text=True)
    print(proc.stdout.strip())
    if proc.returncode != 0:
        fail(f"fidelity guardrail failed\n{proc.stdout}")

    # 5f. Layout grammar (2026-12-21 Yang): per-style region skeleton,
    # forbidden generic blocks, pairwise skeleton similarity, self-test.
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_layout_grammar.py"),
         "--self-test"], capture_output=True, text=True)
    print(proc.stdout.strip())
    if proc.returncode != 0:
        fail(f"layout-grammar guardrail failed\n{proc.stdout}")

    # 6. GitHub maintenance consistency: count / gallery / version.
    n = len(names)
    count_pats = [r"(\d+)\s*种风格", r"(\d+)\s*种现成", r"现成\s*(\d+)\s*种",
                  r"(\d+)\s*种都在", r"(\d+)种UI风格", r"(\d+) styles",
                  r"Styles-(\d+)", r"%E9%A3%8E%E6%A0%BC-(\d+)"]
    for rel in ("README.md", "README.en.md", "llms.txt", "docs/seo.md"):
        text = (ROOT / rel).read_text(encoding="utf-8")
        if str(n) not in text:
            fail(f"{rel}: current style count {n} not mentioned")
        for line in text.splitlines():
            if "最开始" in line or "started out" in line:
                continue  # historical narrative, explicitly marked
            for pat in count_pats:
                for m in re.finditer(pat, line):
                    if int(m.group(1)) != n:
                        fail(f"{rel}: stale style count {m.group(1)} "
                             f"(registry={n}): {line.strip()[:80]}")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_en = (ROOT / "README.en.md").read_text(encoding="utf-8")
    gallery = {p.stem for p in (ROOT / "docs" / "gallery").glob("*.jpg")}
    if gallery != set(names) | {"overview"}:
        fail(f"gallery mismatch: extra={sorted(gallery - set(names) - {'overview'})} "
             f"missing={sorted(set(names) | {'overview'} - gallery)}")
    for name in names + ["overview"]:
        ref = f"docs/gallery/{name}.jpg"
        if ref not in readme or ref not in readme_en:
            fail(f"gallery {ref} not referenced in both READMEs")
    for shot in ("same-product-6-styles", "three-scenes", "distill-before-after"):
        ref = f"docs/showcase/{shot}.jpg"
        if not (ROOT / ref).is_file():
            fail(f"showcase {ref} missing")
        if ref not in readme or ref not in readme_en:
            fail(f"showcase {ref} not referenced in both READMEs (first screen)")
    llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
    for name in names:
        if name not in llms:
            fail(f"llms.txt: style {name} missing from list")
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        fail(f"VERSION not semver: {version!r}")
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    m = re.search(r"^## (\d+\.\d+\.\d+) - ", changelog, re.M)
    if not m or m.group(1) != version:
        fail(f"CHANGELOG latest {m.group(1) if m else None} != VERSION {version}")
    for rel, text in (("README.md", readme), ("README.en.md", readme_en)):
        if f"v{version}" not in text:
            fail(f"{rel}: highlights version v{version} missing")
    seo = (ROOT / "docs" / "seo.md").read_text(encoding="utf-8")
    topics = re.search(r"## Topics[^\n]*\n\n([^\n]+)", seo)
    topic_list = [t.strip() for t in topics.group(1).split(",")] if topics else []
    if not topic_list or len(topic_list) > 20:
        fail(f"docs/seo.md topics must be 1-20, got {len(topic_list)}")
    if not (ROOT / "MAINTENANCE.md").is_file():
        fail("MAINTENANCE.md missing (unified-update checklist)")
    print(f"maintenance: count={n} gallery/llms/version={version} consistent")

    if failures:
        print(f"\nCI FAILED: {len(failures)} failure(s). Merge forbidden.")
        return 1
    print("\nCI PASSED: definitions, registry, test configs, evidence "
          "(CI mode). Full gate with screenshots still required locally "
          "before delivery.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
