#!/usr/bin/env python3
"""Layout-grammar guardrail (2026-12-21 Yang).

Yang caught cases sharing one skeleton: ChatGPT and WorkBuddy both got
KPI four-cards + search + save button from 10 layout families. This
checker makes that failure impossible to ship:

1. Every styles/<id>.yaml carries layout_grammar (archetype / ordered
   regions / flow / signature_blocks / forbidden_blocks / alt_regions),
   and it matches scripts/grammar-*.json (the generator's source).
2. No two styles share an identical region sequence; pairwise region
   set Jaccard similarity must stay <= 0.65.
3. Every one of the 110 cases declares its skeleton via data-region
   attributes in grammar order (second case of a style: alt_regions),
   contains none of its style's forbidden blocks, and pairwise DOM
   skeleton similarity (region sequence LCS ratio) stays <= 0.75.
4. Chat/task styles explicitly forbid kpi-row + save-button.
5. One coherent screen per case (2026-12-21 duplicate-rendering
   defect: DeepSeek rendered the same conversation as a timeline
   list AND a chat stream; WeChat stacked the message list above
   the chat page). No substantial text block (>=6 normalised chars)
   may be rendered by two content regions, exactly or by
   containment; a conversation list beside a chat stream must use
   the split-column layout (has-threadcol), never stack two
   screens. Exempt, as normal product UI: titles/labels repeated
   between chrome (sidebar/topbar/masthead/bottom tabs) and body,
   conversation-list titles/last-message summaries previewing the
   open chat, and a master-detail panel (detail-panel/canvas/
   player-bar, code editor vs its diff) repeating the selected
   item — capped at 3 shared blocks so a whole second rendering
   still fails.

--self-test deliberately breaks copies (injects KPI cards + save
button into chat-chatgpt, duplicates a skeleton, copies a chat
bubble into DeepSeek's timeline, un-splits WeChat's columns) and
asserts this checker rejects each. Run in CI via scripts/ci_check.py.
"""
import json
import re
import sys
from collections import Counter, defaultdict
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_cases import FLAGSHIPS, NEW_CASES, split_slug  # noqa: E402

# markers are DOM data-region attributes (CSS/JS text mentioning a
# class is not a rendered block), plus literal save button / table tag.
FORBIDDEN_MARKERS = {
    "kpi-row": ('data-region="kpi-row"',),
    "save-button": (">保存<",),
    "search-bar": ('data-region="search-bar"', 'data-region="search-header"'),
    "bottom-tabs": ('data-region="bottom-tabs"',),
    "checklist": ('data-region="checklist"',),
    "data-table": ('data-region="data-table"', "<table"),
    "chart-panel": ('data-region="chart-panel"',),
    "hero": ('data-region="hero"',),
    "composer": ('data-region="composer"', 'data-region="prompt-box"'),
    "chat-bubbles": ('data-region="chat-bubbles"',),
    "sidebar": ('data-region="thread-sidebar"', 'data-region="window-sidebar"',
                'data-region="channel-sidebar"', 'data-region="library-sidebar"',
                'data-region="workspace-rail"', 'data-region="category-rail"'),
    "top-nav": ('data-region="top-nav"',),
}
SIDEBAR_REGIONS = {"icon-rail", "thread-sidebar", "channel-sidebar",
                   "file-tree", "category-rail", "library-sidebar",
                   "outline-rail", "window-sidebar", "server-rail",
                   "workspace-rail", "layers-panel"}
BOTTOM_REGIONS = {"bottom-tabs", "player-bar"}
CHAT_TASK = {"chatgpt", "claude", "gemini", "grok", "deepseek", "kimi",
             "doubao", "qwen", "copilot", "wechat", "telegram", "muse",
             "workbuddy", "perplexity", "feishu", "dingtalk", "wecom",
             "slack", "discord"}


CHROME_REGIONS = SIDEBAR_REGIONS | {
    "top-nav", "app-topbar", "breadcrumb-bar", "tab-header",
    "window-toolbar", "command-bar", "store-header", "search-header",
    "masthead", "model-bar", "bottom-tabs", "chip-row",
    "profile-header", "thread-list"}  # thread-list = nav preview
