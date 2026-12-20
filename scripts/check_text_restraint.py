#!/usr/bin/env python3
"""Text-restraint guardrail for all 110 cases in docs/cases/.

Yang's 2026-12-17 criticism: the originals are extremely text-restrained
— icons, interaction and habit carry the meaning, not paragraphs
explaining what every control does. Our cases piled text everywhere
(meta-explanations of the UI itself), raising cognitive load. This
check measures visible text only (script/style/comments/attributes
excluded) and fails on:

1. Total visible characters over the per-case budget. Budgets differ
   by scene: workbench/dashboard (dense tools, still terse), website/
   app/landing (marketing/chat copy is content), report (body text IS
   the content, highest budget). Budgets were set from the measured
   2026-12-17 case text after the text-reduction pass, +~15% headroom:
   they are a ratchet against re-piling text, not a licence to fill.
2. Long explanation blocks: leaf text blocks over the per-case length
   cap (a paragraph explaining the UI). Report body paragraphs are
   content, so its cap/count are higher.
3. Meta-explanation blacklist: visible phrases that explain the UI
   instead of being the content ("点击查看…", "使用说明", "本页面
   展示…", "在这里你可以…", hover/click instructions). Honesty labels
   about data (示例数据/推广链接) are content, not meta-explanation,
   and are not blacklisted.

Usage: python3 scripts/check_text_restraint.py [--cases-dir DIR]
Exit 0 = pass; non-zero = text restraint violated, merge forbidden.
"""
import argparse
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_cases import NEW_CASES, family_of  # noqa: E402

# slug -> (max visible chars, long-block char cap, max long blocks)
# Measured 2026-12-17 (visible chars, whitespace excluded) is recorded
# in the run output; budgets = measured + ~15% headroom, rounded.
# Measured 2026-12-17 visible chars / longest leaf block:
# workbench 322/17, dashboard 353/17, website 584/36, app 1134/72
# (chat bubble = content), landing 1976/90 (agenda/FAQ = content,
# 3 blocks >80), report 3065/124 (body = content).
BUDGETS = {
    "workbench-linear": (400, 40, 1),
    "dashboard-stripe": (430, 40, 1),
    "website-glass": (700, 50, 1),
    "app-muse": (1350, 80, 1),
    "landing-brutalist": (2300, 80, 4),
    "report-notion": (3600, 130, 2),
}

# Generated cases (54): budgets by layout family, set from the
# measured 2026-12-19 generation + ~35% headroom, rounded. Measured
# visible-char ranges: sidebar 248-291, shop 398-413, poster 249-304,
# document 412-428, newspaper 452-481, chat 339-384, mobile 192-223,
# editor 571 (code lines are content), feed 449, terminal 366-388.
# Longest leaf block anywhere was 42 chars (document body = content).
FAMILY_BUDGETS = {
    "sidebar": (400, 40, 1),
    "shop": (560, 40, 1),
    "poster": (420, 40, 1),
    "document": (580, 60, 2),
    "newspaper": (650, 60, 2),
    "chat": (520, 40, 1),
    "mobile": (320, 40, 1),
    "editor": (760, 40, 1),
    "feed": (600, 40, 1),
    "terminal": (520, 40, 1),
}
for _slug in NEW_CASES:
    BUDGETS[_slug] = FAMILY_BUDGETS[family_of(_slug)]

META_PATTERNS = [
    r"点击.{0,8}(查看|打开|切换|进入|展开|收起|关闭|选择|跳转)",
    r"(点|按)(这里|此处|下面|上方|下方|按钮).{0,8}(查看|打开|切换|进入|展开)",
    r"通过点击",
    r"使用说明|操作说明|功能介绍|使用方法|操作指南|如何使用|使用教程",
    r"(本页面|这个页面|此页面|本界面|这个界面|本案例|这个案例|本页).{0,14}(展示|演示|介绍|说明|用于|可以|支持)",
    r"在这里(你)?可以",
    r"支持.{0,12}功能",
    r"(鼠标)?悬停.{0,6}(查看|显示|展开)|长按.{0,6}(查看|打开)",
    r"功能(说明|介绍|演示)[:：]",
    r"(?i)click (here )?to (view|open|see|switch)",
    r"(?i)hover to (view|see|reveal)",
    r"(?i)this (page|case|demo) (shows|demonstrates|is)",
    r"(?i)how to use",
]
META_RE = [re.compile(p) for p in META_PATTERNS]

