#!/usr/bin/env python3
"""State-machine delivery gate for ymt-ui-style-system.

Usage:
  check_state_machine.py --init macos --out evidence/macos/evidence.json
  check_state_machine.py --style macos --evidence evidence/macos/evidence.json

Exit 0 only when the evidence package proves every state ran, in order,
with this style's own contract values, real evidence files, three-tier
screenshots, a zero-failing contrast report, and a name-hidden verdict.
Any missing/failing item exits non-zero and names the state to return to
(fix_loop -> owning state). Delivery is forbidden on non-zero exit.

Evidence package format (JSON, UTF-8):
{
  "style": "macos",
  "surface": "selector case / page / report ...",
  "states": [
    {"state": "intake", "style": "macos", "verdict": "pass",
     "inputs_used": ["... this style's contract values ..."],
     "outputs_produced": ["... concrete evidence, not placeholders ..."],
     "checked_at_widths": [1180, 768, 390],
     "evidence_files": ["relative/or/absolute/path"]},
    "... brief, reference, layout, components, typography, material,",
    "... icons, motion,",
    {"state": "render", "screenshots": {"1180": "shot-1180.png",
      "768": "shot-768.png", "390": "shot-390.png"},
     "interaction_log": ["clicked ... -> ..."]},
    {"state": "contrast_audit",
     "contrast_report": {"failing_groups": 0, "min_ratio": 4.7,
                         "file": "contrast-report.json"}},
    {"state": "signature_check", "name_hidden_verdict": "...",
     "neighbour_verdict": "...", "donts_audit": ["dont 1: pass - ..."]},
    {"state": "fix_loop", "fix_records": [{"failed_state": "layout",
      "root_cause": "...", "change_made": "...",
      "states_rerun": ["layout", "components"]}]},
    {"state": "deliver", "unchecked_items": ["named plainly, [] if none"]}
  ]
}
Paths resolve relative to the evidence file's directory, then cwd, then
the skill root. Files must exist and be non-empty.
No third-party dependency required: evidence is JSON (stdlib). Style
contracts are read with PyYAML when available, else a text fallback.
"""
import argparse
import json
import re
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
STATES = ["intake", "brief", "reference", "layout", "components",
          "typography", "material", "icons", "motion", "render",
          "contrast_audit", "signature_check", "fix_loop", "deliver"]
WIDTHS = [1180, 768, 390]
CONTRACT_STATES = {"reference", "layout", "components", "typography",
                   "material", "icons", "motion", "signature_check"}
PLACEHOLDER_RE = re.compile(
    r"(TODO|TBD|XXX|placeholder|lorem|待填|待补|填本风格|填原版|填标志性|"
    r"填桌面|填材质|填网格|填正文|同上|复制粘贴|example\.com)", re.I)
GENERIC = ["generic", "same as other styles", "与其它风格相同", "与其它风格雷同"]
# Original 25 styles predate the 2026-12-15 numeric/reference upgrade and are
# grandfathered: they need no reference_source/design_tokens/numericChecks.
# Every style added after them is forced (brand styles included).
GRANDFATHERED = {"macos","linear-dark","notion","stripe","fluent","material",
 "terminal","brutalist","glass","neumorphism","cyberpunk","liquid-glass",
 "retro-newspaper","bauhaus","swiss","memphis","y2k","vaporwave",
 "claymorphism","skeuomorphism","flat-design","art-deco","wabi-sabi",
 "pixel-art","hand-drawn"}
DESIGN_TOKEN_KEYS = ["字号","图标","间距","圆角","hover"]
# Serious-distillation guardrail (2026-12-15): styles distilled before it
# (original 25 + first brand batch) are grandfathered for reference
# evidence; muse and every later style must prove real-interface samples,
# >=2 cross sources, measurement method, side-by-side comparison checklist,
# and inferred values labelled as inferred (never as fact).
REFERENCE_GRANDFATHERED = GRANDFATHERED | {"chatgpt","claude","gemini"}


def load_yaml(path):
    try:
        import yaml
        with open(path, encoding="utf-8") as fh:
            return yaml.safe_load(fh)
    except Exception:
        return None


def registry_styles():
    data = load_yaml(SKILL_ROOT / "styles" / "registry.yaml")
    if isinstance(data, dict) and isinstance(data.get("styles"), list):
        return [s["name"] for s in data["styles"]
                if isinstance(s, dict) and s.get("name")]
    text = (SKILL_ROOT / "styles" / "registry.yaml").read_text(encoding="utf-8")
    return re.findall(r"-\s+name:\s*([a-z0-9-]+)", text)


def distinctive(blob):
    chunks = re.split(r"[\s,，;；:：/()（）\[\]【】'\"=+\-—]+", blob)
    out = [c.strip() for c in chunks
           if len(c.strip()) >= 4 and not PLACEHOLDER_RE.search(c)]
    return sorted(set(out), key=len, reverse=True)[:80]


def contract_terms(style):
    path = SKILL_ROOT / "styles" / f"{style}.yaml"
    if not path.exists():
        return {}
    data = load_yaml(path)
    terms = {}
    if isinstance(data, dict):
        states = ((data.get("execution") or {}).get("states") or {})
        for state, spec in states.items():
            if isinstance(spec, dict):
                blob = " ".join(str(x) for x in
                                (spec.get("in") or []) + (spec.get("out") or []))
                terms[state] = distinctive(blob)
        return terms
    text = path.read_text(encoding="utf-8")
    for state in STATES:
        m = re.search(rf"(?m)^    {state}:\n(.*?)(?=^    [a-z_]+:|\Z)",
                      text, re.S)
        terms[state] = distinctive(m.group(1)) if m else []
    return terms