MASTER_DETAIL = {"detail-panel", "canvas", "player-bar"}
_PUNCT = re.compile(r"[\s，。、·:：;；!！?？…—\-()（）《》「」\"'“”‘’/\\|\[\]]+")


class _ChunkParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.regions = []
        self.chunks = []  # (region, normalised text)
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "svg", "title", "head"):
            self.skip += 1
        reg = dict(attrs).get("data-region")
        self.stack.append((tag, reg))
        if reg:
            self.regions.append(reg)

    def handle_endtag(self, tag):
        if tag in ("script", "style", "svg", "title", "head") and self.skip:
            self.skip -= 1
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                for _, reg in self.stack[i:]:
                    if reg and reg in self.regions:
                        idx = (len(self.regions) - 1
                               - self.regions[::-1].index(reg))
                        del self.regions[idx]
                del self.stack[i:]
                break

    def handle_data(self, data):
        if self.skip or not self.regions:
            return
        text = _PUNCT.sub("", data)
        if text:
            self.chunks.append((self.regions[-1], text))


def duplicate_failures(slug, html):
    """Same substantial content rendered by two regions of one case."""
    parser = _ChunkParser()
    parser.feed(html)
    fails = []
    regions = [r for r, _ in parser.chunks]
    if "thread-list" in regions and ({"chat-plain", "chat-bubbles"}
                                      & set(regions)) \
            and "has-threadcol" not in html:
        fails.append(f"{slug}: thread-list stacked above chat stream "
                     "(two screens; must be split columns)")
    substantial = [(r, t) for r, t in parser.chunks if len(t) >= 6]
    where = defaultdict(list)
    for reg, text in substantial:
        where[text].append(reg)
    master_shared = Counter()
    for text, regs in where.items():
        uniq = sorted(set(regs))
        if len(regs) >= 2 and len(uniq) == 1 and len(text) >= 12 \
                and uniq[0] not in CHROME_REGIONS:
            fails.append(f"{slug}: text rendered twice inside "
                         f"{uniq[0]}: {text[:32]}")
        if len(uniq) < 2 or set(uniq) & CHROME_REGIONS:
            continue
        if len(uniq) == 2 and set(uniq) & MASTER_DETAIL:
            master_shared[tuple(uniq)] += 1
            continue
        if set(uniq) == {"code-editor", "diff-panel"}:
            master_shared[tuple(uniq)] += 1
            continue
        fails.append(f"{slug}: duplicate content in {'+'.join(uniq)}: "
                     f"{text[:32]}")
    for pair, n in master_shared.items():
        if n > 3:
            fails.append(f"{slug}: {'+'.join(pair)} share {n} text "
                         "blocks (>3 selected-item allowance; whole "
                         "dataset rendered twice)")
    # containment: a timeline row "pandas按周汇总怎么写·10:02" wrapping
    # the bubble text "pandas按周汇总怎么写" is the same rendering
    by_region = defaultdict(set)
    for reg, text in substantial:
        if reg not in CHROME_REGIONS:
            by_region[reg].add(text)
    regs = sorted(by_region)
    for i, a in enumerate(regs):
        for b in regs[i + 1:]:
            if {a, b} & MASTER_DETAIL or {a, b} == {"code-editor",
                                                     "diff-panel"}:
                continue
            for short in by_region[a]:
                if len(short) < 8 or short in by_region[b]:
                    continue
                for long in by_region[b]:
                    if short in long and len(short) / len(long) >= 0.6:
                        fails.append(
                            f"{slug}: duplicate content in {a}+{b}: "
                            f"{short[:32]} inside {long[:32]}")
                        break
    return fails


def load_grammar():
    grammar = {}
    for name in ("grammar-a.json", "grammar-b.json", "grammar-c.json",
                 "grammar-d.json"):
        grammar.update(json.loads(
            (ROOT / "scripts" / name).read_text(encoding="utf-8")))
    return grammar


def lcs_ratio(a, b):
    if not a or not b:
        return 0.0
    dp = [0] * (len(b) + 1)
    for x in a:
        prev = 0
        for j, y in enumerate(b, 1):
            cur = dp[j]
            dp[j] = prev + 1 if x == y else max(dp[j], dp[j - 1])
            prev = cur
    return dp[-1] / max(len(a), len(b))


