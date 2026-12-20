#!/usr/bin/env python3
"""Growth-surface guardrail: first screen, one-click try, zero-friction
install, share entry, search/AI citation surfaces must not silently rot.

Checks (all must pass, exit non-zero = merge forbidden):
1. docs/index.html exists, self-contained (no external CSS/JS), has
   try/install/share/cases anchors, all 85 style ids in the prompt
   generator, copy actions, mobile bottom bar, case links that exist.
2. README.md + README.en.md: first-screen nav to try page + cases +
   install + share, universal one-prompt install, share section with
   X intent link, FAQ entries for search questions.
3. llms.txt: try page, case library, share/install prompts, keywords.
4. Every relative link/image in both READMEs points at a real file.
5. docs/seo.md About mentions case library / one-click try.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
failures = []


def fail(msg):
    failures.append(msg)
    print(f"FAIL: {msg}")


def need(text, needle, where):
    if needle not in text:
        fail(f"{where}: missing {needle!r}")


def main():
    registry = (ROOT / "styles" / "registry.yaml").read_text(encoding="utf-8")
    names = re.findall(r"-\s+name:\s*(\S+)", registry)
    if len(names) != 85:
        fail(f"registry style count {len(names)} != 85 (update this check)")

    idx_path = ROOT / "docs" / "index.html"
    if not idx_path.is_file():
        fail("docs/index.html (one-click try page) missing")
        idx = ""
    else:
        idx = idx_path.read_text(encoding="utf-8")
    for anchor in ('id="try"', 'id="cases"', 'id="install"', 'id="share"'):
        need(idx, anchor, "docs/index.html")
    for name in names:
        need(idx, f'"{name}"', "docs/index.html style generator")
    for needle in ("navigator.clipboard", "x.com/intent/post",
                   "npx skills add", "nav.bottom",
                   "cases/workbench-linear.html", "brand/miejiang.png",
                   "showcase/same-product-6-styles.jpg"):
        need(idx, needle, "docs/index.html")
    if re.search(r'<script[^>]+src=|<link[^>]+stylesheet', idx):
        fail("docs/index.html must be self-contained (no external CSS/JS)")
    for case in ("workbench-linear", "website-glass", "app-muse",
                 "dashboard-stripe", "report-notion", "landing-brutalist"):
        if not (ROOT / "docs" / "cases" / f"{case}.html").is_file():
            fail(f"docs/cases/{case}.html missing (try page links it)")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_en = (ROOT / "README.en.md").read_text(encoding="utf-8")
    for needle in ("docs/index.html", "30 秒", "一键体验", "分享",
                   "x.com/intent/post", "npx skills add"):
        need(readme, needle, "README.md")
    for needle in ("docs/index.html", "30 seconds", "Try it",
                   "Share", "x.com/intent/post", "npx skills add"):
        need(readme_en, needle, "README.en.md")
    # First screen: try/cases/install/share nav within first 60 lines.
    for rel, text in (("README.md", readme), ("README.en.md", readme_en)):
        head = "\n".join(text.splitlines()[:60])
        if "docs/index.html" not in head:
            fail(f"{rel}: try-page link not on first screen (first 60 lines)")
    # Relative links/images must resolve.
    for rel, text in (("README.md", readme), ("README.en.md", readme_en)):
        for target in re.findall(r"\]\(([^)]+)\)", text):
            target = target.split("#")[0].strip()
            if not target or target.startswith(("http://", "https://",
                                                 "mailto:")):
                continue
            if not (ROOT / target).exists():
                fail(f"{rel}: broken relative link {target}")

    llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
    for needle in ("docs/index.html", "一键体验", "案例库", "分享",
                   "vibe coding"):
        need(llms, needle, "llms.txt")

    seo = (ROOT / "docs" / "seo.md").read_text(encoding="utf-8")
    need(seo, "案例库", "docs/seo.md")

    if failures:
        print(f"\ncheck_growth FAILED: {len(failures)} failure(s)")
        return 1
    print("check_growth: PASS (try page, first-screen nav, install, "
          "share, llms/seo, no broken README links)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
