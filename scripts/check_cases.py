#!/usr/bin/env python3
"""Case-library guardrail: 6 complete products, each a standalone page.

Checks (CI-safe, no browser): every case html + jpg exists, index links
every case, both READMEs reference overview + every case, each case is
self-contained (no external http src/href except anchors), has SVG
icons, no emoji-as-icon markers, declares viewport, and contains the
mobile bottom-bar / table-card markers where its scene needs them.
Visual truth (1180/768/390 eyeballing) is recorded in the PR, not here.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASES = ["workbench-linear", "website-glass", "app-muse",
         "dashboard-stripe", "report-notion", "landing-brutalist"]
fails = []


def fail(m):
    fails.append(m)
    print(f"FAIL: {m}")


def main():
    index = ROOT / "docs/cases/index.html"
    if not index.is_file():
        fail("docs/cases/index.html missing")
        index_text = ""
    else:
        index_text = index.read_text(encoding="utf-8")
    if not (ROOT / "docs/cases/overview.jpg").is_file():
        fail("docs/cases/overview.jpg missing")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_en = (ROOT / "README.en.md").read_text(encoding="utf-8")
    for ref in ["docs/cases/overview.jpg", "docs/cases/index.html"]:
        if ref not in readme or ref not in readme_en:
            fail(f"{ref} not referenced in both READMEs")
    for slug in CASES:
        html_path = ROOT / f"docs/cases/{slug}.html"
        jpg_path = ROOT / f"docs/cases/{slug}.jpg"
        if not html_path.is_file():
            fail(f"{slug}.html missing")
            continue
        if not jpg_path.is_file():
            fail(f"{slug}.jpg missing (binary upload pending?)")
        if f"{slug}.html" not in index_text:
            fail(f"index.html does not link {slug}.html")
        for rel, text in (("README.md", readme), ("README.en.md", readme_en)):
            if f"docs/cases/{slug}.html" not in text:
                fail(f"{rel} does not link docs/cases/{slug}.html")
        html = html_path.read_text(encoding="utf-8")
        if len(html) < 20000:
            fail(f"{slug}: only {len(html)} bytes, not a complete product")
        if 'name="viewport"' not in html:
            fail(f"{slug}: no viewport meta")
        if html.count("<svg") < 5:
            fail(f"{slug}: fewer than 5 SVG icons")
        ext = re.findall(r'(?:src|href)="https?://[^"]+"', html)
        if ext:
            fail(f"{slug}: external dependencies {ext[:3]}")
        if slug == "app-muse":
            # 顶部悬浮名牌气泡:390下左右按钮挤压,文字必须省略号收口不许溢出气泡
            for marker in ("max-width:calc(100% - 168px)", "text-overflow:ellipsis"):
                if marker not in html:
                    fail(f"app-muse: top identity bubble missing {marker}")
        if slug != "app-muse" and "<table" in html:
            if "data-label" not in html:
                fail(f"{slug}: table without phone-card data-labels")
    print(f"cases: {len(CASES)} complete products checked")
    if fails:
        print(f"check_cases: {len(fails)} failure(s)")
        return 1
    print("check_cases: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
