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
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REQUIRED_FIELDS = [
    "name", "label", "best_for", "keywords", "original_reference",
    "signature_layout", "signature_components", "tokens", "typography",
    "material", "icon_system", "components", "motion", "readability",
    "donts", "acceptance", "execution",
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
        if proc.returncode != 0:
            fail(f"{name}: state-machine CI gate failed\n{proc.stdout}")
    print("evidence: state-machine gate (CI mode, screenshots not in "
          "repo and NOT verified here)")

    if failures:
        print(f"\nCI FAILED: {len(failures)} failure(s). Merge forbidden.")
        return 1
    print("\nCI PASSED: definitions, registry, test configs, evidence "
          "(CI mode). Full gate with screenshots still required locally "
          "before delivery.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