def as_text(value):
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    return json.dumps(value, ensure_ascii=False)


def resolve_path(raw, evidence_dir):
    p = Path(str(raw)).expanduser()
    cands = [p] if p.is_absolute() else [evidence_dir / p, Path.cwd() / p,
                                          SKILL_ROOT / p]
    for c in cands:
        if c.exists():
            return c
    return cands[0]


class Gate:
    def __init__(self, ci=False):
        self.failures = []
        self.warnings = []
        self.ci = ci
        self.skipped_images = 0

    def fail(self, state, message):
        self.failures.append((state, message))

    def warn(self, state, message):
        self.warnings.append((state, message))

    def report(self, style):
        for state, message in self.warnings:
            print(f"  WARNING [{state}] {message}")
        if not self.failures:
            print(f"PASS: style={style} states={len(STATES)}/{len(STATES)} "
                  f"widths={WIDTHS} contrast failing_groups=0")
            if self.ci:
                # Honest CI wording: screenshots are not in the repo, so
                # CI did NOT verify them. This is not the full gate.
                print(f"CI mode: {self.skipped_images} screenshot/image "
                      "file(s) not in repo, existence NOT verified in CI. "
                      "All other checks ran. Full gate (with screenshots) "
                      "must pass locally before delivery.")
            else:
                print("State-machine gate passed. Delivery allowed.")
            return 0
        print(f"FAIL: style={style} - delivery FORBIDDEN "
              f"({len(self.failures)} failure(s))")
        seen = []
        for state, message in self.failures:
            print(f"  [{state}] {message}")
            if state not in seen:
                seen.append(state)
        print("Return via fix_loop to owning state(s), in order: "
              + " -> ".join(s for s in STATES if s in seen)
              + "; rerun each owning state and all downstream states "
                "with new evidence, then re-run this checker.")
        return 1


IMAGE_RE = re.compile(r"\.(png|jpe?g|webp)$", re.I)


def check_file(gate, state, raw, evidence_dir, label):
    if not raw or not str(raw).strip():
        gate.fail(state, f"{label}: path missing")
        return
    if gate.ci and IMAGE_RE.search(str(raw)):
        # Screenshots are deliberately not committed (binary, large).
        # CI still requires the path to be recorded (checked by caller
        # for screenshots), but cannot verify the file exists.
        gate.skipped_images += 1
        return
    p = resolve_path(raw, evidence_dir)
    if not p.is_file():
        gate.fail(state, f"{label}: evidence file does not exist: {raw}")
    elif p.stat().st_size == 0:
        gate.fail(state, f"{label}: evidence file is empty: {raw}")