def check(grammar, case_html):
    """case_html: slug -> html text. Returns list of failures."""
    fails = []
    if len(grammar) != 85:
        fails.append(f"grammar must cover 85 styles, got {len(grammar)}")
    seqs = {}
    for style, g in grammar.items():
        for field in ("archetype", "regions", "flow", "signature",
                      "forbidden", "alt_regions"):
            if not g.get(field):
                fails.append(f"{style}: layout_grammar.{field} missing")
        if not 4 <= len(g.get("regions", [])) <= 7:
            fails.append(f"{style}: regions must be 4-7, got {g.get('regions')}")
        if style in CHAT_TASK:
            for token in ("kpi-row", "save-button"):
                if token not in g.get("forbidden", []):
                    fails.append(f"{style}: chat/task style must forbid {token}")
        seq = tuple(g.get("regions", []))
        if seq in seqs:
            fails.append(f"{style}: region sequence identical to {seqs[seq]}")
        seqs[seq] = style
        yaml_text = (ROOT / "styles" / f"{style}.yaml").read_text(
            encoding="utf-8")
        if "layout_grammar:" not in yaml_text:
            fails.append(f"{style}: styles/{style}.yaml missing layout_grammar")
        elif ", ".join(g["regions"]) not in yaml_text:
            fails.append(f"{style}: yaml regions drift from grammar json")
    styles = sorted(grammar)
    max_j = (0.0, "", "")
    for i, a in enumerate(styles):
        for b in styles[i + 1:]:
            A, B = set(grammar[a]["regions"]), set(grammar[b]["regions"])
            j = len(A & B) / len(A | B)
            max_j = max(max_j, (j, a, b))
            if j > 0.65:
                fails.append(f"grammar skeleton too similar {a} vs {b}: "
                             f"Jaccard {j:.2f} > 0.65")
    # cases
    skeletons = {}
    seen = {}
    for slug in FLAGSHIPS + NEW_CASES:
        _, style = split_slug(slug)
        g = grammar[style]
        nth = seen.get(style, 0)
        seen[style] = nth + 1
        raw = g["regions"] if nth == 0 else g["alt_regions"]
        # DOM order: sidebars, then main regions, then bottom regions
        want = ([r for r in raw if r in SIDEBAR_REGIONS] +
                [r for r in raw if r not in SIDEBAR_REGIONS
                 and r not in BOTTOM_REGIONS] +
                [r for r in raw if r in BOTTOM_REGIONS])
        html = case_html.get(slug, "")
        got = re.findall(r'data-region="([^"]+)"', html)
        got = [r for r in got if r != "signature"]
        if got != want:
            fails.append(f"{slug}: skeleton {got} != grammar {want}")
        skeletons[slug] = got
        for token in g["forbidden"]:
            for marker in FORBIDDEN_MARKERS.get(token, ()):
                if marker in html:
                    fails.append(f"{slug}: forbidden block {token} present "
                                 f"({marker})")
                    break
        fails.extend(duplicate_failures(slug, html))
        # 2026-12-21 audit guardrails: one h1, chat composer present,
        # no generic block in a scene it does not belong to
        if html.count("<h1") > 1:
            fails.append(f"{slug}: {html.count('<h1')} h1 headings (title rendered more than once)")
        scene = slug.split("-", 1)[0]
        if scene in ("chat", "collab") and 'data-region="composer"' not in html \
                and 'data-region="prompt-box"' not in html:
            fails.append(f"{slug}: chat case missing composer")
        scene_bans = {"admin": ("feed-list", "chat-bubbles", "composer"),
                      "dashboard": ("feed-list", "chat-bubbles"),
                      "search": ("kpi-row", "feed-list"),
                      "shop": ("chat-bubbles", "composer", "kpi-row"),
                      "editor": ("kpi-row", "feed-list"),
                      "game": ("kpi-row", "chart-panel", "data-table"),
                      "music": ("kpi-row", "data-table", "checklist")}
        for token in scene_bans.get(scene, ()):
            if f'data-region="{token}"' in html:
                fails.append(f"{slug}: generic block {token} in {scene} scene")
        if 'data-region="composer"' in html and "region-composer{margin-top:auto" not in html:
            fails.append(f"{slug}: composer not pinned to bottom (sticky CSS missing)")
    max_s = (0.0, "", "")
    slugs = sorted(skeletons)
    for i, a in enumerate(slugs):
        for b in slugs[i + 1:]:
            if split_slug(a)[1] == split_slug(b)[1]:
                continue
            r = lcs_ratio(skeletons[a], skeletons[b])
            max_s = max(max_s, (r, a, b))
            if r > 0.75:
                fails.append(f"case skeleton too similar {a} vs {b}: "
                             f"LCS {r:.2f} > 0.75")
    print(f"layout grammar: 85 styles, max grammar Jaccard "
          f"{max_j[0]:.2f} ({max_j[1]} vs {max_j[2]}), "
          f"{len(skeletons)} cases, max case skeleton LCS "
          f"{max_s[0]:.2f} ({max_s[1]} vs {max_s[2]})")
    return fails