SKIP_TAGS = {"script", "style", "noscript", "svg", "head", "title"}
BLOCK_TAGS = {"p", "li", "h1", "h2", "h3", "h4", "h5", "td", "th",
              "blockquote", "figcaption", "button", "a", "label",
              "div", "span"}


class Node:
    __slots__ = ("tag", "children", "text")

    def __init__(self, tag):
        self.tag = tag
        self.children = []
        self.text = []


class TreeParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("root")
        self.stack = [self.root]
        self.skip_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in SKIP_TAGS:
            self.skip_depth += 1
            return
        if self.skip_depth:
            return
        node = Node(tag)
        self.stack[-1].children.append(node)
        if tag not in ("br", "img", "input", "hr", "meta", "link"):
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in SKIP_TAGS:
            self.skip_depth = max(0, self.skip_depth - 1)
            return
        if self.skip_depth:
            return
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if not self.skip_depth and data.strip():
            self.stack[-1].text.append(data)


def node_text(node):
    parts = list(node.text)
    for child in node.children:
        parts.append(node_text(child))
    return " ".join(parts)


def leaf_blocks(node, out):
    """Text blocks with no block-level descendant (avoid double count)."""
    def has_block_desc(n):
        return any(c.tag in BLOCK_TAGS or has_block_desc(c)
                   for c in n.children)
    if node.tag in BLOCK_TAGS and not has_block_desc(node):
        text = re.sub(r"\s+", " ", node_text(node)).strip()
        if text:
            out.append(text)
        return
    for child in node.children:
        leaf_blocks(child, out)


def measure(html):
    parser = TreeParser()
    parser.feed(html)
    blocks = []
    leaf_blocks(parser.root, blocks)
    # Visible chars: all text nodes, whitespace excluded. Sum of leaf
    # blocks can miss text in non-block containers, so count from tree.
    all_text = re.sub(r"\s+", "", node_text(parser.root))
    return len(all_text), blocks


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cases-dir", default=str(ROOT / "docs" / "cases"),
                    help="directory holding the 60 case html files")
    args = ap.parse_args()
    cases_dir = Path(args.cases_dir)
    fails = []
    for slug, (max_chars, block_cap, max_long) in BUDGETS.items():
        path = cases_dir / f"{slug}.html"
        if not path.is_file():
            fails.append(f"{slug}.html missing")
            print(f"FAIL {slug}: file missing")
            continue
        chars, blocks = measure(path.read_text(encoding="utf-8"))
        long_blocks = [b for b in blocks
                       if len(re.sub(r"\s+", "", b)) > block_cap]
        meta_hits = []
        for block in blocks:
            for pat in META_RE:
                m = pat.search(block)
                if m:
                    meta_hits.append(f"{m.group(0)!r} in {block[:40]!r}")
                    break
        status = []
        if chars > max_chars:
            status.append(f"visible chars {chars} > budget {max_chars}")
        if len(long_blocks) > max_long:
            status.append(
                f"long blocks (>{block_cap} chars) {len(long_blocks)} "
                f"> max {max_long}: "
                + " | ".join(b[:40] for b in long_blocks[:3]))
        if meta_hits:
            status.append("meta-explanation: " + " | ".join(meta_hits[:3]))
        print(f"{slug}: chars={chars}/{max_chars} "
              f"longBlocks={len(long_blocks)}/{max_long} "
              f"(cap {block_cap}) meta={len(meta_hits)}"
              + (" FAIL " + "; ".join(status) if status else " ok"))
        fails.extend(f"{slug}: {s}" for s in status)
    if fails:
        print(f"check_text_restraint: FAIL ({len(fails)} failure(s)) — "
              "cut text, let icons/interaction carry it; do not raise "
              "budgets without re-measuring the original")
        return 1
    print(f"check_text_restraint: PASS ({len(BUDGETS)} cases within "
          "text budgets, no meta-explanation)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