def check(style, evidence_path, ci=False):
    gate = Gate(ci=ci)
    styles = registry_styles()
    if style not in styles:
        gate.fail("intake", f"style '{style}' not in registry {styles}")
        return gate.report(style)
    ep = Path(evidence_path).expanduser()
    if not ep.is_file():
        gate.fail("intake", f"evidence package does not exist: {evidence_path}")
        return gate.report(style)
    try:
        pkg = json.loads(ep.read_text(encoding="utf-8"))
    except Exception as exc:
        gate.fail("intake", f"evidence package is not valid JSON: {exc}")
        return gate.report(style)
    evidence_dir = ep.resolve().parent
    if pkg.get("style") != style:
        gate.fail("intake",
                  f"package style {pkg.get('style')!r} != --style {style!r}")
    records = pkg.get("states")
    if not isinstance(records, list):
        gate.fail("intake", "package has no 'states' list")
        return gate.report(style)
    names = [r.get("state") if isinstance(r, dict) else None for r in records]
    if names != STATES:
        gate.fail("intake",
                  f"states must be exactly the 14 in order {STATES}; got {names}")
    by_state = {r.get("state"): r for r in records if isinstance(r, dict)}
    terms = contract_terms(style)
    outputs_by_state = {}
    for state in STATES:
        rec = by_state.get(state)
        if rec is None:
            gate.fail(state, "missing evidence record (state never ran)")
            continue
        if rec.get("style") != style:
            gate.fail(state, f"record style {rec.get('style')!r} != {style!r}")
        if rec.get("verdict") != "pass":
            gate.fail(state, f"verdict is {rec.get('verdict')!r}, not 'pass'; "
                             "enter fix_loop and rerun this state")
        inputs = rec.get("inputs_used")
        outputs = rec.get("outputs_produced")
        if not isinstance(inputs, list) or not [x for x in inputs if str(x).strip()]:
            gate.fail(state, "inputs_used missing/empty")
        if not isinstance(outputs, list) or not [x for x in outputs if str(x).strip()]:
            gate.fail(state, "outputs_produced missing/empty "
                             "(no evidence, no transition)")
        blob = as_text(inputs) + "\n" + as_text(outputs)
        outputs_by_state[state] = as_text(outputs).strip()
        if PLACEHOLDER_RE.search(blob):
            gate.fail(state, "inputs/outputs contain placeholder/template text")
        if state in CONTRACT_STATES:
            for phrase in GENERIC:
                if phrase in blob:
                    gate.fail(state, f"generic/copied wording detected: {phrase!r}")
            wanted = terms.get(state) or []
            hits = [t for t in wanted if t in blob]
            if wanted and len(hits) < 2:
                gate.fail(state, "evidence does not reference this style's own "
                                 f"contract values (matched {len(hits)} "
                                 f"distinctive term(s), need >=2; "
                                 f"e.g. {wanted[:4]}) - generic output fails")
        widths = rec.get("checked_at_widths")
        if state in ("layout", "render", "contrast_audit",
                     "signature_check", "deliver"):
            if not isinstance(widths, list) or sorted(widths) != sorted(WIDTHS):
                gate.fail(state, f"checked_at_widths must be {WIDTHS}; got {widths}")
        for raw in rec.get("evidence_files") or []:
            check_file(gate, state, raw, evidence_dir, "evidence_files")
    seen = {}
    for state, text in outputs_by_state.items():
        if text and text in seen:
            gate.fail(state, f"outputs_produced identical to state "
                             f"'{seen[text]}' (copied/generic evidence)")
        elif text:
            seen[text] = state
    rec = by_state.get("render") or {}
    shots = rec.get("screenshots") or {}
    for w in WIDTHS:
        raw = shots.get(str(w)) or shots.get(w)
        if not raw:
            gate.fail("render", f"screenshot_{w} missing")
        else:
            if not re.search(r"\.(png|jpe?g|webp)$", str(raw), re.I):
                gate.fail("render", f"screenshot_{w} is not an image path: {raw}")
            check_file(gate, "render", raw, evidence_dir, f"screenshot_{w}")
    log = rec.get("interaction_log")
    if not isinstance(log, list) or not [x for x in log if str(x).strip()]:
        gate.fail("render", "interaction_log missing/empty (interactions must "
                            "be exercised, not code-inspected)")
    rec = by_state.get("contrast_audit") or {}
    report = rec.get("contrast_report") or {}
    if report.get("failing_groups") != 0:
        gate.fail("contrast_audit", "contrast_report.failing_groups must be 0; "
                                    f"got {report.get('failing_groups')!r}")
    ratio = report.get("min_ratio")
    if not isinstance(ratio, (int, float)) or ratio < 4.5:
        gate.fail("contrast_audit", "contrast_report.min_ratio must be a "
                                    f"number >=4.5; got {ratio!r}")
    if report.get("file"):
        check_file(gate, "contrast_audit", report["file"], evidence_dir,
                   "contrast_report.file")
    rec = by_state.get("signature_check") or {}
    for field in ("name_hidden_verdict", "neighbour_verdict"):
        if not str(rec.get(field) or "").strip():
            gate.fail("signature_check", f"{field} missing/empty")
    donts = rec.get("donts_audit")
    if not isinstance(donts, list) or not [x for x in donts if str(x).strip()]:
        gate.fail("signature_check", "donts_audit missing/empty")
    rec = by_state.get("fix_loop") or {}
    fixes = rec.get("fix_records")
    if not isinstance(fixes, list):
        gate.fail("fix_loop", "fix_records missing (use [] only if no gate "
                              "ever failed, and say so in outputs_produced)")
    else:
        for i, fix in enumerate(fixes):
            if not isinstance(fix, dict):
                gate.fail("fix_loop", f"fix_records[{i}] is not an object")
                continue
            for field in ("failed_state", "root_cause", "change_made",
                          "states_rerun"):
                if not fix.get(field):
                    gate.fail("fix_loop", f"fix_records[{i}].{field} missing")
            if fix.get("failed_state") not in STATES:
                gate.fail("fix_loop", f"fix_records[{i}].failed_state "
                                      f"{fix.get('failed_state')!r} is not a state")
    rec = by_state.get("deliver") or {}
    if "unchecked_items" not in rec or not isinstance(rec["unchecked_items"], list):
        gate.fail("deliver", "unchecked_items missing (name unchecked items "
                             "plainly; [] only if truly none)")
    else:
        # Unchecked items no longer pass by being named: each needs a
        # recorded user waiver (waivable items only). A must-verify item
        # left unchecked, or a waivable item without waiver, fails here.
        waivers = rec.get("waivers") or []
        for item in rec["unchecked_items"]:
            ok = any(isinstance(w, dict) and w.get("item") == item
                     and str(w.get("waived_by") or "").strip()
                     and str(w.get("reason") or "").strip()
                     for w in waivers)
            if not ok:
                gate.fail("deliver",
                          f"unchecked item without user waiver: {item!r} "
                          "(verify it via tests/, or record "
                          "deliver.waivers[{item,waived_by,reason}] with "
                          "explicit user approval)")
    # Frontend test suite is part of the gate: delivery requires a
    # test-results.json from tests/run.mjs with zero failures.
    tr = rec.get("test_results")
    if not isinstance(tr, dict) or not tr.get("file"):
        gate.fail("deliver", "test_results missing: run "
                             "tests/run.mjs --style " + style +
                             " and record deliver.test_results{file,total,"
                             "passed,failed}")
    else:
        check_file(gate, "deliver", tr["file"], evidence_dir, "test_results.file")
        tp = resolve_path(tr["file"], evidence_dir)
        if tp.is_file():
            try:
                data = json.loads(tp.read_text(encoding="utf-8"))
            except Exception as exc:
                gate.fail("deliver", f"test_results file is not JSON: {exc}")
                data = {}
            if data.get("style") != style:
                gate.fail("deliver", f"test_results style "
                                     f"{data.get('style')!r} != {style!r}")
            if not data.get("total") or data.get("failed") != 0 or \
                    data.get("passed") != data.get("total"):
                gate.fail("deliver",
                          f"frontend tests not all passing: "
                          f"passed={data.get('passed')}/{data.get('total')} "
                          f"failed={data.get('failed')}; fix via fix_loop "
                          "and rerun tests/run.mjs")
            for field in ("total", "passed", "failed"):
                if tr.get(field) != data.get(field):
                    gate.fail("deliver",
                              f"test_results.{field}={tr.get(field)!r} "
                              f"does not match test file {data.get(field)!r}")
    # 2026-12-15 upgrade: new styles must prove researched reference +
    # numeric design tokens + numeric test assertions. Grandfathered
    # original 25 skip this (no retroactive CI breakage).
    if style not in GRANDFATHERED:
        spec = load_yaml(SKILL_ROOT / "styles" / f"{style}.yaml") or {}
        src = str(spec.get("reference_source") or "")
        if not src or not re.search(r"20\d\d-\d\d", src):
            gate.fail("reference", "reference_source missing or without "
                      "check date (YYYY-MM): research the product's "
                      "current interface first, record source + date")
        # Serious distillation: real sample + cross sources + measurement
        # + comparison checklist + inferred labelling (muse onwards).
        if style not in REFERENCE_GRANDFATHERED:
            rev = spec.get("reference_evidence") or {}
            samples = rev.get("samples") or []
            if not samples:
                gate.fail("reference", "reference_evidence.samples missing: "
                          "distillation requires a real-interface screenshot "
                          "sample (user or official) saved under "
                          "evidence/<style>/reference/")
            for sp in samples:
                check_file(gate, "reference", str(sp), evidence_dir,
                           "reference sample")
            sources = rev.get("sources") or []
            if len([x for x in sources if str(x).strip()]) < 2:
                gate.fail("reference", "reference_evidence.sources must "
                          "cross-check >=2 sources (official/store/report/"
                          "local docs); single-source distillation = fail")
            if not str(rev.get("measurement") or "").strip():
                gate.fail("reference", "reference_evidence.measurement "
                          "missing: record how numbers were measured "
                          "against the sample")
            comp = str(rev.get("comparison") or "")
            if not comp:
                gate.fail("reference", "reference_evidence.comparison "
                          "missing: side-by-side sample-vs-case checklist "
                          "(bubble colour/radius/topbar/bottombar/composer)")
            else:
                check_file(gate, "reference", comp, evidence_dir,
                           "comparison checklist")
            if "推定" not in str(rev.get("inferred") or "") and \
                    not rev.get("inferred"):
                gate.fail("reference", "reference_evidence.inferred "
                          "missing: values that could not be verified must "
                          "be labelled 推定, never presented as fact")
            # Sample-collection guardrail (2026-12-15): manifest with
            # provenance per sample + coverage thresholds or named gaps.
            man = str(rev.get("sample_manifest") or "")
            if not man:
                gate.fail("reference", "reference_evidence.sample_manifest "
                          "missing: collect real-interface samples web-wide "
                          "before distilling (official/store/posts/reviews/"
                          "user shots/changelog), list provenance+date+"
                          "version per sample")
            else:
                check_file(gate, "reference", man, evidence_dir,
                           "sample manifest")
                mp = evidence_dir / man
                if mp.exists():
                    mt = mp.read_text(encoding="utf-8", errors="ignore")
                    for kw in ("桌面", "手机", "空", "有字", "生成中"):
                        if kw not in mt:
                            gate.fail("reference", f"sample manifest "
                                      f"missing coverage {kw}: need "
                                      "desktop+mobile, empty/typed/"
                                      "generating, two pages, or named gap")
                    if "http" not in mt and "用户截图" not in mt:
                        gate.fail("reference", "sample manifest has no "
                                  "provenance URL or user-screenshot source")
                    if len(samples) < 4 and "缺口" not in mt:
                        gate.fail("reference", "samples <4 without named "
                                  "缺口: thresholds unmet, do not distil")
            # Text-density distillation (2026-12-17): measurement must
            # record the original's first-screen chars / label lengths
            # / explanation lines / icon:text ratio / whitespace share.
            meas_td = str(rev.get("measurement") or "")
            for kw in ("首屏可见字数", "说明行数", "图标:文字", "留白占比"):
                if kw not in meas_td:
                    gate.fail("reference", "measurement must record text "
                              f"density of the original ({kw} missing): "
                              "first-screen chars, label lengths, "
                              "explanation lines, icon:text ratio, "
                              "whitespace share; a style that explains "
                              "itself in words failed distillation")
                    break
            if "线宽" not in str(rev.get("measurement") or ""):
                gate.fail("reference", "measurement must record icon "
                          "线宽+尺寸+图标文字比例 measured on samples; "
                          "scaled-down icons with thick lines = fail")
            # Icon stroke tiers (2026-12-15, muse phone/gift too thick at
            # small size): measurement + icon_system must state tiered
            # stroke widths and a stroke/glyph ratio cap.
            meas = str(rev.get("measurement") or "")
            if "线宽分档" not in meas or "比例" not in meas:
                gate.fail("reference", "measurement must record icon "
                          "线宽分档+线宽/字形比例上限 (stroke tiers by "
                          "render size, smaller = thinner); one stroke "
                          "width for all sizes = fail")
        raw_dt = spec.get("design_tokens")
        # Tiered guardrail (2026-12-15): desktop numbers must not be
        # scaled into mobile. design_tokens must be {desktop, mobile}.
        if not isinstance(raw_dt, dict) or not raw_dt.get("desktop") \
                or not raw_dt.get("mobile"):
            gate.fail("reference", "design_tokens must be tiered "
                      "{desktop: ..., mobile: ...} with separate numeric "
                      "values; desktop values scaled into mobile = fail")
            dt = str(raw_dt or "")
            mob = ""
        else:
            dt = str(raw_dt.get("desktop")) + " " + str(raw_dt.get("mobile"))
            mob = str(raw_dt.get("mobile"))
        missing = [k for k in DESIGN_TOKEN_KEYS if k not in dt]
        if missing or len(re.findall(r"\d+(?:\.\d+)?px", dt)) < 8:
            gate.fail("reference", "design_tokens incomplete: need numeric "
                      f"字号/图标/间距/圆角/hover values (>=8 px values); "
                      f"missing keys={missing}")
        # Mobile detail ranges: composer/send/arrow/body/title/line-height.
        def _num(pat, s):
            m = re.search(pat, s)
            return float(m.group(1)) if m else None
        detail_missing = [k for k in ("输入框高", "发送钮", "箭头", "边距",
                                      "行高") if k not in mob]
        if detail_missing:
            gate.fail("reference", "design_tokens.mobile missing detail "
                      f"values {detail_missing}: need 输入框高/发送钮视觉直径"
                      "+命中区/箭头图标/边距/行高 numeric values")
        checks = [
            ("mobile body font", _num(r"正文(\d+(?:\.\d+)?)px", mob),
             lambda v: 15 <= v <= 16, "15-16px"),
            ("mobile title font", _num(r"大标题(\d+(?:\.\d+)?)px", mob),
             lambda v: v <= 28, "<=28px"),
            ("mobile line-height", _num(r"行高(\d+(?:\.\d+)?)", mob),
             lambda v: v >= 1.6, ">=1.6"),
            ("mobile margin", _num(r"边距(\d+(?:\.\d+)?)px", mob),
             lambda v: 14 <= v <= 20, "14-20px"),
            ("composer height", _num(r"输入框高(\d+(?:\.\d+)?)px", mob),
             lambda v: 48 <= v <= 72, "48-72px"),
            ("send visual diameter",
             _num(r"发送钮视觉(\d+(?:\.\d+)?)px", mob),
             lambda v: 28 <= v <= 40, "28-40px visual (hit area >=44)"),
            ("send hit area", _num(r"命中(\d+(?:\.\d+)?)px", mob),
             lambda v: v >= 44, ">=44px"),
            ("arrow icon", _num(r"箭头(\d+(?:\.\d+)?)px", mob),
             lambda v: 12 <= v <= 22, "12-22px visible arrow SVG"),
        ]
        for label, val, ok, want in checks:
            if val is None or not ok(val):
                gate.fail("reference", f"design_tokens.mobile {label}="
                          f"{val} outside guardrail range {want}")
        # Icon guardrail (2026-12-15): brand icons must not be same-shape.
        icon_sys = str(spec.get("icon_system") or "")
        for kw in ("线宽", "端点", "特征"):
            if kw not in icon_sys or not ("描边" in icon_sys or "填充" in icon_sys):
                gate.fail("icons", f"icon_system must state 线宽/端点/描边或填充/特征形状; missing {kw}")
                break
        send_path = str(spec.get("send_icon_path") or "").strip()
        if not send_path:
            gate.fail("icons", "send_icon_path missing: record the send icon SVG path")
        else:
            for other in ("chatgpt", "claude", "gemini"):
                if other == style:
                    continue
                op = SKILL_ROOT / "styles" / f"{other}.yaml"
                if op.is_file():
                    ospec = load_yaml(op) or {}
                    opath = str(ospec.get("send_icon_path") or "").strip()
                    if opath and opath == send_path:
                        gate.fail("icons", f"send icon same shape as {other} (identical path, colour-only diff = fail)")
        # Send-control signature fingerprint: colour-only diff = same mould.
        ctrl = str(spec.get("send_control") or "")
        for kw in ("形状", "视觉直径", "空态", "有字态", "生成中态", "线宽", "比例", "出现时机"):
            if kw not in ctrl:
                gate.fail("icons", f"send_control signature missing {kw} (shape/diameter/three states/line width/ratio/timing required)")
                break
        def _fp(c):
            # fingerprint without colours: shape+diameter+line width+ratio+timing
            return re.sub(r"#[0-9a-fA-F]{3,8}|黑圆|陶土[^,;]*|蓝圆|灰圆|白箭头|白方块", "", c)
        if ctrl:
            for other in ("chatgpt", "claude", "gemini"):
                if other == style: continue
                op = SKILL_ROOT / "styles" / f"{other}.yaml"
                if op.is_file():
                    octrl = str((load_yaml(op) or {}).get("send_control") or "")
                    if octrl and _fp(ctrl) == _fp(octrl):
                        gate.fail("icons", f"send control same mould as {other} (only colour differs)")
        cfgp = SKILL_ROOT / "tests" / "styles" / f"{style}.json"
        try:
            cfg = json.loads(cfgp.read_text(encoding="utf-8"))
        except Exception:
            cfg = {}
        ncs = cfg.get("numericChecks") or []
        kinds = {str(n.get("kind") or "") for n in ncs}
        need_kinds = {"send-diameter", "composer-height",
                      "mobile-body-font", "arrow-icon", "icon-distinct", "send-states"}
        if style not in REFERENCE_GRANDFATHERED:
            # muse onwards: executable stroke-ratio assertion + tiered
            # icon_system (older styles grandfathered, CI unbroken).
            need_kinds = need_kinds | {"icon-stroke-ratio"}
            if "分档" not in icon_sys or "比例" not in icon_sys:
                gate.fail("icons", "icon_system must state 线宽分档 "
                          "(stroke tiers by render size) + 线宽/字形比例"
                          "上限; small icons keeping large-tier stroke "
                          "= fail")
        if not need_kinds.issubset(kinds):
            gate.fail("render", "numericChecks must include kinds "
                      f"{sorted(need_kinds)} measured at 390; "
                      f"missing {sorted(need_kinds - kinds)}")
        if len(ncs) < 3:
            gate.fail("render", f"numericChecks in tests/styles/{style}.json "
                      f"must be >=3 (assert design numbers really apply); "
                      f"got {len(ncs)}")
        else:
            trp = resolve_path((rec.get("test_results") or {}).get("file",""),
                               evidence_dir)
            if trp.is_file():
                try:
                    data = json.loads(trp.read_text(encoding="utf-8"))
                    numeric_pass = [r for r in data.get("results", [])
                                    if str(r.get("id","")).startswith("numeric-")
                                    and r.get("pass")]
                    if len(numeric_pass) < 6:
                        gate.fail("render", "test results lack >=6 passing "
                                  "numeric-* cases (design numbers not "
                                  "proven in computed styles)")
                except Exception:
                    pass
    # Motion guardrail (2026-12-15): ALL styles must prove animation
    # process + interaction states + perf + regression, not just declare
    # transitions. Promotion completed for all 29 styles; motion
    # grandfather list is empty (reference/design-token grandfathering
    # above is a separate, older rule and remains).
    cfgp2 = SKILL_ROOT / "tests" / "styles" / f"{style}.json"
    try:
        cfg2 = json.loads(cfgp2.read_text(encoding="utf-8"))
    except Exception:
        cfg2 = {}
    if True:  # motion guardrail: no grandfathering, every style enforced
        mcs = cfg2.get("motionChecks") or []
        if len(mcs) < 2:
            gate.fail("motion", "motionChecks must be >=2 (signature + "
                      "state-switch animation, per-frame sampled)")
        for mc in mcs:
            if not str(mc.get("source") or "").strip():
                gate.fail("motion", f"motionCheck {mc.get('name')!r} "
                          "missing source (sample measurement or 推定)")
            if not (mc.get("expect") or {}).get("durationMs"):
                gate.fail("motion", f"motionCheck {mc.get('name')!r} "
                          "missing expect.durationMs measured range")
        matrix = cfg2.get("interactionMatrix") or []
        if len(matrix) < 3:
            gate.fail("components", "interactionMatrix must cover >=3 "
                      "controls with declared states really operated")
        if not cfg2.get("perfBudget"):
            gate.fail("motion", "perfBudget missing (long-frame budget)")
        elif cfg2["perfBudget"].get("maxLongFrameMs", 0) > 250 and \
                not str(cfg2["perfBudget"].get("reason") or "").strip():
            gate.fail("motion", "perfBudget loosened without reason")
        for fname, label in (("motion-samples.json", "motion samples"),
                             ("interaction-matrix.json", "interaction matrix"),
                             ("regression/baseline.json", "regression baseline")):
            check_file(gate, "motion", fname, evidence_dir, label)
        trp2 = resolve_path((rec.get("test_results") or {}).get("file", ""),
                            evidence_dir)
        if trp2.is_file():
            try:
                data2 = json.loads(trp2.read_text(encoding="utf-8"))
                ids = [r.get("id", "") for r in data2.get("results", [])
                       if r.get("pass")]
                for prefix, label in (("motion-", "motion sampling"),
                                      ("matrix-", "interaction matrix")):
                    if not any(i.startswith(prefix) for i in ids):
                        gate.fail("motion", f"test results lack passing "
                                  f"{label} cases ({prefix}*)")
            except Exception:
                pass
    # Table/layout guardrail (2026-12-16): ALL 29 styles, no
    # grandfathering. A squeezed column becomes one-character-per-line
    # vertical text and passes overflow checks; column floors + scroll
    # + phone labelled cards + measured table cases + recorded visual
    # inspection of all three tiers are mandatory. Test-green never
    # substitutes for opening the screenshots and looking.
    spec_t = load_yaml(SKILL_ROOT / "styles" / f"{style}.yaml") or {}
    trules = spec_t.get("table_rules")
    trules_text = as_text(trules)
    if not trules_text.strip():
        gate.fail("layout", "table_rules missing: every style must define "
                  "column floors / tablet collapse / phone cards")
    else:
        for num, label in (("180", "title column floor 180px"),
                           ("96", "text column floor 96px"),
                           ("72", "short-field floor 72px")):
            if num not in trules_text:
                gate.fail("layout", f"table_rules missing {label}")
        for kw, label in (("横滚", "scroll preserves column width"),
                          ("卡片", "phone labelled cards"),
                          ("标签", "phone field labels"),
                          ("侧栏", "tablet sidebar collapse"),
                          ("底部栏", "mobile sidebar becomes top+bottom bars"),
                          ("滚动条", "always-visible scrollbar for hidden columns"),
                          ("省略号", "max column width with ellipsis"),
                          ("气泡", "hover/click bubble shows full cell text")):
            if kw not in trules_text:
                gate.fail("layout", f"table_rules missing {label} ({kw})")
    vi = rec.get("visual_inspection") or {}
    for w in WIDTHS:
        entry = vi.get(str(w)) or vi.get(w) or {}
        if entry.get("verdict") != "pass" or \
                not str(entry.get("notes") or "").strip() or \
                "TODO" in str(entry.get("notes") or ""):
            gate.fail("render", f"visual_inspection[{w}] missing: open the "
                      f"{w}px screenshot, look at it, record "
                      "deliver.visual_inspection{width:{verdict:pass,"
                      "notes}} — test-green is not eyeballing")
        if entry.get("screenshot"):
            check_file(gate, "render", entry["screenshot"], evidence_dir,
                       f"visual_inspection[{w}].screenshot")
    trp3 = resolve_path((rec.get("test_results") or {}).get("file", ""),
                        evidence_dir)
    if trp3.is_file():
        try:
            data3 = json.loads(trp3.read_text(encoding="utf-8"))
            ids3 = [r.get("id", "") for r in data3.get("results", [])
                    if r.get("pass")]
            for need in ("table-layout-1180", "table-layout-768",
                         "table-layout-390", "table-icons-cross-tier",
                         "mobile-top-bottom-bar", "md-table-layout-1180",
                         "md-table-layout-768", "md-table-layout-390",
                         "table-overflow-768",
                         "floating-bubble-overflow-390"):
                if need not in ids3:
                    gate.fail("layout", f"test results lack passing {need} "
                              "(vertical-text/column-floor/row-height/"
                              "occlusion guardrail not proven)")
        except Exception:
            pass
    # Text-restraint guardrail (2026-12-17, Yang): originals carry
    # meaning by icons/interaction/habit, not explanatory text. Every
    # style definition must carry a differentiated text_restraint
    # budget (all 29, no grandfathering for the field), and fresh
    # frontend test results must contain passing text-restraint-1180/
    # 390 cases measured against that budget.
    #
    # TRANSITION RULE for old evidence (written, not silent): test
    # results recorded before 2026-12-17 predate the text-restraint
    # cases, so they cannot contain the new ids. Such evidence passes
    # with a printed WARNING naming the gap — it is NOT treated as
    # measured. Any test run on/after 2026-12-17 (ranAt in
    # test-results.json) missing either id FAILS. Styles are brought
    # under the new cases by re-running tests/run.mjs for that style
    # (chatgpt/muse/macos re-run 2026-12-17); the remaining styles'
    # next re-run must include them, and their WARNINGs stay visible
    # in checker/CI output until then.
    spec_tr = load_yaml(SKILL_ROOT / "styles" / f"{style}.yaml") or {}
    tr = spec_tr.get("text_restraint")
    tr_text = as_text(tr)
    if not isinstance(tr, dict) or not tr_text.strip():
        gate.fail("layout", "text_restraint missing: every style must "
                  "define its text-density budget (profile/first-screen "
                  "chars/label+card limits/explanation limit/icon-over-"
                  "text/whitespace floor), differentiated by the "
                  "original's character")
    else:
        for kw, label in (("首屏", "first-screen budget"),
                          ("桌面1180", "desktop budget"),
                          ("手机390", "phone budget"),
                          ("标签/按钮", "label/button limit"),
                          ("卡片描述", "card description limit"),
                          ("说明段", "explanation limit"),
                          ("长说明块", "long-block allowance"),
                          ("元解释", "meta-explanation ban"),
                          ("图标代替文字", "icon-over-text rule"),
                          ("留白", "whitespace floor"),
                          ("text-restraint-1180", "guardrail test id")):
            if kw not in tr_text:
                gate.fail("layout", f"text_restraint missing {label} ({kw})")
        m = re.search(r"桌面1180≤(\d+)字,手机390≤(\d+)字", tr_text)
        if not m:
            gate.fail("layout", "text_restraint first_screen_budget not "
                      "parseable as 桌面1180≤N字,手机390≤N字 (tests "
                      "measure against these numbers)")
        elif not (200 <= int(m.group(1)) <= 450
                  and 100 <= int(m.group(2)) <= 220):
            gate.fail("layout", f"text_restraint budget {m.groups()} "
                      "outside sane range desktop 200-450 / phone "
                      "100-220 (2026-12-17 measured 182-325 / 76-152)")
        m = re.search(r"标签/按钮≤(\d+)字", tr_text)
        if not m or not (8 <= int(m.group(1)) <= 16):
            gate.fail("layout", "text_restraint label limit missing or "
                      "outside 8-16 chars")
        m = re.search(r"桌面留白≥(\d+)%,手机留白≥(\d+)%", tr_text)
        if not m or not (70 <= int(m.group(1)) <= 95
                         and 60 <= int(m.group(2)) <= 95):
            gate.fail("layout", "text_restraint whitespace floor "
                      "missing/not parseable as 桌面留白≥N%,手机留白≥N%")
        profile = str(tr.get("profile") or "").strip()
        if len(profile) < 12:
            gate.fail("layout", "text_restraint.profile missing/too "
                      "thin: state this original's text character")
        else:
            for other in registry_styles():
                if other == style:
                    continue
                op = SKILL_ROOT / "styles" / f"{other}.yaml"
                if op.is_file():
                    oprof = str(((load_yaml(op) or {})
                                 .get("text_restraint") or {})
                                .get("profile") or "").strip()
                    if oprof and oprof == profile:
                        gate.fail("layout", "text_restraint.profile "
                                  f"identical to {other} (copied budget "
                                  "set = recoloured skeleton in text)")
                        break
    trp4 = resolve_path((rec.get("test_results") or {}).get("file", ""),
                        evidence_dir)
    if trp4.is_file():
        try:
            data4 = json.loads(trp4.read_text(encoding="utf-8"))
            ids4 = [r.get("id", "") for r in data4.get("results", [])
                    if r.get("pass")]
            ran_at = str(data4.get("ranAt") or "")
            missing_tr = [i for i in ("text-restraint-1180",
                                      "text-restraint-390")
                          if i not in ids4]
            if missing_tr and ran_at >= "2026-12-17":
                gate.fail("layout", f"test results (ranAt={ran_at}) "
                          f"lack passing {missing_tr} (first-screen "
                          "text restraint not proven)")
            elif missing_tr:
                gate.warn("layout", f"test results predate text-"
                          f"restraint guardrail (ranAt={ran_at or '?'}, "
                          f"missing {missing_tr}): NOT measured, "
                          "transition rule applies — re-run "
                          "tests/run.mjs for this style; any run "
                          "on/after 2026-12-17 without them fails")
        except Exception:
            pass
    return gate.report(style)