def main():
    grammar = load_grammar()
    case_html = {}
    for slug in FLAGSHIPS + NEW_CASES:
        path = ROOT / "docs" / "cases" / f"{slug}.html"
        case_html[slug] = path.read_text(encoding="utf-8") \
            if path.is_file() else ""
    fails = check(grammar, case_html)
    if "--self-test" in sys.argv:
        broken = dict(case_html)
        broken["chat-chatgpt"] = broken["chat-chatgpt"].replace(
            "</main>",
            '<section class="stats" data-region="kpi-row"></section>'
            '<button>保存</button></main>')
        broken_fails = check(grammar, broken)
        caught = [f for f in broken_fails if "chat-chatgpt" in f]
        print(f"self-test deliberate break: {len(caught)} failure(s) "
              f"caught for chat-chatgpt KPI+save injection")
        if not caught:
            fails.append("self-test: deliberate KPI/save injection NOT caught")
        dup = dict(case_html)
        dup["chat-deepseek"] = dup["chat-chatgpt"]
        dup_fails = check(grammar, dup)
        caught2 = [f for f in dup_fails if "chat-deepseek" in f]
        print(f"self-test skeleton duplication: {len(caught2)} failure(s) caught")
        if not caught2:
            fails.append("self-test: duplicated skeleton NOT caught")
        # duplicate rendering: copy a DeepSeek chat bubble into its
        # timeline region (the 2026-12-21 defect) — must be caught
        parser = _ChunkParser()
        parser.feed(case_html["chat-deepseek"])
        bubble = next(t for r, t in parser.chunks
                      if r == "chat-plain" and len(t) >= 8)
        broken3 = dict(case_html)
        broken3["chat-deepseek"] = broken3["chat-deepseek"].replace(
            'data-region="timeline"',
            'data-region="timeline"><p>' + bubble + "</p>", 1)
        caught3 = [f for f in check(grammar, broken3)
                   if "chat-deepseek" in f and "duplicate" in f]
        print(f"self-test duplicate rendering: {len(caught3)} "
              "failure(s) caught")
        if not caught3:
            fails.append("self-test: duplicate chat rendering NOT caught")
        # stacked screens: un-split WeChat's list/chat columns
        broken4 = dict(case_html)
        broken4["chat-wechat"] = broken4["chat-wechat"].replace(
            "has-threadcol", "has-stacked")
        caught4 = [f for f in check(grammar, broken4)
                   if "chat-wechat" in f and "stacked" in f]
        print(f"self-test stacked screens: {len(caught4)} failure(s) caught")
        if not caught4:
            fails.append("self-test: stacked thread-list+chat NOT caught")
        broken5 = dict(case_html)
        broken5["landing-vaporwave"] = broken5["landing-vaporwave"].replace(
            "</main>", "<h1>第二首屏</h1></main>")
        caught5 = [f for f in check(grammar, broken5)
                   if "landing-vaporwave" in f and "h1" in f]
        print(f"self-test double hero h1: {len(caught5)} failure(s) caught")
        if not caught5:
            fails.append("self-test: double h1 NOT caught")
    for f in fails:
        print(f"FAIL: {f}")
    print("check_layout_grammar: " +
          ("PASS" if not fails else f"{len(fails)} failure(s)"))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