def init_template(style, out_path):
    styles = registry_styles()
    if style not in styles:
        print(f"FAIL: style '{style}' not in registry {styles}", file=sys.stderr)
        return 1
    terms = contract_terms(style)
    records = []
    for state in STATES:
        rec = {
            "state": state, "style": style, "verdict": "pass",
            "inputs_used": [f"TODO_FILL: quote {style} contract inputs for "
                            f"{state} (distinctive terms e.g. "
                            f"{(terms.get(state) or [])[:4]})"],
            "outputs_produced": [f"TODO_FILL: concrete {state} evidence "
                                 f"for {style}"],
            "checked_at_widths": WIDTHS, "evidence_files": [],
        }
        if state == "render":
            rec["screenshots"] = {str(w): f"screenshot-{w}.png" for w in WIDTHS}
            rec["interaction_log"] = ["TODO_FILL: clicked ... -> ..."]
        if state == "contrast_audit":
            rec["contrast_report"] = {"failing_groups": None,
                                      "min_ratio": None,
                                      "file": "contrast-report.json"}
        if state == "signature_check":
            rec["name_hidden_verdict"] = "TODO_FILL"
            rec["neighbour_verdict"] = "TODO_FILL"
            rec["donts_audit"] = ["TODO_FILL: each dont -> pass/fail + evidence"]
        if state == "fix_loop":
            rec["fix_records"] = []
        if state == "deliver":
            rec["unchecked_items"] = ["TODO_FILL: name unchecked items, "
                                      "or [] if none"]
            rec["waivers"] = []
            rec["test_results"] = {"file": "test-results.json",
                                   "total": None, "passed": None,
                                   "failed": None}
            rec["visual_inspection"] = {
                str(w): {"screenshot": f"test-screenshot-light-{w}.png",
                         "verdict": "TODO_FILL: pass after actually opening "
                                    "and looking",
                         "notes": "TODO_FILL: what you saw at this width "
                                  "(layout/table/icons/occlusion)"}
                for w in WIDTHS}
        records.append(rec)
    pkg = {"style": style, "surface": "TODO_FILL", "states": records}
    out = Path(out_path).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(pkg, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8")
    print(f"Wrote evidence template for {style}: {out}")
    print("Fill every TODO_FILL with real evidence, add the three "
          "screenshots and contrast report, then run:")
    print(f"  {sys.argv[0]} --style {style} --evidence {out}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="State-machine delivery gate for ymt-ui-style-system. "
                    "Exit 0 = delivery allowed; non-zero = forbidden, "
                    "return via fix_loop to the named owning state(s).",
        epilog="Examples:\n"
               "  %(prog)s --init macos --out evidence/macos/evidence.json\n"
               "  %(prog)s --style macos --evidence evidence/macos/evidence.json\n",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--style", help="registry style id, e.g. macos")
    ap.add_argument("--evidence", help="path to evidence package JSON")
    ap.add_argument("--init", metavar="STYLE",
                    help="generate an evidence-package template for STYLE")
    ap.add_argument("--out", help="output path for --init")
    ap.add_argument("--ci", action="store_true",
                    help="CI mode: screenshots/images are not in the repo, "
                         "so skip only their file-existence check (paths "
                         "must still be recorded). Every other check runs. "
                         "CI PASS is not the full delivery gate.")
    args = ap.parse_args(argv)
    if args.init:
        if not args.out:
            ap.error("--init requires --out")
        return init_template(args.init, args.out)
    if not args.style or not args.evidence:
        ap.error("checking requires --style and --evidence (or use --init)")
    return check(args.style, args.evidence, ci=args.ci)


if __name__ == "__main__":
    raise SystemExit(main())
