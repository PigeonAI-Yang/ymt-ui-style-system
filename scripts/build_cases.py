#!/usr/bin/env python3
"""Generate all 110 cases in docs/cases/ from each style's layout grammar.

Reproducible: python3 scripts/build_cases.py [--only slug,slug]
Reads styles/<style>.yaml tokens / typography / motion / signature
components / icon system / donts (tiny indentation parser, no deps),
then renders each case through one of 10 layout families so styles do
not share one skeleton recoloured:

  sidebar-app  workbench / admin / dashboard / report (nav + panels)
  chat         conversation stream + composer with 3 send states
  document     reading column + outline + blocks
  poster       landing / portfolio big-type poster
  shop         product grid + order table
  mobile-app   phone-width column + bottom bar (centred on desktop)
  editor       file tree + code lines with numbers + diff
  feed         two-column waterfall cards
  terminal     command stream + typing cursor
  newspaper    masthead + multi-column rules

Content is real scene data (task queues, orders, income, health,
travel, music, game ranks, courses, finance), labelled 示例数据.
One coherent screen per case (2026-12-21 duplicate-rendering fix):
each region claims its own dataset slice — the same items / messages /
checklist are never rendered by two regions, the signature component
renders once, a conversation list sits beside (never stacked above)
its chat stream, and the selected thread is the conversation shown.
scripts/check_layout_grammar.py enforces this on the generated HTML.
No slogan heroes, no meta-explanation, SVG icons only, no external
http dependencies. Muted/text colours are darkened/lightened at build
time until contrast vs background AND surface is >= 4.5; every
adjustment is recorded in an HTML comment in the case and printed.
"""
import argparse
import hashlib
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASES_DIR = ROOT / "docs" / "cases"

FLAGSHIPS = ["workbench-linear", "website-glass", "app-muse",
             "dashboard-stripe", "report-notion", "landing-brutalist"]

NEW_CASES = """report-macos admin-fluent app-material monitor-terminal
shop-neumorphism game-cyberpunk landing-liquid-glass blog-retro-newspaper
portfolio-bauhaus report-swiss landing-memphis app-y2k music-vaporwave
app-claymorphism shop-skeuomorphism admin-flat-design landing-art-deco
blog-wabi-sabi game-pixel-art blog-hand-drawn chat-chatgpt docs-claude
chat-gemini workbench-workbuddy search-perplexity chat-grok editor-cursor
collab-feishu feed-xiaohongshu dashboard-macos workbench-fluent
shop-material dashboard-terminal app-neumorphism landing-cyberpunk
app-liquid-glass magazine-retro-newspaper landing-bauhaus portfolio-swiss
shop-memphis landing-y2k landing-vaporwave shop-claymorphism
app-skeuomorphism dashboard-flat-design shop-art-deco shop-wabi-sabi
landing-pixel-art landing-hand-drawn workbench-chatgpt report-claude
landing-gemini dashboard-workbuddy report-perplexity
chat-deepseek chat-kimi chat-doubao chat-qwen chat-copilot editor-windsurf editor-trae landing-lovable editor-v0 search-huggingface feed-midjourney editor-runway music-suno chat-wechat feed-douyin feed-bilibili docs-zhihu feed-weibo feed-instagram feed-x feed-youtube music-spotify collab-discord chat-telegram feed-reddit feed-pinterest workbench-dingtalk collab-wecom collab-slack editor-figma editor-canva workbench-github dashboard-vercel admin-supabase admin-airtable workbench-trello shop-taobao shop-jd shop-pinduoduo shop-amazon admin-shopify feed-netflix app-ios admin-ant-design admin-carbon workbench-atlassian admin-polaris workbench-raycast website-arc docs-obsidian""".split()

SCENE_LABEL = {
    "report": "报告", "admin": "后台", "app": "手机 App", "monitor": "监控",
    "shop": "店铺", "game": "游戏", "landing": "落地页", "blog": "博客",
    "portfolio": "作品集", "music": "音乐", "chat": "对话", "docs": "文档",
    "workbench": "工作台", "search": "搜索", "editor": "编辑器",
    "collab": "协作", "feed": "发现页", "dashboard": "看板",
    "magazine": "杂志", "website": "官网",
}


STYLE_OVERRIDE = {"workbench-linear": "linear-dark"}

def split_slug(slug):
    scene, style = slug.split("-", 1)
    return scene, STYLE_OVERRIDE.get(slug, style)


def family_of(slug):
    scene, style = split_slug(slug)
    if style == "retro-newspaper":
        return "newspaper"
    if scene in ("monitor",) or slug == "dashboard-terminal":
        return "terminal"
    if scene == "editor":
        return "editor"
    if scene == "feed":
        return "feed"
    if scene in ("chat", "collab"):
        return "chat"
    if scene == "shop":
        return "shop"
    if scene in ("app", "music"):
        return "mobile"
    if scene == "game":
        return "mobile" if style == "pixel-art" else "sidebar"
    if scene in ("landing", "portfolio"):
        return "poster"
    if scene in ("blog", "docs", "search", "magazine"):
        return "document"
    if slug in ("report-claude", "report-perplexity"):
        return "document"
    return "sidebar"  # report / admin / workbench / dashboard


# ---------------------------------------------------------------- yaml
def read_style(style):
    """Minimal indentation parser for the fields cases need."""
    path = ROOT / "styles" / f"{style}.yaml"
    text = path.read_text(encoding="utf-8")
    out = {"tokens": {}, "typography": {}, "motion": {},
           "signature_components": [], "donts": [], "label": style,
           "icon_system": "", "material": "", "signature_layout": ""}
    section = None
    for line in text.splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        if not line.startswith((" ", "-")) and ":" in line:
            key, _, val = line.partition(":")
            section = key.strip()
            if section in ("label", "icon_system", "material",
                           "signature_layout") and val.strip():
                out[section] = val.strip().strip("'\"")
            continue
        stripped = line.strip()
        if section in ("tokens", "typography", "motion") and ":" in stripped \
                and not stripped.startswith("-"):
            key, _, val = stripped.partition(":")
            out[section].setdefault(key.strip(), val.strip().strip("'\""))
        elif section in ("signature_components", "donts") \
                and stripped.startswith("- "):
            out[section].append(stripped[2:].strip().strip("'\""))
    return out


# ---------------------------------------------------------------- colour
def hex_rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb_hex(rgb):
    return "#" + "".join(f"{max(0, min(255, round(c))):02x}" for c in rgb)


def first_hex(value, fallback="#ffffff"):
    m = re.search(r"#[0-9a-fA-F]{3,6}\b", value or "")
    return m.group(0) if m else fallback


def parse_rgba(value):
    m = re.search(r"rgba?\(([^)]+)\)", value or "")
    if not m:
        return None
    parts = [p.strip() for p in m.group(1).split(",")]
    rgb = tuple(float(p) for p in parts[:3])
    alpha = float(parts[3]) if len(parts) > 3 else 1.0
    return rgb, alpha


def composite(surface, bg_hex):
    """Surface colour as seen over the background base colour."""
    rgba = parse_rgba(surface)
    if rgba:
        rgb, a = rgba
        bg = hex_rgb(bg_hex)
        return rgb_hex(tuple(rgb[i] * a + bg[i] * (1 - a) for i in range(3)))
    return first_hex(surface, bg_hex)


def luminance(rgb):
    def f(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (f(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a_hex, b_hex):
    la, lb = luminance(hex_rgb(a_hex)), luminance(hex_rgb(b_hex))
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def adjust_for_contrast(color_hex, backgrounds, target=5.2):
    """Darken on light grounds / lighten on dark grounds until >= target
    against every background. Returns (hex, changed).

    Target 5.2, not the audit's 4.5: the rendered-pixel guardrail
    measures antialiased glyph cores, and a lone thin glyph (the
    em-dash like-count in landing-y2k, muted #666688 at a theoretical
    4.65 on the card) read 2.95 in CI's font environment while
    passing locally — 2026-12-23, PR #23. Token math must carry
    margin for AA thinning and font fallback variance, the same
    reason gradient-clipped text stops each clear 4.9."""
    rgb = list(hex_rgb(color_hex))
    dark_ground = luminance(hex_rgb(backgrounds[0])) < 0.18
    changed = False
    for _ in range(60):
        cur = rgb_hex(rgb)
        if all(contrast(cur, bg) >= target for bg in backgrounds):
            return cur, changed
        changed = True
        if dark_ground:
            rgb = [c + (255 - c) * 0.08 for c in rgb]
        else:
            rgb = [c * 0.92 for c in rgb]
    return rgb_hex(rgb), changed


# ---------------------------------------------------------------- icons
ICON_PATHS = {
    "home": '<path d="M4 11l8-7 8 7v9H4z"/><path d="M9.5 20v-6h5v6"/>',
    "grid": '<rect x="4" y="4" width="7" height="7" rx="1.5"/><rect x="13" y="4" width="7" height="7" rx="1.5"/><rect x="4" y="13" width="7" height="7" rx="1.5"/><rect x="13" y="13" width="7" height="7" rx="1.5"/>',
    "chart": '<path d="M4 20V11M10 20V4M16 20v-7M3 20h18"/>',
    "list": '<path d="M9 6h11M9 12h11M9 18h11"/><circle cx="4.5" cy="6" r="1.1"/><circle cx="4.5" cy="12" r="1.1"/><circle cx="4.5" cy="18" r="1.1"/>',
    "search": '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>',
    "bell": '<path d="M6 16v-5a6 6 0 0 1 12 0v5l1.5 3h-15z"/><path d="M10 21a2.2 2.2 0 0 0 4 0"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4.5 20.5a7.5 7.5 0 0 1 15 0"/>',
    "gear": '<circle cx="12" cy="12" r="3.2"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M18.4 5.6l-2.1 2.1M7.7 16.3l-2.1 2.1"/>',
    "heart": '<path d="M12 20s-7.5-4.6-9.3-9A5.2 5.2 0 0 1 12 6.4 5.2 5.2 0 0 1 21.3 11C19.5 15.4 12 20 12 20z"/>',
    "star": '<path d="M12 3.5l2.6 5.4 5.9.8-4.3 4.1 1 5.8-5.2-2.8-5.2 2.8 1-5.8L3.5 9.7l5.9-.8z"/>',
    "msg": '<path d="M4 5h16v11H9l-5 4z"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "check": '<path d="M4.5 12.5l5 5L19.5 7"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "up": '<path d="M12 19V6M6.5 11.5L12 6l5.5 5.5"/>',
    "play": '<path d="M7 4.5v15l13-7.5z"/>',
    "music": '<path d="M9 18V5l11-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="17" cy="16" r="3"/>',
    "cart": '<path d="M3 4h2.5l2.2 11h10.6L20.5 8H6"/><circle cx="9" cy="20" r="1.4"/><circle cx="17" cy="20" r="1.4"/>',
    "box": '<path d="M12 3l9 4.5v9L12 21l-9-4.5v-9z"/><path d="M3 7.5l9 4.5 9-4.5M12 12v9"/>',
    "cal": '<rect x="4" y="5" width="16" height="15" rx="2"/><path d="M4 10h16M8 3v4M16 3v4"/>',
    "doc": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 12h6M9 16h6"/>',
    "folder": '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    "code": '<path d="M8 7l-5 5 5 5M16 7l5 5-5 5"/>',
    "spark": '<path d="M12 3l1.8 6.2L20 11l-6.2 1.8L12 19l-1.8-6.2L4 11l6.2-1.8z"/>',
    "mic": '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21"/>',
    "share": '<path d="M14 5l7-2-2 7M21 3l-9 9"/><path d="M19 13v7H5V5h7"/>',
    "clock": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3.5 2"/>',
    "pin": '<path d="M12 21s-6.5-5.4-6.5-10.5a6.5 6.5 0 0 1 13 0C18.5 15.6 12 21 12 21z"/><circle cx="12" cy="10.5" r="2.3"/>',
    "wallet": '<rect x="3" y="6" width="18" height="13" rx="2.5"/><path d="M3 10h18M16.5 15h.01"/>',
    "trophy": '<path d="M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M7 5H4a3 3 0 0 0 3.2 3M17 5h3a3 3 0 0 1-3.2 3M12 14v3M8.5 20h7M12 17l-1.5 3h3z"/>',
    "flame": '<path d="M12 3s5.5 4.8 5.5 10a5.5 5.5 0 0 1-11 0C6.5 9.5 9 7 10 4.5c.8 1.6 1.8 2.4 2 2.4C12 5.5 12 4.2 12 3z"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2.5V5M12 19v2.5M2.5 12H5M19 12h2.5M5 5l1.8 1.8M17.2 17.2L19 19M19 5l-1.8 1.8M6.8 17.2L5 19"/>',
    "moon": '<path d="M20 14.5A8.5 8.5 0 1 1 9.5 4a7 7 0 0 0 10.5 10.5z"/>',
    "download": '<path d="M12 4v11M7 11l5 5 5-5M4.5 20h15"/>',
    "filter": '<path d="M4 5h16l-6 7v6l-4 2v-8z"/>',
    "eye": '<path d="M2.5 12S6 5 12 5s9.5 7 9.5 7-3.5 7-9.5 7-9.5-7-9.5-7z"/><circle cx="12" cy="12" r="3"/>',
    "book": '<path d="M5 4a2 2 0 0 1 2-2h13v18H7a2 2 0 0 0-2 2z"/><path d="M5 18a2 2 0 0 1 2-2h13"/>',
}


def icon(name, cls="ic"):
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" '
            f'aria-hidden="true">{ICON_PATHS[name]}</svg>')


def esc(s):
    return html.escape(str(s), quote=True)


# ---------------------------------------------------------------- data
# variant = (title, sub, nav[(icon,label)], stats[(label,value,delta)],
#            items[(name, meta, value)], checks[], chart[7], unit)
OPS = [
 ("内容运营周报", "12月第3周 · 羊毛团", [("grid","概览"),("list","队列"),("chart","数据"),("msg","评论"),("gear","设置")],
  [("本周发帖","21","+4"),("总曝光","18.4万","+12%"),("新增关注","312","+58"),("待处理","7","-3")],
  [("免费 API 额度汇总","已发布","4.2万"),("中转站价格对比表","已发布","3.1万"),("订阅续费避坑清单","待审","—"),
   ("本地模型实测记录","已发布","2.8万"),("开源省钱工具合集","排期中","—"),("周五福利包","草稿","—")],
  ["核对额度到期日","补两张实测截图","回复置顶评论","更新价格表日期","排下周三篇选题"],
  [42,55,48,70,64,88,96], "曝光"),
 ("订阅收入月报", "12月 · 续费与新购", [("wallet","收入"),("user","订阅者"),("chart","趋势"),("doc","发票"),("gear","设置")],
  [("本月收入","¥48,210","+9.4%"),("订阅者","1,284","+96"),("续费率","87.2%","+1.8"),("退款","¥640","-12%")],
  [("Pro 年付","续费","¥29,880"),("Pro 月付","续费","¥9,640"),("团队版 5 席","新购","¥5,990"),
   ("Pro 月付","新购","¥1,920"),("教育优惠","新购","¥780"),("Pro 年付","退款","-¥640")],
  ["对账 12 月流水","发续费提醒邮件","处理两笔退款","更新发票抬头","导出季度报表"],
  [30,38,35,52,49,66,74], "收入"),
 ("课程运营台", "陶艺入门 · 第 6 期", [("home","课程"),("user","学员"),("cal","课表"),("chart","完课"),("msg","答疑")],
  [("在读学员","486","+37"),("完课率","72.5%","+3.1"),("本周作业","214","待批 31"),("满意度","4.8","/ 5.0")],
  [("拉坯基础 第4讲","周二 19:30","128 人"),("釉色实验 第2讲","周四 19:30","96 人"),("修坯与刻花","周六 10:00","142 人"),
   ("窑烧观摩","周日 14:00","64 人"),("作品点评会","下周一","88 人"),("结业展筹备","下周五","120 人")],
  ["批改拉坯作业 31 份","确认窑位排期","寄出材料包 12 份","回学员私信","更新下期招生页"],
  [55,60,58,66,71,69,78], "完课率"),
 ("健康数据周报", "12月9日 – 12月15日", [("heart","概览"),("moon","睡眠"),("flame","运动"),("chart","趋势"),("gear","设置")],
  [("平均步数","9,842","+6%"),("睡眠","7时12分","+18分"),("静息心率","58","-2"),("运动","4 次","2时40分")],
  [("周一 · 晨跑 5.2km","配速 5'48\"","32 分钟"),("周三 · 力量训练","深蹲 60kg","48 分钟"),("周四 · 夜骑 18km","均速 21.4","50 分钟"),
   ("周六 · 徒步 9.6km","爬升 420m","2时10分"),("周日 · 瑜伽","拉伸恢复","35 分钟"),("睡眠最长","周五夜","8时04分")],
  ["周二游泳 1km","补铁剂吃完续购","约年度体检","跑鞋到 600km 换新","睡前放下手机"],
  [62,58,74,69,80,92,85], "步数"),
 ("旅行预订台", "京都 5 天 · 2 人", [("pin","行程"),("cal","日历"),("wallet","预算"),("doc","票据"),("msg","同行")],
  [("总预算","¥12,400","已用 68%"),("机票","¥3,860","已出票"),("住宿 4 晚","¥3,240","可退"),("待订","3 项","—")],
  [("上海 → 大阪","12月24日 09:15","¥1,930/人"),("町屋民宿 · 祇园","4 晚含早","¥810/晚"),("岚山小火车","12月26日","¥96/人"),
   ("茶道体验","12月27日 10:00","¥420/人"),("机场巴士","12月28日","¥180/人"),("旅行保险","5 天","¥136/人")],
  ["订岚山小火车票","换 3 万日元现金","下载离线地图","确认民宿入住时间","打包保暖外套"],
  [20,35,30,48,62,58,84], "预算"),
 ("财务月结", "11月 · 小店账目", [("wallet","收支"),("box","库存"),("doc","凭证"),("chart","利润"),("gear","设置")],
  [("营业额","¥86,430","+7.2%"),("毛利","¥31,208","36.1%"),("支出","¥18,940","-4%"),("应收","¥6,320","3 笔")],
  [("门店零售","11月汇总","¥52,610"),("线上订单","312 单","¥27,480"),("批发客户 A","已回款","¥6,340"),
   ("房租水电","固定支出","-¥9,800"),("进货 · 茶具","2 批","-¥7,260"),("兼职工资","3 人","-¥4,500")],
  ["催批发客户 B 回款","盘点库存差异","整理发票 46 张","核对平台结算","预提下月进货款"],
  [44,52,47,61,58,70,79], "营业额"),
]
SHOP = [
 ("山外山茶具", "手工陶 · 景德镇", [("home","首页"),("grid","分类"),("cart","购物车"),("box","订单"),("user","我的")],
  [("今日订单","86","+14"),("今日成交","¥12,480","+9%"),("待发货","23","—"),("好评率","98.6%","4.9 分")],
  [("柴烧盖碗 150ml","哑光黑 · 手工","¥268"),("青瓷茶杯 两只装","龙泉青瓷","¥158"),("粗陶公道杯","原矿泥料","¥128"),
   ("竹节茶盘","整竹雕刻","¥386"),("铁壶 0.9L","南部铁器风","¥598"),("茶巾 三条装","棉麻混纺","¥49")],
  ["打包待发 23 单","补柴烧盖碗库存","回复买家问釉色","上新冬日礼盒","对账平台结算"],
  [38,46,42,58,66,72,90], "成交"),
 ("跑者补给站", "跑鞋 · 补给 · 配件", [("home","首页"),("grid","分类"),("cart","购物车"),("box","订单"),("user","我的")],
  [("今日订单","142","+21"),("今日成交","¥38,960","+11%"),("待发货","31","—"),("退货率","2.1%","-0.4")],
  [("碳板竞速鞋","42 码 · 白橙","¥899"),("缓震训练鞋","女款 · 38 码","¥649"),("能量胶 12 支装","咖啡因款","¥118"),
   ("压缩袜 两双","中筒 · 黑","¥89"),("腰包 防晃款","可装 500ml","¥129"),("防磨膏","42g","¥59")],
  ["发马拉松周订单","补 42 码竞速鞋","处理两单换码","拍新款上脚图","更新尺码表"],
  [50,58,54,70,76,88,95], "成交"),
 ("纸间文具", "手账 · 钢笔 · 纸品", [("home","首页"),("grid","分类"),("cart","购物车"),("box","订单"),("user","我的")],
  [("今日订单","64","+8"),("今日成交","¥6,240","+5%"),("待发货","12","—"),("复购率","41%","+3")],
  [("巴川纸笔记本 A5","52g · 192 页","¥68"),("黄铜钢笔 EF 尖","原色黄铜","¥328"),("和纸胶带 六卷","山海系列","¥45"),
   ("活页本 B6","真皮封面","¥198"),("墨水 50ml","松烟墨色","¥88"),("黄铜书签","镂空山形","¥39")],
  ["包圣诞礼盒订单","补巴川纸库存","回钢笔保养问题","上新春季胶带","盘点墨水批次"],
  [34,42,40,52,57,68,74], "成交"),
 ("栖木香氛", "香薰 · 蜡烛 · 精油", [("home","首页"),("grid","分类"),("cart","购物车"),("box","订单"),("user","我的")],
  [("今日订单","97","+17"),("今日成交","¥15,730","+13%"),("待发货","19","—"),("好评率","99.1%","5.0 分")],
  [("雪松香薰蜡烛","220g · 木芯","¥168"),("白茶藤条香薰","150ml","¥138"),("檀香精油 10ml","单方","¥98"),
   ("冬日礼盒 四件套","限定包装","¥388"),("扩香石 雪山款","手工石膏","¥79"),("线香 沉香 30 支","天然香粉","¥118")],
  ["发礼盒预售单","补雪松蜡烛","拍冬夜氛围图","回香型咨询","核对快递面单"],
  [44,52,60,56,72,84,91], "成交"),
 ("山丘咖啡豆", "新鲜烘焙 · 每周二发", [("home","首页"),("grid","分类"),("cart","购物车"),("box","订单"),("user","我的")],
  [("本周订单","218","+26"),("本周成交","¥21,460","+8%"),("待烘焙","54 袋","周二"),("订阅户","326","+19")],
  [("埃塞 耶加雪菲","浅烘 · 200g","¥88"),("哥伦比亚 惠兰","中烘 · 200g","¥78"),("曼特宁 湿刨法","深烘 · 200g","¥82"),
   ("拼配 · 山丘一号","中深 · 454g","¥128"),("低因 哥伦比亚","中烘 · 200g","¥86"),("挂耳 10 包","混合风味","¥59")],
  ["周二烘焙排单","称重封口 54 袋","回萃取参数问题","更新风味卡","对订阅扣款"],
  [40,48,55,52,64,78,86], "成交"),
 ("团团宠物用品", "猫狗日用 · 食品", [("home","首页"),("grid","分类"),("cart","购物车"),("box","订单"),("user","我的")],
  [("今日订单","176","+24"),("今日成交","¥19,820","+10%"),("待发货","28","—"),("好评率","98.9%","4.9 分")],
  [("冻干鸡胸 200g","无添加","¥69"),("豆腐猫砂 6L","原味除臭","¥39"),("磨牙棒 洁齿款","12 支装","¥45"),
   ("猫抓板 瓦楞纸","可替换芯","¥35"),("牵引绳 反光款","1.5m","¥59"),("宠物湿巾 80 抽","无酒精","¥25")],
  ["发猫砂大件单","补冻干库存","回喂食量咨询","上新冬装","查破损补发"],
  [46,54,50,66,72,82,93], "成交"),
]
LANDING = [
 ("冬日陶艺课", "6 周 · 小班 8 人", [("home","课程"),("cal","课表"),("user","老师"),("star","学员作品"),("msg","咨询")],
  [("开课","1月6日","周二晚"),("课时","12 节","含材料"),("名额","剩 3 位","共 8 位"),("学费","¥1,680","可分期")],
  [("第 1–2 周","拉坯与修坯","基础"),("第 3–4 周","釉色与装饰","进阶"),("第 5 周","窑烧观摩","实践"),
   ("第 6 周","作品点评","结业"),("材料包","陶泥 5kg + 工具","含"),("烧制","素烧 + 釉烧","含")],
  ["确认窑位档期","备陶泥与釉料","发课前通知","排学员分组","准备围裙毛巾"],
  [30,42,38,55,63,72,85], "报名"),
 ("城市夜跑 10K", "滨江线 · 3月15日晚", [("home","赛事"),("pin","路线"),("cal","日程"),("trophy","奖牌"),("msg","咨询")],
  [("报名","2,846 人","上限 3,000"),("距离","10 公里","滨江往返"),("关门时间","1时30分","—"),("报名费","¥128","含参赛包")],
  [("18:30","检录与存包","起点广场"),("19:00","发令起跑","分三枪"),("19:40","5K 补给站","水 + 香蕉"),
   ("20:10","首名冲线","预计"),("20:30","关门收尾","—"),("21:00","完赛派对","江边草坪")],
  ["确认补给站物资","排志愿者班表","印号码布","测路线夜灯","备医疗点药品"],
  [25,38,52,49,66,80,92], "报名"),
 ("独立音乐节", "草地舞台 · 两天", [("music","阵容"),("cal","日程"),("pin","场地"),("star","市集"),("msg","咨询")],
  [("日期","4月18–19日","周六日"),("乐队","14 支","双舞台"),("早鸟票","¥380","剩 212 张"),("市集","40 摊","手作美食")],
  [("周六 14:00","山外山乐队","主舞台"),("周六 16:30","纸飞机合唱团","草地舞台"),("周六 19:30","夜航船","主舞台"),
   ("周日 15:00","青柠檬三重奏","草地舞台"),("周日 18:00","雾岛","主舞台"),("周日 20:30","全场大合唱","主舞台")],
  ["确认音响档期","排市集摊位图","订接驳巴士","备雨天预案","发乐队行程单"],
  [22,35,48,60,57,74,88], "售票"),
 ("笔记工具 · 纸间", "本地优先 · 离线可用", [("home","功能"),("doc","文档"),("wallet","价格"),("download","下载"),("msg","反馈")],
  [("用户","12.6 万","口碑增长"),("评分","4.9","应用商店"),("免费版","不限篇数","本地存储"),("专业版","¥98/年","同步 + 历史")],
  [("双向链接","自动关联笔记","免费"),("离线编辑","无网照常写","免费"),("端到端加密同步","多设备","专业版"),
   ("版本历史","保留 90 天","专业版"),("导出 Markdown","无锁定","免费"),("全文搜索","毫秒级","免费")],
  ["发 2.4 版更新说明","回应用商店评论","修同步冲突问题","录一分钟演示","排下个版本需求"],
  [36,44,52,50,63,75,84], "下载"),
 ("咖啡订阅 · 山丘", "每月两袋 · 新鲜烘焙", [("home","订阅"),("box","豆单"),("cal","配送"),("wallet","价格"),("msg","咨询")],
  [("订阅户","3,260 户","月增 8%"),("每期","2 袋 × 200g","可换豆"),("价格","¥138/月","包邮"),("暂停","随时","不扣费")],
  [("1 月豆单","耶加雪菲 + 惠兰","浅中烘"),("2 月豆单","曼特宁 + 拼配","中深烘"),("配送日","每月 5 日 / 20 日","现烘现发"),
   ("换豆截止","发货前 3 天","—"),("磨粉服务","手冲 / 意式","免费"),("赠品","首月挂耳 2 包","—")],
  ["排 1 月烘焙单","印风味卡","核对暂停名单","回换豆私信","对订阅扣款"],
  [40,47,55,62,59,71,82], "订阅"),
 ("城市摄影展", "《江边的人》· 42 幅", [("eye","展品"),("cal","场次"),("pin","场馆"),("user","作者"),("msg","咨询")],
  [("展期","12月20日–1月12日","周一闭馆"),("作品","42 幅","银盐 + 数码"),("门票","¥45","学生半价"),("导览","每日 15:00","作者亲讲")],
  [("开幕分享","12月20日 14:00","作者"),("夜场开放","每周五至 21:00","—"),("暗房体验","周六上午","限 10 人"),
   ("亲子导览","周日 10:30","—"),("闭幕对谈","1月12日","—"),("衍生品","明信片 / 画册","展厅售")],
  ["挂画校准水平","印展签 42 张","排志愿者班表","备开幕茶点","发媒体邀请"],
  [28,40,47,58,66,73,81], "参观"),
]
APP = [
 ("今日步数", "目标 10,000 步", [("home","今日"),("chart","周报"),("flame","运动"),("heart","心率"),("user","我的")],
  [("步数","9,842","98%"),("距离","7.3 km","—"),("热量","412 千卡","—"),("心率","58–142","静息 58")],
  [("晨跑","5.2 km · 32 分钟","完成"),("午间散步","1.8 km · 22 分钟","完成"),("爬楼","12 层","完成"),
   ("晚间拉伸","15 分钟","待做"),("游泳","1 km","周三"),("骑行","18 km","周四")],
  ["晚饭后散步 20 分钟","拉伸小腿 5 分钟","补水 500ml","睡前称重","定明天闹钟 6:30"],
  [58,64,52,76,70,88,94], "步数"),
 ("随手记账", "12月 · 预算 ¥6,000", [("home","账本"),("chart","报表"),("wallet","账户"),("cal","日历"),("user","我的")],
  [("本月支出","¥4,286","剩 ¥1,714"),("本月收入","¥12,800","工资 + 兼职"),("日均","¥238","-6%"),("最大一笔","房租 ¥2,200","12月1日")],
  [("餐饮","本月累计","¥1,142"),("交通","地铁 + 打车","¥386"),("日用","超市采购","¥524"),
   ("娱乐","电影 + 演出","¥298"),("学习","课程续费","¥699"),("通讯","话费 + 宽带","¥237")],
  ["记今天午饭 32 元","核对信用卡账单","设房租提醒","导出月度报表","存旅行基金 500"],
  [66,58,72,64,80,74,69], "支出"),
 ("夜航电台", "睡前歌单 · 42 首", [("home","发现"),("music","歌单"),("play","播放"),("heart","喜欢"),("user","我的")],
  [("今日聆听","1时26分","+12分"),("收藏","286 首","—"),("歌单","18 个","—"),("音质","无损","已开启")],
  [("江边晚风","雾岛乐队","4:12"),("纸飞机","青柠檬","3:48"),("夜航船","山外山","5:02"),
   ("冬日信件","阿岚","4:26"),("城市灯火","夜航船队","3:57"),("回声","白塔","4:41")],
  ["睡前定时 30 分钟","下载离线歌单","整理喜欢列表","分享本周歌单","续费会员"],
  [45,58,52,67,74,69,82], "聆听"),
 ("星尘远征", "赛季 12 · 钻石段位", [("home","大厅"),("trophy","排行"),("flame","任务"),("box","背包"),("user","我的")],
  [("段位","钻石 III","胜点 68"),("胜率","57.4%","本周"),("对局","128 场","赛季"),("最高连杀","14","—")],
  [("夜枭","宗师","2,486 分"),("白塔守望","钻石 I","2,310 分"),("纸飞机","钻石 II","2,204 分"),
   ("你 · 阿岚","钻石 III","2,148 分"),("雾岛","钻石 III","2,096 分"),("青柠檬","铂金 I","1,982 分")],
  ["完成每日三胜","领赛季奖励","组队打排位两局","分解多余装备","看复盘录像"],
  [52,60,57,71,68,79,86], "胜点"),
 ("背单词 · 考研", "今日 60 词 · 已背 42", [("home","学习"),("book","词书"),("chart","统计"),("star","收藏"),("user","我的")],
  [("连续打卡","36 天","—"),("今日新词","42 / 60","70%"),("复习到期","128 词","—"),("正确率","89%","+2")],
  [("abandon","放弃；抛弃","已掌握"),("abstract","抽象的","复习中"),("absurd","荒谬的","新词"),
   ("abundant","丰富的","已掌握"),("academy","学院","复习中"),("accelerate","加速","新词")],
  ["背完剩下 18 词","复习错词本","做一篇阅读","听 20 分钟听力","睡前过一遍收藏"],
  [48,55,63,59,72,78,85], "进度"),
 ("旅行清单", "京都 5 天 · 行李", [("home","行程"),("list","清单"),("wallet","预算"),("pin","地点"),("user","我的")],
  [("已打包","23 / 31","74%"),("预算","¥12,400","已用 68%"),("出发","12月24日","剩 5 天"),("证件","护照已备","签证已出")],
  [("护照 + 签证","随身包","已备"),("保暖外套","行李箱","已备"),("相机 + 两块电池","随身包","已备"),
   ("转换插头","行李箱","待装"),("常备药","随身包","待装"),("日元现金 3 万","钱包","待换")],
  ["换日元现金","装转换插头","下离线地图","订机场巴士","给植物浇水"],
  [35,44,52,61,58,73,80], "打包"),
]
CHAT = [
 ("京都行程规划", "5 天 · 2 人 · 预算 1.2 万", [("msg","对话"),("pin","地点"),("cal","日程"),("wallet","预算"),("user","我的")],
  [("天数","5 天","12月24–28日"),("预算","¥12,400","已订 68%"),("景点","14 处","—"),("待订","3 项","—")],
  [("你","岚山和祇园放同一天会不会赶？","09:12"),("助手","会赶。岚山上午、祇园傍晚，中间留两小时。","09:12"),
   ("你","那茶道体验放哪天？","09:14"),("助手","27 日上午，离民宿步行 8 分钟。","09:14"),
   ("你","预算还剩多少？","09:15"),("助手","还剩 ¥3,960，餐饮按每天 ¥600 算够。","09:15")],
  ["订岚山小火车","确认茶道场次","换日元现金","下载离线地图","打包保暖外套"],
  [30,42,55,48,66,74,82], "预算"),
 ("代码答疑", "Python · 数据处理", [("msg","对话"),("code","代码"),("doc","文档"),("star","收藏"),("user","我的")],
  [("今日提问","14 次","—"),("已解决","12 个","—"),("收藏","38 条","—"),("代码片段","26 段","—")],
  [("你","pandas 按周汇总怎么写？","10:02"),("助手","df.resample('W').sum()，先把日期设为索引。","10:02"),
   ("你","空值太多怎么办？","10:05"),("助手","先看缺失率，超过 40% 的列考虑删掉。","10:05"),
   ("你","导出 Excel 带格式呢？","10:08"),("助手","用 openpyxl 写样式，表头加粗即可。","10:08")],
  ["跑通周汇总脚本","清理空值列","导出带格式报表","整理收藏片段","写数据字典"],
  [38,50,46,62,70,66,78], "提问"),
 ("合同审阅", "服务合同 · 12 页", [("msg","对话"),("doc","合同"),("list","要点"),("star","标记"),("user","我的")],
  [("页数","12 页","—"),("风险点","4 处","2 处高"),("金额","¥86,000","分三期"),("期限","6 个月","—")],
  [("你","付款条款有什么坑？","14:20"),("助手","尾款绑定验收，但验收标准没写量化指标。","14:20"),
   ("你","违约金呢？","14:22"),("助手","日千分之五，超过同类合同常见水平。","14:22"),
   ("你","帮我列修改意见","14:24"),("助手","已列 4 条，附建议表述在下方清单。","14:24")],
  ["补验收量化标准","违约金改日万分之五","明确知识产权归属","加保密期限","发法务复核"],
  [25,38,45,58,64,72,80], "审阅"),
 ("选题讨论", "下周内容 · 21 篇", [("msg","对话"),("list","选题"),("chart","数据"),("star","收藏"),("user","我的")],
  [("待定选题","9 个","—"),("已排期","12 篇","—"),("本周曝光","18.4 万","—"),("收藏率","6.2%","+0.8")],
  [("阿岚","免费额度那篇数据最好","20:01"),("你","下周再做一期续费避坑","20:02"),
   ("阿岚","中转站对比表该更新了","20:03"),("你","周三发，我今晚核价","20:04"),
   ("阿岚","本地模型实测评论很多","20:05"),("你","出个答疑合集吧","20:06")],
  ["核中转站价格","排周三对比表","整理答疑合集","约实测截图","定下周选题会"],
  [42,55,48,68,62,80,88], "曝光"),
 ("数据查询", "销售库 · 自然语言", [("msg","对话"),("chart","图表"),("doc","报表"),("star","收藏"),("user","我的")],
  [("今日查询","23 次","—"),("数据源","4 个表","—"),("平均耗时","1.8 秒","—"),("已存报表","9 份","—")],
  [("你","上月各品类销售额？","11:30"),("助手","茶具 ¥52,610 居首，香氛增长最快 +18%。","11:30"),
   ("你","退货率最高的单品？","11:32"),("助手","铁壶 4.1%，多因重量预期不符。","11:32"),
   ("你","导出成表格","11:33"),("助手","已生成，含品类与退货两张表。","11:33")],
  ["改铁壶详情页重量说明","存品类月报","查香氛增长原因","排下周补货","同步财务"],
  [36,48,57,52,69,76,84], "查询"),
 ("健身计划", "增肌 · 每周四练", [("msg","对话"),("flame","训练"),("chart","数据"),("cal","日历"),("user","我的")],
  [("体重","68.4 kg","+0.6"),("体脂","14.2%","-0.3"),("深蹲","100 kg","1RM"),("本周训练","3 / 4 次","—")],
  [("你","深蹲卡在 100kg 了","19:40"),("助手","加暂停蹲，两周后测一次 102.5。","19:40"),
   ("你","蛋白质吃多少？","19:42"),("助手","每天 135g 左右，分四餐。","19:42"),
   ("你","周四练什么？","19:43"),("助手","背 + 二头，硬拉放第一项。","19:43")],
  ["周四背部训练","备鸡胸肉 1kg","测 102.5 深蹲","记围度数据","睡够 7 小时"],
  [44,52,60,57,70,78,85], "力量"),
 ("产品小群", "3 人 · 本周发版", [("msg","消息"),("list","待办"),("cal","日程"),("doc","文件"),("user","成员")],
  [("成员","3 人","—"),("待办","5 项","—"),("发版","周五","—"),("文件","12 份","—")],
  [("阿岚","周五发版还差支付页联调","16:02"),("白塔","我今晚把接口对完","16:05"),
   ("你","文案我明早过一遍","16:06"),("阿岚","灰度先开 10%","16:09"),
   ("白塔","监控告警我盯着","16:10"),("你","好，周五上午对齐一次","16:12")],
  ["联调支付页","过发版文案","开 10% 灰度","盯监控告警","周五上午对齐"],
  [35,47,52,63,70,78,86], "发版"),
 ("周末跑团", "6 人 · 滨江线", [("msg","消息"),("pin","路线"),("cal","集合"),("flame","配速"),("user","成员")],
  [("成员","6 人","—"),("距离","12 km","滨江往返"),("集合","周六 6:30","—"),("配速","5:40","—")],
  [("白塔","周六滨江 12 公里，老地方集合","21:14"),("阿岚","我带补给，水和香蕉","21:16"),
   ("你","我开车，顺路接两个人","21:18"),("白塔","跑完去吃小笼包","21:20"),
   ("阿岚","新鞋到了，正好试试","21:22"),("你","6:30 见，别迟到","21:24")],
  ["订集合点","备补给","确认接人路线","跑后早餐订位","试新鞋"],
  [40,52,48,64,72,80,88], "跑量"),
]
DOC = [
 ("城市散步手记", "江边 · 老城 · 菜市场", [("doc","文章"),("pin","地点"),("eye","照片"),("star","收藏"),("user","作者")],
  [("篇目","28 篇","—"),("照片","164 张","—"),("里程","96 km","步行"),("收藏","1,204","—")],
  [("江边晨雾","12月14日","8 分钟"),("老城修鞋摊","12月7日","6 分钟"),("菜市场的冬天","11月30日","9 分钟"),
   ("桥洞下的棋局","11月23日","5 分钟"),("夜市收摊时","11月16日","7 分钟"),("梧桐落叶路","11月9日","6 分钟")],
  ["整理晨雾照片","写修鞋摊续篇","标注步行路线","回读者留言","排下周选题"],
  [32,44,40,56,63,71,79], "阅读"),
 ("咖啡馆观察", "手冲 · 豆单 · 器具", [("doc","文章"),("pin","探店"),("star","收藏"),("msg","留言"),("user","作者")],
  [("探店","46 家","—"),("豆单记录","128 支","—"),("手冲参数","64 组","—"),("收藏","2,860","—")],
  [("山丘咖啡","耶加雪菲手冲","4.9 分"),("纸间咖啡","深烘拿铁","4.7 分"),("江边小馆","冷萃特调","4.8 分"),
   ("老城烘焙所","曼特宁","4.6 分"),("白塔咖啡","虹吸壶","4.8 分"),("夜航咖啡","低因手冲","4.5 分")],
  ["补山丘豆单照片","核手冲水温记录","写冷萃对比","回留言问器具","约烘焙师访谈"],
  [38,50,46,62,70,77,85], "阅读"),
 ("摄影作品集", "街头 · 风光 · 人像", [("eye","作品"),("grid","系列"),("star","精选"),("doc","简历"),("msg","约拍")],
  [("作品","142 幅","—"),("系列","9 组","—"),("展览","3 次","—"),("约拍","每月 4 单","—")],
  [("《江边的人》","街头 · 42 幅","2026"),("《雾岛》","风光 · 28 幅","2025"),("《老城》","纪实 · 36 幅","2025"),
   ("《夜市》","街头 · 24 幅","2024"),("《白塔》","建筑 · 18 幅","2024"),("《冬日信件》","人像 · 16 幅","2026")],
  ["选展览投稿 10 幅","修雾岛组图","更新约拍档期","印明信片小样","备份原始文件"],
  [30,42,55,50,66,74,83], "浏览"),
 ("季度复盘", "Q4 · 运营与收入", [("doc","复盘"),("chart","数据"),("list","行动"),("star","亮点"),("user","作者")],
  [("发帖","246 篇","Q4"),("曝光","212 万","+34%"),("收入","¥48,210","12月"),("关注","8,412","+1,204")],
  [("免费额度系列","收藏率最高","6.2%"),("价格对比表","转发最多","1,842"),("本地模型实测","评论最多","486"),
   ("避坑清单","私信咨询多","312"),("工具合集","长尾流量","持续"),("周五福利包","打开率","38%")],
  ["定 Q1 选题框架","更新对比表数据源","排实测系列","整理私信高频问题","做年度合集页"],
  [40,52,48,65,72,80,90], "曝光"),
 ("读书笔记", "《冬日信件》摘录", [("doc","笔记"),("star","摘录"),("list","书单"),("msg","讨论"),("user","作者")],
  [("今年读完","34 本","—"),("摘录","486 条","—"),("在读","3 本","—"),("书单","12 张","—")],
  [("《冬日信件》","小说 · 读完","4.8 分"),("《江边的人》","纪实 · 读完","4.7 分"),("《雾岛来信》","散文 · 在读","62%"),
   ("《城市散步学》","随笔 · 在读","38%"),("《纸间》","小说 · 待读","—"),("《夜航》","诗集 · 读完","4.6 分")],
  ["写冬日信件书评","整理摘录卡片","还图书馆两本","排一月书单","回讨论留言"],
  [36,46,54,50,64,73,81], "阅读"),
 ("设计手记", "界面 · 字体 · 动效", [("doc","手记"),("grid","案例"),("star","收藏"),("eye","参考"),("user","作者")],
  [("手记","57 篇","—"),("案例","35 种风格","—"),("收藏","3,412","—"),("参考图","286 张","—")],
  [("文字克制","图标代替说明","12月17日"),("表格不挤压","列宽下限","12月16日"),("风格蒸馏","对着原版量","12月15日"),
   ("状态机护栏","检查不过不交","12月14日"),("手机底栏","五标签粘底","12月13日"),("对比度审计","正文 4.5 起","12月12日")],
  ["补动效手记","整理参考图库","写字体篇","回同行留言","排案例更新"],
  [34,47,43,59,67,76,84], "阅读"),
]
FEED_NOTES = [
 ("冬日陶艺课结业作品", "阿岚", "1,284"), ("京都町屋民宿实拍", "纸飞机", "2,460"),
 ("手冲参数抄作业", "山丘咖啡", "986"), ("江边晨雾 6 点", "白塔", "3,102"),
 ("碳板鞋 200 公里报告", "夜跑者", "1,756"), ("巴川纸手账排版", "纸间", "2,208"),
 ("雪松蜡烛冬夜氛围", "栖木", "1,432"), ("猫砂除臭实测一周", "团团", "3,864"),
 ("免费额度汇总更新", "羊毛团", "4,512"), ("老城修鞋摊还在", "散步者", "876"),
 ("深蹲 100kg 达成", "阿强", "1,098"), ("夜市收摊前的灯", "雾岛", "2,734"),
]
CODE_FILES = ["src/app.py", "src/data.py", "src/chart.py", "tests/test_app.py",
              "README.md", "config.yaml"]
CODE_LINES = [
 ("import pandas as pd", ""), ("", ""), ("def weekly(df):", ""),
 ("    df = df.set_index('date')", ""), ("    out = df.resample('W').sum()", "+"),
 ("    out['rate'] = out['ok'] / out['total']", "+"),
 ("    return out.round(3)", ""), ("", ""),
 ("def clean(df):", ""), ("    df = df.dropna(thresh=4)", "-"),
 ("    df = df.fillna({'ok': 0})", "+"), ("    return df", ""),
]
POOLS = {"ops": OPS, "shop": SHOP, "landing": LANDING, "app": APP,
         "chat": CHAT, "doc": DOC}

# Token-specific datasets: playlist/orders/repos/... are their own
# product content, not the case's generic item list rendered again.
TRACKS = [("江边晚风", "雾岛乐队", "4:12"), ("纸飞机", "青柠檬", "3:48"),
          ("夜航船", "山外山", "5:02"), ("冬日信件", "阿岚", "4:26"),
          ("城市灯火", "夜航船队", "3:57"), ("回声", "白塔", "4:41")]
SUB_ORDERS = [("订单 9031", "Pro 年付 · 续费", "¥29,880"), ("订单 9030", "Pro 月付 · 续费", "¥9,640"), ("订单 9029", "团队版 5 席 · 新购", "¥5,990"), ("订单 9028", "Pro 月付 · 新购", "¥1,920"), ("订单 9027", "教育优惠 · 新购", "¥780")]
ORDERS = [("订单 8126", "冻干鸡胸 ×2 · 已发货", "¥138"),
          ("订单 8125", "豆腐猫砂 6L · 待揽收", "¥39"),
          ("订单 8124", "牵引绳反光款 · 已签收", "¥59"),
          ("订单 8123", "磨牙棒洁齿款 · 已签收", "¥45"),
          ("订单 8122", "宠物湿巾 80 抽 · 退款中", "¥25")]
REPOS = [("ymt-ui-style-system", "85 种 UI 风格技能", "★ 1.2k"),
         ("yangmao-ops", "运营工作台", "★ 86"),
         ("price-watch", "订阅价格监测", "★ 342"),
         ("free-quota-list", "免费额度汇总", "★ 2.1k"),
         ("relay-compare", "中转站对比数据", "★ 518")]
QUEUE_ROWS = [("免费额度又更新了", "热榜 · 2.4 万讨论", "热"),
              ("中转站价格集体下调", "热榜 · 1.8 万讨论", "热"),
              ("本地模型跑分实测", "热榜 · 9,620 讨论", "新"),
              ("订阅续费避坑清单", "热榜 · 7,410 讨论", "新"),
              ("开源省钱工具合集", "热榜 · 5,286 讨论", "—")]
FEED_POSTS = [("冬日陶艺课结业作品", "阿岚 · 12 分钟前", "1,284"),
              ("京都町屋民宿实拍", "纸飞机 · 38 分钟前", "2,460"),
              ("江边晨雾 6 点", "白塔 · 1 小时前", "3,102"),
              ("碳板鞋 200 公里报告", "夜跑者 · 2 小时前", "1,756"),
              ("猫砂除臭实测一周", "团团 · 3 小时前", "3,864")]
COMMENTS = [("阿岚", "灰度比例能不能再小一点", "12 赞"),
            ("白塔", "接口文档更新了，看最新版", "8 赞"),
            ("纸飞机", "文案第二段可以再短些", "5 赞"),
            ("夜跑者", "周五我也在，帮忙盯监控", "3 赞")]
TICKETS = [("支付页联调阻塞", "高优先级 · 阿岚", "处理中"),
           ("导出报表字段缺失", "中优先级 · 白塔", "待处理"),
           ("移动端按钮遮挡", "中优先级 · 你", "处理中"),
           ("灰度名单导入失败", "低优先级 · 阿岚", "已解决")]
INBOX_ROWS = [("发版评审通过", "系统通知 · 16:20", "未读"),
              ("阿岚 提到了你", "产品小群 · 16:09", "未读"),
              ("周报已生成", "运营台 · 09:00", "已读"),
              ("灰度监控日报", "系统通知 · 08:30", "已读")]
ISSUES = [("支付页联调", "本周发版 · 阿岚", "进行中"),
          ("价格对比表更新", "内容运营 · 你", "待办"),
          ("移动端遮挡修复", "本周发版 · 白塔", "进行中"),
          ("免费额度核价", "内容运营 · 你", "已完成")]
DEPLOYS = [("生产环境 v2.4.1", "main · 12 分钟前", "成功"),
           ("预览环境 pr-128", "feature/pay · 40 分钟前", "成功"),
           ("生产环境 v2.4.0", "main · 昨天", "成功"),
           ("预览环境 pr-127", "fix/mobile · 昨天", "失败")]
TIMELINE_EVENTS = [("2026 冬日展", "42 幅作品 · 已开展", "12月"),
                   ("2025 雾岛个展", "28 幅作品", "10月"),
                   ("2025 城市摄影节", "入围单元展", "6月"),
                   ("2024 老城纪实", "36 幅作品", "11月"),
                   ("2024 夜市系列", "24 幅作品", "8月")]
SETTINGS_ROWS = [("专注模式", "勿扰 · 定时", "已开启"),
                 ("屏幕使用时间", "今日 3 小时 12 分", "查看"),
                 ("消息通知", "新消息提醒", "已开启"),
                 ("深色模式", "跟随系统", "自动"),
                 ("自动同步", "多设备同步", "已开启"),
                 ("隐私", "仅好友可见", "已设置"),
                 ("语言", "简体中文", "—")]
PRICING_TIERS = [("免费版", "不限篇数 · 本地存储", "¥0"),
                 ("专业版", "同步 + 版本历史", "¥98/年"),
                 ("团队版", "协作 + 权限管理", "¥298/年")]


def pick_data(slug, family):
    scene, _ = split_slug(slug)
    if family == "shop":
        pool = SHOP
    elif family == "poster":
        pool = LANDING
    elif family in ("mobile",):
        pool = APP
    elif family == "chat":
        pool = CHAT
    elif family in ("document", "newspaper"):
        pool = DOC
    elif family == "feed":
        pool = OPS
    else:
        pool = OPS
    idx = int(hashlib.md5(slug.encode()).hexdigest(), 16) % len(pool)
    # scene nudges so same-pool neighbours differ
    if scene == "music":
        idx = 2
    if scene == "game":
        idx = 3
    if scene == "editor":
        idx = 0
    if scene == "app" and idx == 3:
        idx = 0
    if family == "feed":
        idx = 0
    return pool[idx]


# ---------------------------------------------------------------- style layer
SERIF = {"claude", "retro-newspaper", "wabi-sabi", "art-deco", "bauhaus",
         "skeuomorphism", "hand-drawn"}
MONO = {"terminal", "pixel-art", "cyberpunk", "cursor"}
ROUNDED = {"claymorphism", "y2k", "neumorphism", "xiaohongshu", "workbuddy"}


def font_stack(style):
    if style in MONO:
        return ('"JetBrains Mono",ui-monospace,"SF Mono",Menlo,'
                '"Noto Sans Mono CJK SC",monospace')
    if style in SERIF:
        return ('Georgia,"Songti SC","STSong","Noto Serif CJK SC",serif')
    if style in ROUNDED:
        return ('ui-rounded,"SF Pro Rounded",-apple-system,"PingFang SC",'
                '"Noto Sans CJK SC",sans-serif')
    return ('-apple-system,"SF Pro Text","PingFang SC",'
            '"Noto Sans CJK SC","Microsoft YaHei",sans-serif')


def motion_params(style_info):
    fade = style_info["motion"].get("fade_in", "200ms")
    m = re.search(r"(\d+)", fade)
    dur = int(m.group(1)) if m else 200
    lift = style_info["motion"].get("hover_lift", "2px")
    m2 = re.search(r"(\d+)", lift)
    lift_px = int(m2.group(1)) if m2 else 2
    ease = "cubic-bezier(.2,.8,.25,1)"
    if dur <= 140:
        ease = "cubic-bezier(.3,0,.2,1)"
    elif dur >= 350:
        ease = "cubic-bezier(.16,1,.3,1)"
    return dur, lift_px, ease


# Signature material CSS per style (on top of family layout).
# Gradient-clipped text (y2k chrome h1, gemini .grad): EVERY gradient
# stop must clear 4.5:1 against the darkest ground it can sit on, not
# just the median glyph pixel. The old y2k stops #5a5a8a/#8a8ab8 were
# 3.5/1.8 against the #c0c0c0 bg stop; locally the dark middle band
# dominated the rendered-pixel median and passed, in CI's font
# environment landing-y2k's h1 (1180+390 = 2 nodes) measured 2.95.
# Current y2k stops are >=4.9 vs #c0c0c0, chrome banding kept.
STYLE_CSS = {
 "macos": ".card,.panel{backdrop-filter:blur(20px) saturate(1.8)}body{background-image:radial-gradient(600px 400px at 15% 0%,rgba(0,113,227,.14),transparent 60%),radial-gradient(500px 380px at 90% 100%,rgba(255,149,0,.12),transparent 60%)}.navitem .ic{color:#fff;background:var(--accent);border-radius:6px;padding:3px;width:24px;height:24px}.navitem:nth-child(2) .ic{background:#34c759}.navitem:nth-child(3) .ic{background:#ff9500}.navitem:nth-child(4) .ic{background:#af52de}.navitem:nth-child(5) .ic{background:#ff2d55}",
 "fluent": ".card,.panel{backdrop-filter:blur(24px) saturate(1.4);border-radius:8px}body{background-image:radial-gradient(700px 420px at 80% -5%,rgba(0,103,184,.20),transparent 60%),radial-gradient(520px 360px at 5% 105%,rgba(0,180,216,.16),transparent 60%)}.btn,.chip{border-radius:6px}.navitem.on{box-shadow:inset 3px 0 0 var(--accent)}",
 "material": ".card,.panel{border:none;box-shadow:0 1px 3px rgba(0,0,0,.14),0 6px 18px rgba(0,0,0,.08)}.btn{border-radius:999px;text-transform:none}.fab{position:fixed;right:22px;bottom:92px;width:56px;height:56px;border-radius:16px;background:var(--accent);color:var(--accent-ink);border:none;box-shadow:0 6px 16px rgba(0,0,0,.28);display:grid;place-items:center;cursor:pointer;z-index:6}.fab .ic{width:26px;height:26px}",
 "terminal": "body{background-image:repeating-linear-gradient(0deg,rgba(0,255,102,.025) 0 1px,transparent 1px 3px)}.card,.panel{border:1px solid rgba(0,255,102,.35);box-shadow:none;border-radius:0}.btn,.chip,input,textarea{border-radius:0!important}.cursor{display:inline-block;width:9px;height:18px;background:var(--accent);vertical-align:-3px;animation:blink 1.05s steps(1) infinite}@keyframes blink{50%{opacity:0}}",
 "neumorphism": ".card,.panel{border:none;box-shadow:8px 8px 16px #b8bcc4,-8px -8px 16px #ffffff}.btn{border:none;box-shadow:5px 5px 10px #b8bcc4,-5px -5px 10px #ffffff;background:var(--bg);color:var(--text)}.btn:active{box-shadow:inset 4px 4px 8px #b8bcc4,inset -4px -4px 8px #ffffff}.inset{box-shadow:inset 5px 5px 10px #b8bcc4,inset -5px -5px 10px #ffffff;border:none!important}",
 "cyberpunk": "body{background-image:repeating-linear-gradient(0deg,rgba(0,255,255,.04) 0 1px,transparent 1px 4px),radial-gradient(600px 360px at 85% 0%,rgba(255,0,255,.18),transparent 60%)}.card,.panel{border:1px solid rgba(0,255,255,.45);box-shadow:0 0 14px rgba(0,255,255,.18),inset 0 0 18px rgba(255,0,255,.06);clip-path:polygon(0 0,calc(100% - 14px) 0,100% 14px,100% 100%,14px 100%,0 calc(100% - 14px))}h1,h2{text-shadow:2px 0 rgba(255,0,255,.65),-2px 0 rgba(0,255,255,.65);letter-spacing:.04em}",
 "liquid-glass": "body{background-image:radial-gradient(520px 340px at 12% 8%,rgba(255,255,255,.55),transparent 60%),radial-gradient(460px 320px at 88% 88%,rgba(255,182,213,.5),transparent 60%)}.card,.panel{backdrop-filter:blur(18px) saturate(1.7);border:1px solid rgba(255,255,255,.65);box-shadow:inset 0 1px 0 rgba(255,255,255,.9),inset 0 -12px 24px rgba(255,255,255,.18),0 12px 32px rgba(60,60,140,.16);border-radius:26px}.btn,.chip,.navitem{border-radius:999px}.btn{background:rgba(255,255,255,.55);color:var(--text);backdrop-filter:blur(14px);border:1px solid rgba(255,255,255,.8)}",
 "retro-newspaper": ".card,.panel{border:none;border-top:3px double var(--text);border-bottom:1px solid var(--text);box-shadow:none;border-radius:0;background:transparent}h1{font-weight:900;letter-spacing:.01em}.rule{border-top:1px solid var(--text);border-bottom:3px double var(--text);height:5px}.btn{background:var(--text);color:var(--bg);border-radius:0}.chip{border:1px solid var(--text);border-radius:0;background:transparent;color:var(--text)}",
 "bauhaus": ".card,.panel{border:2.5px solid #000;box-shadow:6px 6px 0 #000;border-radius:0}.btn{border:2.5px solid #000;border-radius:0;box-shadow:4px 4px 0 #000}.chip{border:2px solid #000;border-radius:0}.geo{display:flex;gap:14px;align-items:center}.geo i{display:block}.geo .c{width:44px;height:44px;border-radius:50%;background:#e63946;border:2.5px solid #000}.geo .s{width:40px;height:40px;background:#f4c20d;border:2.5px solid #000}.geo .t{width:0;height:0;border-left:24px solid transparent;border-right:24px solid transparent;border-bottom:42px solid #1d4ed8}",
 "swiss": ".card,.panel{border:none;border-top:2px solid #000;box-shadow:none;border-radius:0;background:transparent;padding-left:0;padding-right:0}h1{font-weight:800;letter-spacing:-.03em}.btn{background:#e2001a;border-radius:0}.chip{border-radius:0;background:#000;color:#fff}.sq{display:inline-block;width:14px;height:14px;background:#e2001a;vertical-align:-2px;margin-right:10px}",
 "memphis": "body{background-image:radial-gradient(rgba(0,0,0,.16) 2.2px,transparent 2.6px);background-size:26px 26px}.card,.panel{border:2.5px solid #000;box-shadow:5px 5px 0 #000}.btn{border:2.5px solid #000;box-shadow:3px 3px 0 #000;color:#000}.zig{height:14px;background:linear-gradient(135deg,transparent 33.33%,#00b8a9 33.33%,#00b8a9 66.66%,transparent 66.66%),linear-gradient(45deg,transparent 33.33%,#00b8a9 33.33%,#00b8a9 66.66%,transparent 66.66%);background-size:20px 40px;background-position:0 -20px}",
 "y2k": "body{background-image:radial-gradient(420px 280px at 85% 5%,rgba(255,255,255,.8),transparent 60%)}.card,.panel{backdrop-filter:blur(14px);border:1.5px solid rgba(255,255,255,.85);box-shadow:inset 0 1px 0 #fff,0 10px 26px rgba(255,110,199,.28);border-radius:24px}.btn{background:linear-gradient(180deg,#fdfdff,#c9c9dc 55%,#f2f2fa);color:#222244;border:1px solid #aab;border-radius:999px;box-shadow:inset 0 1px 0 #fff,0 4px 12px rgba(120,120,180,.35)}h1{background:linear-gradient(180deg,#3d3d6b,#171733 55%,#44447a);-webkit-background-clip:text;background-clip:text;color:transparent}",
 "vaporwave": "body{background-image:linear-gradient(rgba(1,205,254,.14) 1px,transparent 1px),linear-gradient(90deg,rgba(255,113,206,.14) 1px,transparent 1px);background-size:44px 44px}.card,.panel{border:1px solid rgba(1,205,254,.5);box-shadow:0 0 20px rgba(255,113,206,.35);backdrop-filter:blur(8px)}h1{text-shadow:0 0 18px rgba(255,113,206,.8),3px 3px 0 rgba(1,205,254,.55);letter-spacing:.06em}.sun{width:120px;height:120px;border-radius:50%;background:linear-gradient(180deg,#ffd319,#ff2975);-webkit-mask:repeating-linear-gradient(0deg,#000 0 14px,transparent 14px 19px);mask:repeating-linear-gradient(0deg,#000 0 14px,transparent 14px 19px)}",
 "claymorphism": ".card,.panel{border:none;border-radius:32px;box-shadow:10px 12px 24px rgba(255,143,171,.28),inset 3px 3px 6px rgba(255,255,255,.95),inset -6px -8px 14px rgba(255,143,171,.18)}.btn{border-radius:999px;box-shadow:0 6px 0 rgba(214,90,130,.55),inset 2px 2px 4px rgba(255,255,255,.8);color:#40242f}.btn:active{transform:translateY(4px);box-shadow:0 2px 0 rgba(214,90,130,.55)}.chip{border-radius:999px}",
 "skeuomorphism": "body{background-image:repeating-linear-gradient(45deg,rgba(0,0,0,.10) 0 2px,transparent 2px 5px),repeating-linear-gradient(-45deg,rgba(255,255,255,.03) 0 2px,transparent 2px 5px)}.card,.panel{border:1px solid rgba(0,0,0,.55);box-shadow:inset 0 1px 0 rgba(255,255,255,.22),inset 0 0 0 6px rgba(0,0,0,.12),0 6px 14px rgba(0,0,0,.5);outline:1.5px dashed rgba(245,230,211,.5);outline-offset:-9px}.btn{background:linear-gradient(180deg,#8a6d4a,#5a4636);border:1px solid #2c2119;box-shadow:inset 0 1px 0 rgba(255,255,255,.35),0 3px 6px rgba(0,0,0,.5);color:#f5e6d3;text-shadow:0 -1px 0 rgba(0,0,0,.6)}",
 "flat-design": ".card,.panel{border:none;box-shadow:none}.btn{border-radius:4px}.chip{border-radius:4px}.navitem.on{background:var(--accent);color:var(--accent-ink)}",
 "art-deco": ".card,.panel{border:1px solid rgba(212,175,55,.65);outline:1px solid rgba(212,175,55,.35);outline-offset:4px;box-shadow:none;border-radius:0;background:#141414}h1,h2{letter-spacing:.14em;text-transform:uppercase;color:#f5e6c8}.btn{background:transparent;border:1px solid #d4af37;color:#d4af37;border-radius:0;letter-spacing:.12em}.dia{display:flex;align-items:center;gap:12px;color:#d4af37}.dia:before,.dia:after{content:'';flex:1;border-top:1px solid rgba(212,175,55,.6)}.dia i{width:10px;height:10px;background:#d4af37;transform:rotate(45deg);display:block}",
 "wabi-sabi": ".card,.panel{border:none;box-shadow:none;background:transparent;border-bottom:1px solid rgba(58,54,48,.18);border-radius:0}body{line-height:1.9}.btn{background:transparent;border:1px solid var(--text);color:var(--text);border-radius:2px}.enso{width:74px;height:74px;border-radius:50%;border:7px solid rgba(122,106,83,.55);border-top-color:transparent;transform:rotate(38deg)}",
 "pixel-art": ".card,.panel{border:3px solid #000;box-shadow:5px 5px 0 #000;border-radius:0;image-rendering:pixelated}.btn{border:3px solid #000;box-shadow:4px 4px 0 #000;border-radius:0;color:#0b0b1e}.btn:active{transform:translate(3px,3px);box-shadow:1px 1px 0 #000}.chip{border-radius:0;border:2px solid #000}.pxbar{height:16px;border:3px solid #000;background:repeating-linear-gradient(90deg,var(--accent) 0 14px,transparent 14px 18px)}",
 "hand-drawn": ".card,.panel{border:2px solid #222;border-radius:255px 15px 225px 15px/15px 225px 15px 255px;box-shadow:3px 3px 0 rgba(0,0,0,.14)}.btn{border:2px solid #222;border-radius:255px 15px 225px 15px/15px 225px 15px 255px;color:var(--accent-ink)}.note{background:#fff3a6;border:2px solid #222;padding:14px 16px;transform:rotate(-1.6deg);box-shadow:3px 4px 0 rgba(0,0,0,.14);color:#222}.note:before{content:'';display:block;width:74px;height:20px;background:rgba(255,209,102,.75);margin:-24px auto 6px;transform:rotate(2deg)}",
 "chatgpt": ".card,.panel{border:1px solid #e5e5e5;box-shadow:none;border-radius:18px}.btn{background:#0d0d0d;color:#fff;border-radius:999px}.chip{background:#f4f4f4;color:#0d0d0d;border:none}.bubble-u{background:#f4f4f4!important;border:none!important}",
 "claude": ".card,.panel{border:1px solid rgba(107,95,79,.22);box-shadow:0 1px 4px rgba(60,45,25,.07);border-radius:16px}body{line-height:1.75}.btn{background:var(--accent);color:var(--accent-ink);border-radius:999px}.chip{background:#efe7da;color:#2b2620;border:none}",
 "gemini": ".card,.panel{border:1px solid #e3e8f2;box-shadow:0 2px 16px rgba(66,133,244,.10);border-radius:24px}.btn{background:linear-gradient(90deg,#2b5fc7,#7b4fa6,#b03a48);color:#fff;border-radius:999px}.grad{background:linear-gradient(90deg,#2b5fc7,#7b4fa6,#b03a48);-webkit-background-clip:text;background-clip:text;color:transparent}.chip{background:#f0f4f9;border:none;color:#1f1f1f}",
 "workbuddy": ".card,.panel{border:1px solid #ececec;box-shadow:0 2px 12px rgba(0,0,0,.05);border-radius:20px}.btn{background:#1a1a1a;color:#fff;border-radius:999px}.working{display:inline-flex;align-items:center;gap:8px;background:#f3f3f3;border-radius:999px;padding:7px 14px;font-size:13px}.working i{width:8px;height:8px;border-radius:50%;background:#1a1a1a;animation:pulse 1.2s ease-in-out infinite}@keyframes pulse{50%{opacity:.25}}",
 "perplexity": ".card,.panel{border:1px solid #e6e6dd;box-shadow:none;border-radius:16px}.btn{background:var(--accent);color:var(--accent-ink);border-radius:999px}.src{display:flex;gap:10px;flex-wrap:wrap}.src a{flex:1 1 150px;background:#f3f3ee;border:1px solid #e6e6dd;border-radius:12px;padding:12px;color:var(--text);text-decoration:none;min-height:44px}.cite{display:inline-grid;place-items:center;min-width:20px;height:20px;border-radius:6px;background:#e8f0ef;color:#14555f;font-size:12px;font-weight:700;vertical-align:2px;margin:0 2px}",
 "grok": ".card,.panel{border:1px solid #ececec;box-shadow:0 2px 14px rgba(0,0,0,.05);border-radius:18px}.btn{background:#0a0a0a;color:#fff;border-radius:999px}.modes{display:flex;gap:8px}.modes button{flex:1;min-height:48px;border-radius:999px;border:1px solid #e2e2e2;background:#fff;font:inherit;font-weight:600;cursor:pointer}.modes button.on{background:#0a0a0a;color:#fff}",
 "cursor": ".card,.panel{border:1px solid #e7e2d9;box-shadow:0 2px 14px rgba(26,22,16,.06);border-radius:12px}.btn{background:#1a1a1a;color:#fff;border-radius:8px}.diff{font-family:ui-monospace,Menlo,monospace;font-size:13px;line-height:1.7;overflow-x:auto}.diff .add{background:#e6f4ea;color:#14532d}.diff .del{background:#fdecec;color:#7f1d1d}",
 "feishu": ".card,.panel{border:1px solid #e8eaed;box-shadow:0 2px 10px rgba(31,35,41,.06);border-radius:10px}.btn{background:var(--accent);color:var(--accent-ink);border-radius:8px}.badge{display:inline-grid;place-items:center;min-width:20px;height:20px;padding:0 6px;border-radius:999px;background:#c92a30;color:#fff;font-size:12px;font-weight:700}",
 "xiaohongshu": ".card,.panel{border:1px solid #f0f0f0;box-shadow:0 1px 6px rgba(38,38,38,.05);border-radius:12px}.btn{background:var(--accent);color:var(--accent-ink);border-radius:999px}.plusbtn{width:48px;height:38px;border-radius:11px;background:#ff2442;color:#fff;border:none;display:grid;place-items:center;cursor:pointer}.plusbtn .ic{width:24px;height:24px}",
 "linear-dark": ".card,.panel{border:1px solid #23252a;box-shadow:none;border-radius:10px}.btn{background:var(--accent);color:var(--accent-ink);border-radius:8px}kbd{border:1px solid #33363d;border-bottom-width:2px;border-radius:5px;padding:1px 6px;font-size:12px}",
 "glass": "body{background-image:radial-gradient(480px 320px at 15% 10%,rgba(255,190,230,.35),transparent 60%),radial-gradient(440px 300px at 88% 85%,rgba(120,200,255,.32),transparent 60%)}.card,.panel{background:rgba(38,24,84,.62);color:#fff;backdrop-filter:blur(22px) saturate(1.6);border:1px solid rgba(255,255,255,.4)}.card .muted,.panel .muted{color:#ffffff}.chip{background:rgba(38,24,84,.55);color:#fff}",
 "stripe": ".card,.panel{border:1px solid #e6ebf1;box-shadow:0 2px 8px rgba(26,31,54,.06)}.btn{background:var(--accent);color:var(--accent-ink);border-radius:999px}.slant{height:120px;background:linear-gradient(115deg,#635bff,#00d4ff 55%,#7a73ff);clip-path:polygon(0 18%,100% 0,100% 82%,0 100%)}",
 "notion": ".card,.panel{border:none;box-shadow:none;background:transparent}.btn{background:#37352f;color:#fff;border-radius:6px}.chip{background:#f1f0ec;color:#37352f;border:none;border-radius:4px}",
 "brutalist": ".card,.panel{border:3px solid #000;box-shadow:6px 6px 0 #000;border-radius:0}.btn{border:3px solid #000;box-shadow:4px 4px 0 #000;border-radius:0;color:#000}",
 "muse": ".card,.panel{border:1px solid #e4e5e8;box-shadow:0 2px 14px rgba(20,24,32,.07);border-radius:20px}.btn{background:var(--accent);color:var(--accent-ink);border-radius:999px}",
}


# ---------------------------------------------------------------- components
def stats_html(data):
    cells = "".join(
        f'<div class="stat"><span class="sl">{esc(l)}</span>'
        f'<strong class="sv">{esc(v)}</strong>'
        f'<span class="sd">{esc(d)}</span></div>'
        for l, v, d in data[3])
    return f'<section class="stats" aria-label="关键数字">{cells}</section>'


def chart_svg(series, kind="line"):
    w, h, pad, pad_b = 560, 208, 18, 46
    mx = max(series) * 1.15
    pts = [(pad + i * (w - 2 * pad) / (len(series) - 1),
            h - pad_b - v / mx * (h - pad - pad_b))
           for i, v in enumerate(series)]
    grid = "".join(
        f'<line x1="{pad}" y1="{pad + i * (h - pad - pad_b) / 3:.0f}" '
        f'x2="{w - pad}" y2="{pad + i * (h - pad - pad_b) / 3:.0f}" '
        f'class="gridline"/>' for i in range(4))
    labels = "".join(
        f'<text x="{x:.0f}" y="{h - 12}" class="axis">'
        f'{"一二三四五六日"[i]}</text>' for i, (x, _) in enumerate(pts))
    if kind == "bar":
        bw = (w - 2 * pad) / len(series) * 0.55
        body = "".join(
            f'<rect x="{x - bw / 2:.0f}" y="{y:.0f}" width="{bw:.0f}" '
            f'height="{h - pad_b - y:.0f}" rx="4" class="bar"/>'
            for x, y in pts)
    else:
        line = " ".join(f"{x:.0f},{y:.0f}" for x, y in pts)
        area = f"{pad},{h - pad_b} {line} {w - pad},{h - pad_b}"
        dots = "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="4" '
                       f'class="dot"/>' for x, y in pts)
        body = (f'<polygon points="{area}" class="area"/>'
                f'<polyline points="{line}" class="line"/>{dots}')
    return (f'<svg class="chart" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="趋势图">{grid}{body}{labels}</svg>')


def donut_svg(pct, label):
    c = 2 * 3.14159 * 52
    filled = c * pct / 100
    return (f'<svg class="donut" viewBox="0 0 140 140" role="img" '
            f'aria-label="{esc(label)} {pct}%">'
            f'<circle cx="70" cy="70" r="52" class="donut-bg"/>'
            f'<circle cx="70" cy="70" r="52" class="donut-fg" '
            f'stroke-dasharray="{filled:.0f} {c:.0f}"/>'
            f'<text x="70" y="68" class="donut-num">{pct}%</text>'
            f'<text x="70" y="90" class="donut-lab">{esc(label)}</text></svg>')


def chart_panel(data, pct):
    return f'''<section class="panel chartpanel">
<div class="phead"><h2>{esc(data[7])}趋势</h2>
<div class="tabs" role="tablist">
<button class="tab on" data-tab="line" role="tab">折线</button>
<button class="tab" data-tab="bar" role="tab">柱状</button></div></div>
<div class="chartwrap">
<div class="tabpane on" data-pane="line">{chart_svg(data[6], "line")}</div>
<div class="tabpane" data-pane="bar">{chart_svg(data[6], "bar")}</div>
{donut_svg(pct, "达成率")}</div></section>'''


def table_html(data, heads=("项目", "状态", "数值")):
    rows = ""
    for name, meta, val in data[4]:
        rows += (f'<tr data-filter-item><td data-label="{heads[0]}">'
                 f'<span class="tname">{esc(name)}</span></td>'
                 f'<td data-label="{heads[1]}"><span class="chip">'
                 f'{esc(meta)}</span></td>'
                 f'<td data-label="{heads[2]}" class="num">{esc(val)}</td></tr>')
    return f'''<div class="tablewrap" tabindex="0"><table>
<thead><tr><th>{heads[0]}</th><th>{heads[1]}</th><th class="num">{heads[2]}</th></tr></thead>
<tbody>{rows}</tbody></table></div>
<p class="scrollhint">左右滑动看全表</p>'''


def checklist_html(data, head="待办"):
    items = "".join(
        f'<li><label class="check"><input type="checkbox"'
        f'{" checked" if i == 0 else ""}>'
        f'<span class="box">{icon("check", "ic sm")}</span>'
        f'<span class="ctext">{esc(c)}</span></label></li>'
        for i, c in enumerate(data[5]))
    return f'''<section class="panel checkpanel">
<div class="phead"><h2>{esc(head)}</h2><span class="count" data-count>1 / {len(data[5])}</span></div>
<ul class="checks">{items}</ul>
<div class="progress"><i data-progress style="width:{100 // len(data[5])}%"></i></div>
</section>'''


def search_html(placeholder="搜索"):
    return (f'<label class="search">{icon("search", "ic sm")}'
            f'<input type="search" data-search placeholder="{placeholder}" '
            f'aria-label="{placeholder}"></label>')


def sig_html(style, data):
    """The style's signature component, real and interactive."""
    t = esc(data[0])
    S = {
     "macos": '<div class="sig traffic"><button class="tdot r" data-toast="窗口保持打开" aria-label="关闭"></button><button class="tdot y" data-toast="已最小化示意" aria-label="最小化"></button><button class="tdot g" data-toast="已全屏示意" aria-label="全屏"></button><span>' + t + '</span></div>',
     "fluent": '<div class="sig"><button class="btn" data-toast="亚克力材质已开启">亚克力</button><button class="btn ghost" data-toast="云母材质已开启">云母</button></div>',
     "material": '<button class="fab" data-toast="新建一项" aria-label="新建">' + icon("plus") + '</button>',
     "terminal": '<p class="sig termline">$ status --today<span class="cursor" aria-hidden="true"></span></p>',
     "neumorphism": '<div class="sig"><button class="btn inset" data-toast="已切换为凹陷态">凹陷</button><button class="btn" data-toast="已切换为凸起态">凸起</button></div>',
     "cyberpunk": '<div class="sig"><span class="chip">NEON</span><span class="chip">SECTOR 7</span><button class="btn" data-toast="已进入竞技场">进入竞技场</button></div>',
     "liquid-glass": '<nav class="sig capsule" aria-label="快捷"><button class="on" data-toast="已切到概览">概览</button><button data-toast="已切到明细">明细</button><button data-toast="已切到设置">设置</button></nav>',
     "retro-newspaper": '<div class="sig rule" aria-hidden="true"></div>',
     "bauhaus": '<div class="geo sig" aria-hidden="true"><i class="c"></i><i class="s"></i><i class="t"></i></div>',
     "swiss": '<p class="sig"><span class="sq" aria-hidden="true"></span>GRID 8PT · 左对齐</p>',
     "memphis": '<div class="sig zig" aria-hidden="true"></div>',
     "y2k": '<div class="sig">' + icon("spark") + '<button class="btn" data-toast="已加入收藏">收藏</button>' + icon("star") + '</div>',
     "vaporwave": '<div class="sig sunrow"><div class="sun" aria-hidden="true"></div><span class="chip">SIDE A</span><span class="chip">1984</span></div>',
     "claymorphism": '<div class="sig"><button class="btn" data-toast="已打卡，今天也要软乎乎">打卡</button><span class="chip">连续 6 天</span></div>',
     "skeuomorphism": '<div class="sig"><button class="btn" data-toast="已写入皮面账本">记一笔</button><span class="chip">手工缝线</span></div>',
     "flat-design": '<div class="sig flatrow"><span class="flatb" style="background:#3498db"></span><span class="flatb" style="background:#e74c3c"></span><span class="flatb" style="background:#f1c40f"></span><span class="flatb" style="background:#2ecc71"></span></div>',
     "art-deco": '<div class="sig dia" aria-hidden="true"><i></i></div>',
     "wabi-sabi": '<div class="sig enso" aria-hidden="true"></div>',
     "pixel-art": '<div class="sig"><div class="pxbar" aria-hidden="true"></div><span class="chip">HP 86 / 100</span></div>',
     "hand-drawn": '<aside class="sig note">周五前把照片整理好，别忘了！</aside>',
     "chatgpt": '<div class="sig"><span class="chip">推理 · 标准</span><span class="chip">联网</span></div>',
     "claude": '<div class="sig"><span class="chip">文档已读 · 12 页</span><button class="btn ghost" data-toast="已生成摘要">摘要</button></div>',
     "gemini": '<p class="sig grad big">' + icon("spark") + ' 下午好，今天想查什么？</p>',
     "workbuddy": '<p class="sig"><span class="working"><i></i>Working · 整理周报中</span></p>',
     "perplexity": '<div class="sig src"><a href="#" data-toast="来源 1 已打开">来源 1 · 官方数据</a><a href="#" data-toast="来源 2 已打开">来源 2 · 行业报告</a><a href="#" data-toast="来源 3 已打开">来源 3 · 实测记录</a></div>',
     "grok": '<div class="sig modes" role="tablist"><button class="on" data-toast="Ask 模式">Ask</button><button data-toast="Imagine 模式">Imagine</button><button data-toast="Build 模式">Build</button></div>',
     "cursor": '<div class="sig diff panel"><div class="add">+ out[\'rate\'] = ok / total</div><div class="del">- out = df.sum()</div><div>  return out.round(3)</div></div>',
     "feishu": '<div class="sig"><span class="chip">项目群</span><span class="badge">12</span><span class="chip">日程</span><span class="badge">3</span></div>',
     "xiaohongshu": '<div class="sig"><button class="plusbtn" data-toast="发布面板已打开" aria-label="发布">' + icon("plus") + '</button><span class="chip">市集</span><span class="chip">消息</span></div>',
     "linear-dark": '<div class="sig"><button class="btn ghost" data-toast="命令面板已打开">命令面板 <kbd>⌘K</kbd></button></div>',
     "glass": '<div class="sig"><span class="chip">毛玻璃</span></div>',
     "stripe": '<div class="sig slant" aria-hidden="true"></div>',
     "notion": '<div class="sig"><button class="btn ghost" data-toast="斜杠菜单已打开">/ 插入块</button></div>',
     "brutalist": '<div class="sig"><button class="btn" data-toast="已报名">报名</button></div>',
     "muse": '<div class="sig panel"><p>审批：发布本周福利包</p><button class="btn" data-toast="已批准">批准</button> <button class="btn ghost" data-toast="已驳回">驳回</button></div>',
    }
    return S.get(style, "")


def composer_html(placeholder="发消息…"):
    return f'''<form class="composer" data-composer>
<button type="button" class="iconbtn" data-toast="附件已添加" aria-label="附件">{icon("plus")}</button>
<textarea rows="1" data-composer-input placeholder="{placeholder}" aria-label="输入消息"></textarea>
<button type="button" class="iconbtn" data-toast="语音输入已开启" aria-label="语音">{icon("mic")}</button>
<button type="submit" class="sendbtn" data-send aria-label="发送">{icon("up")}</button>
</form>'''


BOTTOM_LABELS = {
    "wechat": [("msg", "微信"), ("user", "通讯录"), ("eye", "发现"), ("user", "我")],
    "taobao": [("home", "首页"), ("cart", "购物车"), ("msg", "消息"), ("user", "我的淘宝")],
    "xiaohongshu": [("home", "首页"), ("box", "市集"), ("plus", "发布"), ("msg", "消息"), ("user", "我")],
    "douyin": [("home", "首页"), ("box", "商城"), ("plus", "发布"), ("msg", "消息"), ("user", "我")],
    "bilibili": [("home", "首页"), ("play", "动态"), ("plus", "发布"), ("msg", "消息"), ("user", "我的")],
    "instagram": [("home", "首页"), ("eye", "探索"), ("plus", "发布"), ("heart", "通知"), ("user", "主页")],
    "muse": [("home", "首页"), ("msg", "对话"), ("list", "任务"), ("bell", "通知"), ("user", "我的")],
    "ios": [("home", "今天"), ("grid", "应用"), ("search", "搜索"), ("user", "账户")],
}

def bottom_bar(data, style):
    items = BOTTOM_LABELS.get(style, data[2][:5])
    cells = []
    for i, (ic, label) in enumerate(items):
        if style == "xiaohongshu" and i == 2:
            cells.append(f'<button class="bitem pluscell" data-toast="发布面板已打开" aria-label="发布"><span class="plusbtn">{icon("plus")}</span></button>')
            continue
        cells.append(f'<button class="bitem{" on" if i == 0 else ""}" '
                     f'data-toast="已切到{esc(label)}">{icon(ic)}'
                     f'<span>{esc(label)}</span></button>')
    return f'<nav class="bottombar" aria-label="底部导航">{"".join(cells)}</nav>'


def table_rows_html(rows, heads):
    body = ""
    for r in rows:
        cells = ""
        for i, c in enumerate(r):
            cls = ' class="num"' if i == len(r) - 1 else ""
            inner = (f'<span class="chip">{esc(c)}</span>'
                     if i == 1 and len(r) == 3 else
                     f'<span class="tname">{esc(c)}</span>' if i == 0
                     else esc(c))
            cells += f'<td data-label="{esc(heads[i])}"{cls}>{inner}</td>'
        body += f"<tr data-filter-item>{cells}</tr>"
    ths = "".join(f'<th{" class=num" if i == len(heads) - 1 else ""}>'
                  f'{esc(h)}</th>' for i, h in enumerate(heads))
    return (f'<div class="tablewrap" tabindex="0"><table><thead><tr>{ths}'
            f'</tr></thead><tbody>{body}</tbody></table></div>'
            f'<p class="scrollhint">左右滑动看全表</p>')


def nav_html(data, cls="sidenav"):
    items = "".join(
        f'<button class="navitem{" on" if i == 0 else ""}" '
        f'data-toast="已切到{esc(label)}">{icon(ic)}'
        f'<span>{esc(label)}</span></button>'
        for i, (ic, label) in enumerate(data[2]))
    return f'<nav class="{cls}" aria-label="主导航">{items}</nav>'


def topbar(ctx, search_ph="搜索"):
    d = ctx["data"]
    return f'''<header class="topbar">
<div class="brand">{icon("spark")}<strong>{esc(d[0])}</strong>
<span class="sample">示例数据</span></div>
{search_html(search_ph)}
<div class="topactions">
<button class="iconbtn" data-toast="3 条新通知" aria-label="通知">{icon("bell")}<i class="dotbadge"></i></button>
<button class="btn" data-toast="已保存">保存</button></div></header>'''


def head_block(ctx):
    # Title/subtitle already shown by masthead/hero/poster: the
    # article starts at its body, it does not repeat the heading.
    if ctx.get("title_shown"):
        return ""
    ctx["title_shown"] = True
    d = ctx["data"]
    return (f'<div class="headblock"><h1>{esc(d[0])}</h1>'
            f'<p class="sub">{esc(d[1])} · 示例数据</p></div>')


# ---------------------------------------------------------------- families
def fam_sidebar(ctx):
    d, style = ctx["data"], ctx["style"]
    return f'''<div class="layout-sidebar">
<aside class="sidebar">
<div class="sidebrand">{icon("grid")}<strong>{esc(d[0])}</strong></div>
{nav_html(d)}
<div class="sidefoot"><span class="avatar">团</span><div><strong>羊毛团</strong><span class="muted">运营</span></div></div>
</aside>
<main class="main">{topbar(ctx)}
{head_block(ctx)}{sig_html(style, d)}{stats_html(d)}
<div class="grid2">{chart_panel(d, ctx["pct"])}{checklist_html(d)}</div>
<section class="panel"><div class="phead"><h2>明细</h2>
<button class="btn ghost" data-toast="已导出 CSV">{icon("download", "ic sm")}导出</button></div>
{table_html(d)}</section>
</main></div>{bottom_bar(d, style)}'''


def fam_chat(ctx):
    d, style = ctx["data"], ctx["style"]
    others = [(c[0], c[1]) for c in CHAT if c[0] != d[0]][:4]
    sessions = "".join(
        f'<button class="session{" on" if i == 0 else ""}" data-filter-item '
        f'data-toast="已打开{esc(name)}"><span class="avatar">{esc(name[0])}</span>'
        f'<span class="smeta"><strong>{esc(name)}</strong>'
        f'<span class="muted">{esc(meta)}</span></span>'
        f'{"<span class=badge>3</span>" if style == "feishu" and i == 1 else ""}'
        f'</button>'
        for i, (name, meta) in enumerate([(d[0], d[1])] + others))
    msgs = ""
    for who, text, when in d[4]:
        mine = who in ("你", "阿岚") and who == "你"
        msgs += (f'<div class="msg{" mine" if mine else ""}">'
                 f'<span class="avatar">{esc(who[0])}</span>'
                 f'<div class="bubble{" bubble-u" if mine else ""}">'
                 f'<p>{esc(text)}</p><time>{esc(when)}</time></div></div>')
    rows = [(c, "已完成" if i == 0 else "待办", f"12月{16 + i}日")
            for i, c in enumerate(d[5])]
    return f'''<div class="layout-chat">
<aside class="sidebar chatside">
<div class="sidebrand">{icon("msg")}<strong>对话</strong>
<button class="iconbtn" data-toast="新对话已创建" aria-label="新对话">{icon("plus")}</button></div>
{search_html("搜索对话")}
<div class="sessions">{sessions}</div>
<div class="sidefoot"><span class="avatar">团</span><div><strong>羊毛团</strong><span class="muted">工作区</span></div></div>
</aside>
<main class="main chatmain">{topbar(ctx, "搜索消息")}
{stats_html(d)}{sig_html(style, d)}
<section class="stream" data-stream aria-label="对话记录">{msgs}</section>
{composer_html()}
<div class="grid2">{chart_panel(d, ctx["pct"])}{checklist_html(d)}</div>
<section class="panel"><div class="phead"><h2>事项</h2></div>
{table_rows_html(rows, ("事项", "状态", "日期"))}</section>
</main></div>{bottom_bar(d, style)}'''


def doc_paras(ctx):
    d = ctx["data"]
    if ctx.get("is_chat"):
        return [
            f"围绕「{d[0]}」，先把结论摆在前面：{d[1]}，关键数字都对得上，"
            "细节在来源里逐条标了出处。",
            "第二部分看分歧点。不同来源口径不一的地方单独列出来，"
            "不混在一起算平均，免得越看越糊涂。",
            "最后是下一步：能直接用的先用，拿不准的留个标记，"
            "下次追问时接着这一页往下聊。",
        ]
    items = d[4]
    names = [i[0] for i in items]
    return [
        f"{names[0]}是这一期的重点。", f"{items[0][1]}，{items[0][2]}。",
        "细节都记在下面，照片和时间都对得上。",
        f"{names[1]}和{names[2]}放在一起看。", "差别就清楚了，各有各的好。",
        f"{names[3]}是意外之喜。", "原计划里没有这一项。",
        "临时加进来，反而记得最牢。",
        f"{names[4]}还没收尾，下期接着写。",
        "拿不准的地方标了问号，不装作确定。",
    ]


def fam_document(ctx):
    d, style = ctx["data"], ctx["style"]
    paras = "".join(f"<p>{esc(p)}</p>" for p in doc_paras(ctx)[1:])
    outline = "".join(
        f'<button class="navitem{" on" if i == 0 else ""}" '
        f'data-toast="已跳到{esc(name)}">{icon("doc")}<span>{esc(name)}</span></button>'
        for i, (name, _, _) in enumerate(d[4][:5]))
    cite = ('<span class="cite">1</span>' if style == "perplexity" else "")
    return f'''<div class="layout-doc">
<aside class="sidebar docside">
<div class="sidebrand">{icon("book")}<strong>目录</strong></div>
<nav class="sidenav" aria-label="目录">{outline}</nav>
<div class="sidefoot"><span class="avatar">团</span><div><strong>羊毛团</strong><span class="muted">工作区</span></div></div>
</aside>
<main class="main docmain">{topbar(ctx, "搜索文档")}
<article class="article">{head_block(ctx)}{sig_html(style, d)}
{stats_html(d)}
<p class="lead">{esc(doc_paras(ctx)[0])}{cite}</p>{paras}
{chart_panel(d, ctx["pct"])}
<section class="panel"><div class="phead"><h2>明细</h2>
<button class="btn ghost" data-toast="已导出">{icon("download", "ic sm")}导出</button></div>
{table_html(d)}</section>
{checklist_html(d)}
</article></main></div>{bottom_bar(d, style)}'''


def fam_poster(ctx):
    d, style = ctx["data"], ctx["style"]
    cards = "".join(
        f'<article class="card itemcard" data-filter-item>'
        f'<span class="chip">{esc(meta)}</span><h3>{esc(name)}</h3>'
        f'<p class="price">{esc(val)}</p>'
        f'<button class="btn" data-toast="已加入{esc(name)}">加入</button></article>'
        for name, meta, val in d[4][:3])
    return f'''<div class="layout-poster">
<header class="posternav"><div class="brand">{icon("spark")}<strong>{esc(d[0])}</strong></div>
{nav_html(d, "topnav")}{search_html("搜索")}
<button class="btn" data-toast="报名已提交">报名</button></header>
<main class="main postermain">
<section class="hero"><p class="sub">{esc(d[1])} · 示例数据</p>
<h1 class="bigtitle">{esc(d[0])}</h1>{sig_html(style, d)}
<div class="herocta"><button class="btn big" data-toast="报名已提交">立即报名{icon("arrow", "ic sm")}</button>
<button class="btn ghost big" data-toast="日程已加入日历">{icon("cal", "ic sm")}加入日历</button></div>
{stats_html(d)}</section>
<section class="grid3">{cards}</section>
<div class="grid2">{chart_panel(d, ctx["pct"])}{checklist_html(d)}</div>
<section class="panel"><div class="phead"><h2>安排</h2></div>
{table_html(d, ("项目", "说明", "数值"))}</section>
</main></div>{bottom_bar(d, style)}'''


def fam_shop(ctx):
    d, style = ctx["data"], ctx["style"]
    hues = [18, 150, 210, 280, 36, 96]
    products = ""
    for i, (name, meta, val) in enumerate(d[4]):
        products += f'''<article class="card product" data-filter-item>
<div class="cover" style="background:linear-gradient(140deg,hsl({hues[i % len(hues)]} 62% 72%),hsl({hues[i] + 40} 58% 52%))">
<span class="covernum">{esc(val)}</span>
<button class="iconbtn like" data-like aria-label="收藏{esc(name)}">{icon("heart")}</button></div>
<h3>{esc(name)}</h3><p class="muted">{esc(meta)}</p>
<div class="buyrow"><strong class="price">{esc(val)}</strong>
<span class="qty"><button data-qty="-1" aria-label="减少">−</button><b data-qty-num>1</b><button data-qty="1" aria-label="增加">+</button></span></div>
<button class="btn wide" data-toast="已加入购物车：{esc(name)}">{icon("cart", "ic sm")}加入购物车</button>
</article>'''
    orders = [(f"订单 {2841 + i} · {name}", "待发货" if i < 2 else "已发货", val)
              for i, (name, _, val) in enumerate(d[4][:5])]
    chips = "".join(f'<button class="chip{" on" if i == 0 else ""}" '
                    f'data-toast="已切到{c}">{c}</button>'
                    for i, c in enumerate(["全部", "热卖", "新品", "礼盒", "清仓"]))
    return f'''<div class="layout-shop">
<header class="topbar shopbar"><div class="brand">{icon("box")}<strong>{esc(d[0])}</strong>
<span class="sample">示例数据</span></div>{search_html("搜索商品")}
<div class="topactions"><button class="iconbtn" data-toast="购物车 3 件" aria-label="购物车">{icon("cart")}<i class="dotbadge"></i></button>
<button class="btn" data-toast="结算页已打开">结算</button></div></header>
<main class="main shopmain">{head_block(ctx)}{sig_html(style, d)}
{stats_html(d)}<div class="chiprow">{chips}</div>
<section class="grid3 products">{products}</section>
<div class="grid2">{chart_panel(d, ctx["pct"])}{checklist_html(d)}</div>
<section class="panel"><div class="phead"><h2>订单</h2>
<button class="btn ghost" data-toast="面单已打印">{icon("download", "ic sm")}打印面单</button></div>
{table_rows_html(orders, ("订单", "状态", "金额"))}</section>
</main></div>{bottom_bar(d, style)}'''


def fam_mobile(ctx):
    d, style, scene = ctx["data"], ctx["style"], ctx["scene"]
    player = ""
    if scene == "music":
        player = f'''<section class="panel player">
<div class="sun" aria-hidden="true"></div>
<div><strong>{esc(d[4][0][0])}</strong><p class="muted">{esc(d[4][0][1])}</p></div>
<div class="track"><i style="width:46%"></i></div>
<div class="playrow"><button class="iconbtn" data-toast="上一首" aria-label="上一首">{icon("arrow")}</button>
<button class="playbtn" data-play aria-label="播放或暂停">{icon("play")}</button>
<button class="iconbtn" data-toast="下一首" aria-label="下一首">{icon("arrow")}</button></div>
</section>'''
    rows = [(name, meta, val) for name, meta, val in d[4]]
    return f'''<div class="layout-mobile"><div class="phone">
<header class="phonehead"><div class="brand">{icon("spark")}<strong>{esc(d[0])}</strong></div>
<button class="iconbtn" data-toast="2 条新通知" aria-label="通知">{icon("bell")}<i class="dotbadge"></i></button></header>
<main class="phonemain">{head_block(ctx)}{search_html("搜索")}
{sig_html(style, d)}{player}{stats_html(d)}
{chart_panel(d, ctx["pct"])}
<section class="panel"><div class="phead"><h2>明细</h2></div>
{table_rows_html(rows, ("项目", "说明", "数值"))}</section>
{checklist_html(d)}
<button class="btn wide big" data-toast="已同步到云端">同步数据</button>
</main>{bottom_bar(d, style)}</div></div>'''


def fam_editor(ctx):
    d, style = ctx["data"], ctx["style"]
    files = "".join(
        f'<button class="navitem{" on" if i == 0 else ""}" data-filter-item '
        f'data-toast="已打开 {f}">{icon("doc")}<span>{f}</span></button>'
        for i, f in enumerate(CODE_FILES))
    lines = ""
    for i, (code, mark) in enumerate(CODE_LINES, 1):
        cls = "add" if mark == "+" else "del" if mark == "-" else ""
        lines += (f'<div class="codeline {cls}"><span class="ln">{i}</span>'
                  f'<code>{esc(code) or " "}</code></div>')
    problems = [("app.py 第 6 行", "警告", "变量未用"), ("data.py 第 12 行", "提示", "类型可标注"),
                ("chart.py 第 4 行", "警告", "导入未用"), ("test_app.py", "通过", "18 项")]
    return f'''<div class="layout-editor">
<aside class="activity" aria-label="活动栏">
<button class="iconbtn on" data-toast="资源管理器" aria-label="资源管理器">{icon("folder")}</button>
<button class="iconbtn" data-toast="搜索" aria-label="搜索">{icon("search")}</button>
<button class="iconbtn" data-toast="源代码管理" aria-label="源代码管理">{icon("code")}</button>
<button class="iconbtn" data-toast="设置" aria-label="设置">{icon("gear")}</button></aside>
<aside class="sidebar fileside"><div class="sidebrand">{icon("folder")}<strong>weekly-report</strong></div>
{search_html("搜索文件")}<nav class="sidenav" aria-label="文件">{files}</nav></aside>
<main class="main editormain">
<div class="editortabs"><button class="etab on" data-toast="app.py">app.py</button>
<button class="etab" data-toast="data.py">data.py</button>
<span class="sample">示例数据</span>
<button class="btn" data-toast="已运行，18 项测试通过">{icon("play", "ic sm")}运行</button></div>
{head_block(ctx)}{sig_html(style, d)}{stats_html(d)}
<section class="panel codepanel" aria-label="代码">{lines}</section>
<div class="grid2">{chart_panel(d, ctx["pct"])}{checklist_html(d)}</div>
<section class="panel"><div class="phead"><h2>问题</h2></div>
{table_rows_html(problems, ("位置", "级别", "说明"))}</section>
</main></div>{bottom_bar(d, style)}'''


def fam_feed(ctx):
    d, style = ctx["data"], ctx["style"]
    hues = [8, 200, 36, 160, 280, 96, 330, 52, 210, 24, 120, 300]
    heights = [210, 150, 180, 240, 160, 200, 150, 220, 190, 140, 170, 230]
    cards = ""
    for i, (title, author, likes) in enumerate(FEED_NOTES):
        cards += f'''<article class="card notecard" data-filter-item>
<div class="cover" style="height:{heights[i % len(heights)]}px;background:linear-gradient(150deg,hsl({hues[i]} 68% 74%),hsl({hues[i % len(hues)] + 46} 60% 50%))">
<span class="covernum">{esc(likes)}</span></div>
<h3>{esc(title)}</h3>
<div class="notemeta"><span class="avatar sm">{esc(author[0])}</span>
<span class="muted">{esc(author)}</span>
<button class="likebtn" data-like aria-label="点赞{esc(title)}">{icon("heart", "ic sm")}<span data-like-num>{esc(likes)}</span></button></div>
</article>'''
    chans = "".join(f'<button class="chip{" on" if i == 0 else ""}" '
                    f'data-toast="已切到{c}">{c}</button>'
                    for i, c in enumerate(["推荐", "直播", "穿搭", "旅行", "美食", "家居"]))
    rows = [(t, a, l) for t, a, l in FEED_NOTES[:5]]
    return f'''<div class="layout-feed">
<header class="feedhead"><nav class="feeds" aria-label="频道页签">
<button data-toast="关注页">关注</button><button class="on" data-toast="发现页">发现</button>
<button data-toast="附近页">附近</button></nav>
{search_html("搜索笔记")}
<button class="iconbtn" data-toast="3 条新消息" aria-label="消息">{icon("bell")}<i class="dotbadge"></i></button></header>
<main class="main feedmain">
<p class="sub">示例数据 · 12月19日</p>{sig_html(style, d)}
<div class="chiprow">{chans}</div>{stats_html(d)}
<section class="waterfall">{cards}</section>
<div class="grid2">{chart_panel(d, ctx["pct"])}{checklist_html(d)}</div>
<section class="panel"><div class="phead"><h2>热榜</h2></div>
{table_rows_html(rows, ("笔记", "作者", "点赞"))}</section>
</main></div>{bottom_bar((d[0], d[1], [("home", "首页"), ("box", "市集"),
    ("plus", "发布"), ("msg", "消息"), ("user", "我")]) + d[3:], style)}'''


def fam_terminal(ctx):
    d, style = ctx["data"], ctx["style"]
    stream = "".join(
        f'<p class="tline"><span class="tprompt">[{esc(meta)}]</span> '
        f'{esc(name)} <span class="tval">{esc(val)}</span></p>'
        for name, meta, val in d[4])
    procs = [("api-server", "运行中", "CPU 12%"), ("worker-1", "运行中", "CPU 8%"),
             ("scheduler", "运行中", "CPU 2%"), ("backup", "已完成", "03:00"),
             ("monitor", "运行中", "内存 41%")]
    return f'''<div class="layout-terminal">
<header class="termbar"><span class="tdot r"></span><span class="tdot y"></span><span class="tdot g"></span>
<strong>ops@server: ~/monitor</strong><span class="sample">示例数据</span>
{search_html("grep 进程")}</header>
<main class="main termmain">{head_block(ctx)}{sig_html(style, d)}
{stats_html(d)}
<section class="panel termstream" data-stream aria-label="命令输出">
<p class="tline"><span class="tprompt">$</span> tail -f /var/log/app.log</p>
{stream}
<p class="tline"><span class="tprompt">$</span> <span data-echo></span><span class="cursor" aria-hidden="true"></span></p>
</section>
<form class="composer termform" data-termform>
<span class="tprompt">$</span>
<input type="text" data-terminput placeholder="输入命令，回车执行" aria-label="命令输入">
<button type="submit" class="btn">执行</button></form>
<div class="grid2">{chart_panel(d, ctx["pct"])}{checklist_html(d)}</div>
<section class="panel"><div class="phead"><h2>进程</h2>
<button class="btn ghost" data-toast="已刷新进程列表">刷新</button></div>
{table_rows_html(procs, ("进程", "状态", "占用"))}</section>
</main></div>{bottom_bar(d, style)}'''


def fam_newspaper(ctx):
    d, style = ctx["data"], ctx["style"]
    heads = "".join(
        f'<article class="newsitem" data-filter-item><h3>{esc(name)}</h3>'
        f'<p class="muted">{esc(meta)} · {esc(val)}</p></article>'
        for name, meta, val in d[4])
    paras = "".join(f"<p>{esc(p)}</p>" for p in doc_paras(ctx)[1:])
    return f'''<div class="layout-paper">
<header class="masthead"><p class="dateline">2026年12月19日 · 星期六 · 示例数据</p>
<h1 class="papername">{esc(d[0])}</h1>
<p class="sub">{esc(d[1])}</p><div class="rule" aria-hidden="true"></div>
<div class="paperbar">{nav_html(d, "topnav")}{search_html("搜索报道")}</div>
</header>
<main class="main papermain">{sig_html(style, d)}{stats_html(d)}
<section class="columns"><article class="leadstory">
<h2>{esc(d[4][0][0])}</h2><p class="lead">{esc(doc_paras(ctx)[0])}</p>{paras}
</article><aside class="newslist">{heads}</aside></section>
{chart_panel(d, ctx["pct"])}
<div class="grid2"><section class="panel"><div class="phead"><h2>数据表</h2></div>
{table_html(d)}</section>{checklist_html(d)}</div>
</main></div>{bottom_bar(d, style)}'''


FAMILIES = {"sidebar": fam_sidebar, "chat": fam_chat, "document": fam_document,
            "poster": fam_poster, "shop": fam_shop, "mobile": fam_mobile,
            "editor": fam_editor, "feed": fam_feed, "terminal": fam_terminal,
            "newspaper": fam_newspaper}


# ---------------------------------------------------------------- layout grammar
# 2026-12-21 Yang: 不同风格不许共用同一排版骨架。案例按每种风格
# layout_grammar 的区域序列组装（styles/<id>.yaml），不再套 10 个
# 家族模板；通用块（KPI 四卡/搜索/保存/清单/表格）只在该风格的
# 产品逻辑真的需要时出现，禁用块由 scripts/check_layout_grammar.py 拦。
import json as _json
GRAMMAR = {}
for _f in ("grammar-a.json", "grammar-b.json", "grammar-c.json", "grammar-d.json"):
    _p = ROOT / "scripts" / _f
    if _p.is_file():
        GRAMMAR.update(_json.loads(_p.read_text(encoding="utf-8")))

SIDEBAR_REGIONS = {"icon-rail", "thread-sidebar", "channel-sidebar",
                   "file-tree", "category-rail", "library-sidebar",
                   "outline-rail", "window-sidebar", "server-rail",
                   "workspace-rail", "layers-panel"}
BOTTOM_REGIONS = {"bottom-tabs", "player-bar"}
CHAT_STYLES = {"chatgpt", "claude", "gemini", "grok", "deepseek", "kimi",
               "doubao", "qwen", "copilot", "wechat", "telegram", "muse"}
MESSENGER_STYLES = {"wechat", "telegram", "feishu", "wecom", "slack",
                    "discord", "dingtalk"}


def grammar_of(style):
    g = GRAMMAR.get(style)
    if not g:
        raise KeyError(f"{style}: layout_grammar missing in scripts/grammar-*.json")
    return g


def data_entry_for_grammar(slug, style, regions):
    """(pool, index, entry). Chat data is coherent with the product:
    messenger styles get a group conversation (named speakers), AI
    chat styles get a 你/助手 conversation — never a group chat
    rendered as an assistant stream or vice versa."""
    scene, _ = split_slug(slug)
    r = set(regions)
    # Scene decides the dataset, never the region tokens: a search
    # page must not inherit finance nav/KPIs because it has a rail,
    # an admin page must not show a social feed (2026-12-21 audit).
    scene_pool = {"chat": CHAT, "collab": CHAT, "shop": SHOP,
                  "landing": LANDING, "portfolio": LANDING,
                  "website": LANDING, "app": APP, "music": APP,
                  "game": APP, "feed": APP, "blog": DOC, "docs": DOC,
                  "report": DOC, "magazine": DOC, "search": DOC}
    if scene in scene_pool:
        pool = scene_pool[scene]
    elif style in CHAT_STYLES and scene in ("workbench", "dashboard"):
        pool = CHAT if style in MESSENGER_STYLES else OPS
    else:
        pool = OPS
    SLUG_DATA = {
      "admin-airtable": (OPS,0), "admin-ant-design": (OPS,3),
      "admin-carbon": (OPS,5), "admin-flat-design": (OPS,5),
      "admin-fluent": (OPS,0), "admin-polaris": (SHOP,0),
      "admin-shopify": (OPS,1), "admin-supabase": (OPS,0),
      "dashboard-macos": (OPS,0), "dashboard-flat-design": (OPS,5),
      "dashboard-terminal": (OPS,0), "dashboard-vercel": (OPS,0),
      "dashboard-workbuddy": (OPS,0), "workbench-trello": (OPS,0),
      "workbench-fluent": (OPS,0), "workbench-dingtalk": (CHAT,6),
      "workbench-github": (OPS,0), "workbench-raycast": (OPS,0),
      "workbench-atlassian": (OPS,0), "workbench-linear": (OPS,0),
      "app-claymorphism": (APP,0), "app-neumorphism": (APP,2),
      "app-skeuomorphism": (APP,2), "app-ios": (APP,0),
      "app-material": (APP,4), "app-liquid-glass": (APP,2),
      "app-y2k": (APP,5), "app-muse": (CHAT,3),
      "portfolio-swiss": (DOC,2), "portfolio-bauhaus": (DOC,2),
      "report-macos": (DOC,0), "report-swiss": (DOC,1),
      "report-notion": (DOC,3), "report-claude": (DOC,4),
      "landing-gemini": (CHAT,4), "landing-y2k": (LANDING,1),
      "landing-liquid-glass": (LANDING,1), "website-arc": (LANDING,3),
      "website-glass": (LANDING,0), "shop-pinduoduo": (SHOP,5),
      "shop-jd": (SHOP,5), "shop-taobao": (SHOP,1),
      "shop-amazon": (SHOP,2), "editor-cursor": (OPS,0),
      "editor-trae": (OPS,0), "editor-windsurf": (OPS,0),
      "editor-v0": (OPS,0), "editor-figma": (OPS,0),
      "docs-obsidian": (DOC,0), "docs-zhihu": (DOC,5),
      "docs-claude": (DOC,5), "music-spotify": (APP,2),
      "music-suno": (APP,2), "music-vaporwave": (APP,2),
      "monitor-terminal": (OPS,0), "search-huggingface": (DOC,5),
    }
    if slug in SLUG_DATA:
        pool, idx = SLUG_DATA[slug]
        return pool, idx, pool[idx]
    digest = int(hashlib.md5(slug.encode()).hexdigest(), 16)
    if pool is CHAT:
        group = [i for i, e in enumerate(CHAT)
                 if {m[0] for m in e[4]} - {"你", "助手"}]
        solo = [i for i in range(len(CHAT)) if i not in group]
        picks = group if style in MESSENGER_STYLES else solo
        idx = picks[digest % len(picks)]
    else:
        idx = digest % len(pool)
        if scene == "music":
            idx = 2 % len(pool)
    return pool, idx, pool[idx]


def data_for_grammar(slug, style, regions):
    return data_entry_for_grammar(slug, style, regions)[2]


def _items(ctx):
    return ctx["data"][4]


def claim_items(ctx):
    """(items, is_first): the case's item list is rendered in full by
    exactly one region; a second list/card/table region shows a
    sibling entry from the same scene pool instead of repeating it."""
    n = ctx.get("items_claimed", 0)
    ctx["items_claimed"] = n + 1
    if n == 0 or ctx.get("is_chat"):
        return _items(ctx), n == 0
    pool, idx = ctx["pool"], ctx["pool_idx"]
    return pool[(idx + n) % len(pool)][4], False


def sig_once(ctx):
    """The signature component renders once per case, however many
    regions (hero/poster/geometric/mode-switch/prepend) ask for it."""
    if ctx.get("sig_used"):
        return ""
    sig = sig_html(ctx["style"], ctx["data"])
    if sig:
        ctx["sig_used"] = True
    return sig


def _list_rows(ctx, cls="rowlist", items=None, avatar=True, thumb=False):
    if items is None:
        items, _ = claim_items(ctx)
    rows = ""
    for name, meta, val in items:
        av = (f'<span class="rowthumb">{cover_art(name + ctx["slug"], ctx["scene"])}</span>'
              if thumb else
              f'<span class="avatar sm">{esc(str(name)[0])}</span>'
              if avatar else icon("doc", "ic sm"))
        rows += (f'<button class="rowitem" data-filter-item '
                 f'data-toast="已打开{esc(name)}">{av}'
                 f'<span class="smeta"><strong>'
                 f'{esc(name)}</strong><span class="muted">{esc(meta)}'
                 f'</span></span><span class="rowval">{esc(val)}</span>'
                 f'{icon("arrow", "ic sm")}</button>')
    return f'<div class="{cls}">{rows}</div>'


SCHEDULE_ROWS = [("发版评审", "会议室 A · 产品组", "10:00"), ("一对一沟通", "线上 · 阿岚", "14:00"), ("设计走查", "会议室 B", "15:30"), ("周会", "全员 · 线上", "17:00")]
TEMPLATES = [("小红书封面", "3:4 · 12 款", "免费"), ("活动海报", "A4 · 8 款", "免费"),
             ("演示文稿", "16:9 · 20 页", "Pro"), ("公众号头图", "2.35:1 · 9 款", "免费"),
             ("产品主图", "1:1 · 15 款", "Pro"), ("邀请函", "竖版 · 6 款", "免费")]
VIDEOS = [("江边晨雾延时摄影", "白塔 · 12万次观看", "8:24"), ("手冲咖啡全流程", "山丘咖啡 · 8.6万", "12:07"),
          ("马拉松配速全解析", "夜跑者 · 21万", "15:42"), ("京都町屋开箱", "纸飞机 · 9.4万", "10:18"),
          ("陶艺拉坯入门", "阿岚 · 6.2万", "18:03"), ("猫砂除臭实测", "团团 · 31万", "7:56")]
MODELS = [("deepseek-ai/DeepSeek-V4", "文本生成 · 671B", "↓ 2.4M"),
          ("Qwen/Qwen3-32B", "文本生成 · 32B", "↓ 1.8M"),
          ("moonshotai/Kimi-K2", "文本生成 · MoE", "↓ 964K"),
          ("BAAI/bge-m3", "向量嵌入", "↓ 3.1M"),
          ("openai/whisper-large", "语音识别", "↓ 5.6M")]


def cover_art(seed_text, scene=""):
    """Seeded SVG cover art (100x60): landscape / bars / waveform /
    orbit / grid / hills, hue from item name — never six identical
    rainbow gradient blocks in the same order on every case."""
    h = int(hashlib.md5(seed_text.encode()).hexdigest(), 16)
    hue = h % 360
    kind = {"music":2,"app":2,"feed":0,"shop":5,"landing":0,
            "game":3,"editor":4,"dashboard":1}.get(scene, h % 3)
    bg = f"hsl({hue} 42% 86%)"
    mid = f"hsl({(hue+40)%360} 42% 62%)"
    fg = f"hsl({(hue+90)%360} 45% 42%)"
    if kind == 0:
        art = (f'<circle cx="78" cy="18" r="9" fill="{fg}" opacity=".85"/>'
               f'<path d="M0 47 L28 25 L52 41 L74 23 L100 43 L100 60 L0 60 Z" fill="{mid}"/>'
               f'<path d="M0 53 L36 35 L64 50 L100 36 L100 60 L0 60 Z" fill="{fg}" opacity=".8"/>')
    elif kind == 1:
        art = "".join(
            f'<rect x="{6+i*11}" y="{52-((h>>(i*3))%32)-10}" width="6" '
            f'height="{((h>>(i*3))%32)+10}" rx="2" '
            f'fill="{fg if i%3==0 else mid}"/>' for i in range(8))
    elif kind == 2:
        pts = " ".join(f"{i*14},{38-((h>>(i*4))%24)}" for i in range(8))
        art = (f'<polyline points="{pts}" fill="none" stroke="{fg}" '
               f'stroke-width="3.5" stroke-linecap="round"/>'
               f'<circle cx="84" cy="14" r="6" fill="{mid}"/>')
    elif kind == 3:
        art = (f'<circle cx="50" cy="31" r="20" fill="none" stroke="{fg}" stroke-width="5"/>'
               f'<circle cx="50" cy="31" r="11" fill="{mid}"/>'
               f'<circle cx="80" cy="13" r="5" fill="{fg}"/>')
    elif kind == 4:
        art = "".join(
            f'<rect x="{(i%4)*25+2}" y="{(i//4)*20+3}" width="21" height="16" rx="3" '
            f'fill="{fg if (h>>i)%3==0 else mid}" '
            f'opacity="{0.45+((h>>i)%4)*0.16:.2f}"/>' for i in range(12))
    else:
        art = (f'<path d="M0 37 Q25 18 50 35 T100 31 L100 60 L0 60 Z" fill="{mid}"/>'
               f'<path d="M0 47 Q30 31 58 44 T100 42 L100 60 L0 60 Z" fill="{fg}" opacity=".85"/>'
               f'<circle cx="22" cy="16" r="7" fill="{fg}"/>')
    return (f'<svg class="coverart" viewBox="0 0 100 60" '
            f'preserveAspectRatio="xMidYMid slice" aria-hidden="true">'
            f'<rect width="100" height="60" fill="{bg}"/>{art}</svg>')


def _cards(ctx, cls="grid3", cover=True, items=None):
    if ctx["scene"] in ("dashboard", "admin", "workbench"):
        cover = False
    out = ""
    if items is None:
        STYLE_ITEMS = {
         "netflix": [("雾桥", "悬疑剧 · 8 集", "98% 匹配"), ("江边的人", "纪录片", "96% 匹配"),
                     ("夜航", "电影 · 1h52m", "94% 匹配"), ("老城修鞋摊", "纪录片", "92% 匹配"),
                     ("星尘远征", "科幻剧 · 10 集", "97% 匹配"), ("山丘咖啡", "治愈剧", "90% 匹配")],
         "cyberpunk": [("主线 · 霓虹追猎", "第 12 章", "Lv.42"), ("支线 · 数据窃贼", "夜之城", "Lv.38"),
                       ("竞技场 · 双人组", "排位赛", "钻石 III"), ("装备 · 义体手臂", "传说", "攻击 +128"),
                       ("任务 · 护送", "限时", "奖励 5,000"), ("地图 · 港口区", "已探索 86%", "传送")],
         "pixel-art": [("第 8 关 · 熔岩洞", "已通关", "★★★"), ("第 9 关 · 冰原", "进行中", "★★☆"),
                       ("装备 · 木剑", "攻击 +12", "已装备"), ("排行 · 阿岚", "12,480 分", "第 1 名"),
                       ("成就 · 百人斩", "已解锁", "金徽章"), ("商店 · 药水", "50 金币", "购买")],
         "runway": [("江边晨雾", "文生视频 · 10s", "已生成"), ("产品旋转展示", "图生视频", "已生成"),
                    ("城市延时", "文生视频 · 5s", "生成中"), ("人物口播", "数字人", "已生成"),
                    ("海浪特写", "慢动作", "已生成"), ("霓虹街道", "文生视频", "排队中")],
         "midjourney": [("雾桥 · 水墨", "v6 · 16:9", "已生成"), ("陶艺工作室", "写实", "已生成"),
                        ("夜跑海报", "插画", "已生成"), ("猫咪宇航员", "3D", "已生成"),
                        ("老城街道", "胶片感", "已生成"), ("山丘咖啡馆", "暖色", "已生成")],
         "liquid-glass": [("夜航电台", "歌单 · 42 首", "播放"), ("江边晨雾", "单曲", "3:42"),
                          ("山丘咖啡", "专辑", "12 首"), ("城市夜跑", "歌单", "播放"),
                          ("老城电台", "播客", "更新"), ("星尘", "单曲", "4:05")],
        }
        if ctx["scene"] == "portfolio":
            items = [("雾桥海报", "海报 · 2026", "查看"), ("山丘咖啡品牌", "品牌识别", "查看"),
                     ("江边的人", "摄影集", "查看"), ("夜跑视觉", "活动视觉", "查看"),
                     ("陶艺工作室", "空间摄影", "查看"), ("老城修鞋摊", "纪实摄影", "查看")]
        elif ctx["style"] in STYLE_ITEMS and ctx["scene"] in ("game", "feed", "editor", "music", "app"):
            items = STYLE_ITEMS[ctx["style"]]
        elif ctx["style"] == "huggingface":
            items = [("Space · 图像生成", "Gradio · 扩散模型", "点赞 1.2k"),
                     ("Space · 语音合成", "Streamlit · 语音克隆", "点赞 864"),
                     ("Space · 文档问答", "Gradio · 向量检索", "点赞 2.1k"),
                     ("Space · 视频抠图", "Gradio · 休眠", "点赞 512"),
                     ("Space · 音乐生成", "Streamlit · 作曲模型", "点赞 978"),
                     ("Space · OCR 识别", "Gradio · 中文 OCR", "点赞 733")]
        elif ctx["style"] == "canva":
            items = TEMPLATES
        elif ctx["style"] in ("youtube", "bilibili"):
            items = VIDEOS
        else:
            items, _ = claim_items(ctx)
    for i, (name, meta, val) in enumerate(items):
        # cover carries no number: the value already sits in the card
        # body, printing it twice on one card is duplicate rendering
        cov = (f'<div class="cover">{cover_art(name + ctx["slug"], ctx["scene"])}</div>'
               if cover else "")
        out += (f'<article class="card itemcard" data-filter-item>{cov}'
                f'<h3>{esc(name)}</h3><p class="muted">{esc(meta)}</p>'
                f'<div class="buyrow"><strong class="price">{esc(val)}</strong>'
                + (f'<button class="likebtn" data-like aria-label="收藏{esc(name)}">'
                   f'{icon("heart", "ic sm")}<span data-like-num>{120 + i * 37}</span></button>'
                   if ctx["scene"] in ("feed", "shop") else
                   f'<button class="btn ghost" data-toast="已打开{esc(name)}">打开</button>')
                + '</div></article>')
    return f'<section class="{cls}">{out}</section>'


def _chat_stream(ctx, plain):
    d = ctx["data"]
    msgs = ""
    pool = d[4]
    group = bool({m[0] for m in pool} - {"你", "助手"})
    flat = plain and ctx["style"] in ("slack", "discord")
    pool = list(pool)
    if len(pool) <= 6:
        checks = ctx["data"][5]
        if group:
            pool += [("阿岚", f"另外，{checks[0]}这项我来跟。", "16:14"),
                     ("你", "好，进度发群里就行。", "16:15")]
        else:
            pool += [("你", f"那{checks[0]}这一步呢？", "10:12"),
                     ("助手", f"先做{checks[0]}，做完再{checks[1]}，顺序别反。", "10:12")]
    for who, text, when in pool:
        mine = who == "你"
        if flat:
            # Slack/Discord 式：方头像 + 粗名 + 时间，平铺消息不用气泡
            msgs += (f'<div class="msg flat"><span class="avatar sq">'
                     f'{esc(who[0])}</span><div class="flatbody">'
                     f'<p class="flathead"><strong>{esc(who)}</strong>'
                     f'<time>{esc(when)}</time></p><p>{esc(text)}</p>'
                     f'</div></div>')
        elif plain:
            # ChatGPT/Claude 式：用户灰气泡右对齐，助手无气泡纯文本，无头像
            if mine:
                msgs += (f'<div class="msg mine plain"><div class="bubble bubble-u">'
                         f'<p>{esc(text)}</p></div></div>')
            else:
                msgs += f'<div class="msg plain"><div class="plainreply"><p>{esc(text)}</p></div></div>'
        else:
            name = (f'<span class="msgname">{esc(who)}</span>'
                    if group and not mine else "")
            msgs += (f'<div class="msg{" mine" if mine else ""}">'
                     f'<span class="avatar">{esc(who[0])}</span>'
                     f'<div class="bubblewrap">{name}'
                     f'<div class="bubble{" bubble-u" if mine else ""}">'
                     f'<p>{esc(text)}</p><time>{esc(when)}</time></div></div></div>')
    head = ""
    if "thread-list" in ctx["regions"] and not (
            {"app-topbar", "tab-header"} & set(ctx["regions"])):
        # 会话列表在侧栏时，聊天区要有自己的标题栏（微信式）
        head = (f'<header class="chathead"><strong>{esc(d[0])}</strong>'
                f'<button class="iconbtn" data-toast="会话设置" '
                f'aria-label="会话设置">{icon("gear")}</button></header>')
    return (f'{head}<section class="stream" data-stream '
            f'aria-label="对话记录">{msgs}</section>')


def _code(ctx):
    lines = ""
    for i, (code, mark) in enumerate(CODE_LINES, 1):
        cls = "add" if mark == "+" else "del" if mark == "-" else ""
        lines += (f'<div class="codeline {cls}"><span class="ln">{i}</span>'
                  f'<code>{esc(code) or " "}</code></div>')
    return f'<section class="panel codepanel" aria-label="代码">{lines}</section>'


def block_html(token, ctx):
    d, style = ctx["data"], ctx["style"]
    title, sub = esc(d[0]), esc(d[1])
    if token in SIDEBAR_REGIONS or token in ("top-nav",):
        extra = ""
        if token == "thread-sidebar":
            extra = search_html("搜索对话")
        elif token == "file-tree":
            extra = search_html("搜索文件")
        NAV = {
         "category-rail": [("grid", "全部"), ("spark", "文本生成"), ("eye", "图像"), ("music", "音频"), ("code", "代码"), ("doc", "数据集")],
         "library-sidebar": [("music", "你的歌单"), ("heart", "已点赞歌曲"), ("clock", "最近播放"), ("download", "已下载"), ("star", "收藏专辑")],
         "outline-rail": [("doc", "结论先行"), ("doc", "分歧点"), ("doc", "下一步"), ("star", "反向链接")],
         "window-sidebar": [("grid", "概览"), ("list", "列表"), ("chart", "报表"), ("user", "成员"), ("gear", "设置")],
         "layers-panel": [("grid", "Frame 1"), ("doc", "标题文字"), ("box", "按钮"), ("eye", "封面图"), ("list", "卡片组")],
         "workspace-rail": [("home", "工作区"), ("list", "任务"), ("doc", "文件"), ("gear", "设置")],
        }
        if style == "suno":
            NAV["window-sidebar"] = [("music", "创作"), ("list", "我的歌曲"), ("heart", "收藏"), ("star", "探索")]
        if style == "midjourney":
            NAV["window-sidebar"] = [("eye", "探索"), ("grid", "我的图片"), ("heart", "收藏"), ("gear", "设置")]
        nav_key = token if (token, style) in {
            ("category-rail", "huggingface"), ("library-sidebar", "spotify"),
            ("outline-rail", "obsidian"), ("layers-panel", "figma"),
            ("workspace-rail", "workbuddy")} or token in (
            "window-sidebar",) and style in (
            "ant-design", "carbon", "fluent", "macos", "suno",
            "midjourney", "flat-design") else None
        if nav_key in NAV:
            items = ('<nav class="sidenav" aria-label="导航">' + "".join(
                f'<button class="navitem{" on" if i == 0 else ""}" data-toast="已切到{esc(l)}">'
                f'{icon(ic)}<span>{esc(l)}</span></button>'
                for i, (ic, l) in enumerate(NAV[nav_key])) + "</nav>")
        else:
            SCENE_NAV = {"feed": [("home", "首页"), ("eye", "发现"), ("msg", "消息"), ("user", "我的")],
                         "shop": [("home", "首页"), ("grid", "分类"), ("cart", "购物车"), ("user", "我的")],
                         "editor": [("home", "首页"), ("doc", "项目"), ("grid", "模板"), ("gear", "设置")],
                         "admin": [("grid", "概览"), ("list", "订单"), ("chart", "报表"), ("gear", "设置")],
                         "dashboard": [("grid", "概览"), ("chart", "数据"), ("list", "记录"), ("gear", "设置")],
                         "workbench": [("home", "工作台"), ("list", "任务"), ("doc", "文件"), ("gear", "设置")],
                         "music": [("home", "首页"), ("music", "歌单"), ("heart", "收藏")],
                         "game": [("home", "大厅"), ("star", "排行榜"), ("user", "角色"), ("gear", "设置")]}
            sn = SCENE_NAV.get(ctx["scene"])
            if sn and token in ("top-nav", "library-sidebar", "category-rail", "window-sidebar"):
                cls = "topnav" if token == "top-nav" else "sidenav"
                items = (f'<nav class="{cls}" aria-label="导航">' + "".join(
                    f'<button class="navitem{" on" if i == 0 else ""}" data-toast="已切到{esc(l)}">'
                    f'{icon(ic)}<span>{esc(l)}</span></button>'
                    for i, (ic, l) in enumerate(sn)) + "</nav>")
            else:
                items = nav_html(d, "sidenav" if token != "top-nav" else "topnav")
        if token == "thread-sidebar":
            ordered = sorted(CHAT, key=lambda c: c[0] != d[0])
            items = ('<nav class="sidenav" aria-label="对话列表">' + "".join(
                f'<button class="navitem{" on" if c[0] == d[0] else ""}" '
                f'data-filter-item data-toast="已打开{esc(c[0])}">'
                f'{icon("msg")}<span>{esc(c[0])}</span></button>'
                for c in ordered) + "</nav>")
        if token == "file-tree":
            files = {"supabase": ["users", "orders", "products", "posts", "comments", "profiles"],
                     "notion": ["季度复盘", "选题库", "会议记录", "产品文档", "个人主页"],
                     "obsidian": ["城市散步手记", "咖啡馆观察", "读书笔记", "设计手记", "每日笔记"],
                     "github": ["README.md", "scripts/", "styles/", "docs/", "tests/", "CHANGELOG.md"],
                     }.get(style, CODE_FILES)
            items = ('<nav class="sidenav" aria-label="文件">' + "".join(
                f'<button class="navitem{" on" if i == 0 else ""}" data-filter-item '
                f'data-toast="已打开 {f}">{icon("doc")}<span>{f}</span></button>'
                for i, f in enumerate(files)) + "</nav>")
        if token == "server-rail":
            items = ('<nav class="serverrail" aria-label="服务器">' + "".join(
                f'<button class="avatar{" on" if i == 0 else ""}" '
                f'data-toast="已切到{esc(l)}" aria-label="{esc(l)}">{esc(l[0])}</button>'
                for i, (_, l) in enumerate(d[2])) + "</nav>")
        if token == "icon-rail":
            rail = d[2]
            if ctx.get("is_chat"):
                rail = {"feishu": [("msg", "消息"), ("cal", "日历"),
                                   ("doc", "云文档"), ("grid", "应用"),
                                   ("user", "我")],
                        "dingtalk": [("msg", "消息"), ("cal", "日程"),
                                     ("doc", "文档"), ("grid", "工作台"),
                                     ("user", "我")],
                        "wecom": [("msg", "消息"), ("cal", "日程"),
                                  ("doc", "文档"), ("grid", "工作台"),
                                  ("user", "我")]}.get(
                    ctx["style"],
                    [("grid", "概览"), ("msg", "对话"), ("list", "任务"),
                     ("chart", "数据"), ("user", "我的")])
            items = ('<nav class="iconrail" aria-label="主导航">' + "".join(
                f'<button class="iconbtn{" on" if i == 0 else ""}" '
                f'data-toast="已切到{esc(l)}" aria-label="{esc(l)}">{icon(ic)}</button>'
                for i, (ic, l) in enumerate(rail)) + "</nav>")
        if token == "workspace-rail" and len(
                [r for r in ctx["regions"] if r in SIDEBAR_REGIONS]) > 1:
            items = ('<nav class="iconrail" aria-label="工作区">' + "".join(
                f'<button class="avatar{" on" if i == 0 else ""}" '
                f'data-toast="已切到工作区{esc(l)}" aria-label="{esc(l)}">'
                f'{esc(l[0])}</button>'
                for i, (_, l) in enumerate(d[2])) + "</nav>")
        if token == "channel-sidebar":
            chans = [d[0], "公告", "发版", "随机", "文件"]
            items = ('<nav class="sidenav" aria-label="频道">' + "".join(
                f'<button class="navitem{" on" if i == 0 else ""}" '
                f'data-filter-item data-toast="已打开频道{esc(c)}">'
                f'{icon("msg")}<span># {esc(c)}</span></button>'
                for i, c in enumerate(chans)) + "</nav>")
        # Sidebar brand is the product/workspace, never the case
        # title (title renders exactly once, in the main column).
        brand = {"thread-sidebar": "对话", "file-tree": "文件",
                 "category-rail": "筛选", "library-sidebar": "资料库",
                 "outline-rail": "大纲", "window-sidebar": "工作台",
                 "channel-sidebar": "频道", "workspace-rail": "工作区",
                 "layers-panel": "图层", "server-rail": "服务器",
                 "icon-rail": "导航", "top-nav": "首页"}.get(token, "导航")
        return (f'<div class="sidebrand">{icon("grid")}<strong>{brand}</strong></div>'
                f'{extra}{items}'
                f'<div class="sidefoot"><span class="avatar">团</span><div>'
                f'<strong>羊毛团</strong><span class="muted">工作区</span></div></div>')
    if token == "model-bar":
        return (f'<header class="modelbar"><button class="chip" data-toast="模型已切换">'
                f'模型 · 标准 {icon("arrow", "ic sm")}</button>'
                f'<button class="iconbtn" data-toast="分享链接已复制" aria-label="分享">'
                f'{icon("share") if "share" in ICON_PATHS else icon("arrow")}</button></header>')
    if token == "breadcrumb-bar":
        return (f'<nav class="crumbs" aria-label="面包屑"><button data-toast="已回到首页">首页</button>'
                f'<span>/</span><button data-toast="已回到上一级">{esc(ctx["scene"])}</button>'
                f'<span>/</span><strong>{sub}</strong></nav>')
    if token == "tab-header":
        tabs = {"github": ("Code", "Issues", "Pull requests", "Actions"),
                "obsidian": ("笔记", "图谱", "画布"),
                "douyin": ("关注", "推荐", "直播"),
                "weibo": ("关注", "热门", "视频"),
                "x": ("为你推荐", "正在关注")}.get(
                    style, {"chat": ("对话", "文件"), "collab": ("消息", "文件", "日程"),
                            "feed": ("推荐", "关注"), "editor": ("设计", "原型"),
                            "shop": ("商品", "评价", "详情")}.get(
                                ctx["scene"], ("概览", "明细", "记录")))
        ctx["title_shown"] = ctx.get("title_shown") or False
        return ('<nav class="tabhead" role="tablist">' + "".join(
            f'<button class="{"on" if i == 0 else ""}" data-toast="已切到{esc(t)}">{esc(t)}</button>'
            for i, t in enumerate(tabs)) + "</nav>")
    if token == "window-toolbar":
        return (f'<header class="wintool"><span class="tdot r"></span><span class="tdot y"></span>'
                f'<span class="tdot g"></span><strong>{title if not ctx.get("title_shown") else sub}</strong>'
                f'<span class="sample">示例数据</span></header>')
    if token == "command-bar":
        ph = {"raycast": "搜索命令、应用和文件…", "terminal": "输入命令…",
              "obsidian": "快速切换笔记…"}.get(style, "搜索或输入命令…")
        return search_html(ph)
    if token in ("app-topbar", "store-header", "search-header"):
        search = search_html("搜索") if token in ("search-header", "store-header",
                                                  "command-bar") else ""
        if ctx.get("title_shown"):
            head = sub
        else:
            head = title
            ctx["title_shown"] = True
        return (f'<header class="topbar"><div class="brand">{icon("spark")}'
                f'<strong>{head}</strong><span class="sample">示例数据</span></div>'
                f'{search}<div class="topactions">'
                f'<button class="iconbtn" data-toast="3 条新通知" aria-label="通知">'
                f'{icon("bell")}<i class="dotbadge"></i></button></div></header>')
    if token == "masthead":
        ctx["masthead_title"] = True
        ctx["title_shown"] = True
        return (f'<header class="masthead"><p class="dateline">2026年12月21日 · 示例数据</p>'
                f'<h1 class="papername">{title}</h1><p class="sub">{sub}</p>'
                f'<div class="rule" aria-hidden="true"></div></header>')
    if token == "hero":
        big = sub if ctx.get("title_shown") else title
        small = "示例数据" if big == sub else f"{sub} · 示例数据"
        ctx["hero_title"] = True
        ctx["title_shown"] = True
        if ctx["scene"] not in ("landing", "website", "portfolio", "feed"):
            return (f'<section class="hero compact"><p class="sub">{small}</p>'
                    f'<h1>{big}</h1>{sig_once(ctx)}</section>')
        if big == sub:
            return (f'<section class="hero"><p class="sub">{small}</p>{sig_once(ctx)}'
                    f'<div class="herocta"><button class="btn big" data-toast="已开始">'
                    f'开始{icon("arrow", "ic sm")}</button></div></section>')
        return (f'<section class="hero"><p class="sub">{small}</p>'
                f'<h1 class="bigtitle">{big}</h1>{sig_once(ctx)}'
                f'<div class="herocta"><button class="btn big" data-toast="已开始">'
                f'开始{icon("arrow", "ic sm")}</button></div></section>')
    if token == "chat-plain":
        return _chat_stream(ctx, plain=True)
    if token == "chat-bubbles":
        return _chat_stream(ctx, plain=False)
    if token == "composer":
        ph = {"weibo": "分享新鲜事…", "x": "有什么新鲜事？",
              "wechat": "发消息", "workbuddy": "描述要做的任务…"}.get(style, "发消息…")
        return composer_html(ph)
    if token == "prompt-box":
        greet = {"lovable": "描述你想要的页面", "v0": "描述你想要的页面",
                 "runway": "描述你想要的画面",
                 "midjourney": "描述你想要的画面"}.get(
                     style, "有什么可以帮你？")
        ph = ("描述你想要的页面…" if greet.startswith("描述")
              else "发消息…")
        return (f'<section class="panel promptbox"><h2>{greet}</h2>'
                f'{composer_html(ph)}</section>')
    if token == "suggestion-chips":
        sugg = {"v0": ["做一个落地页", "加一个定价区", "做个仪表盘", "移动端适配"],
                "lovable": ["做一个官网", "加登录页", "做个商店", "博客模板"],
                "runway": ["江边晨雾延时", "产品旋转", "城市夜景", "海浪特写"],
                "midjourney": ["雾桥水墨", "陶艺工作室", "夜跑海报", "老城街道"]}.get(
                    style, ["帮我总结这份文档", "写一封邮件", "做个计划表", "解释这个概念"])
        chips = "".join(f'<button class="chip" data-toast="已填入：{esc(c)}">{esc(c)}</button>'
                        for c in sugg)
        recent = ""
        if style in ("copilot", "gemini", "chatgpt", "grok", "doubao", "qwen"):
            cards = "".join(
                f'<button class="card recentcard" data-filter-item '
                f'data-toast="已打开{esc(c[0])}"><strong>{esc(c[0])}</strong>'
                f'<span class="muted">{esc(c[1])}</span></button>'
                for c in [c for c in CHAT if c[0] != d[0]][:6])
            recent = (f'<section class="recentgrid"><h2>最近</h2>'
                      f'<div class="grid3">{cards}</div></section>')
        return f'<div class="chiprow">{chips}</div>{recent}'
    if token == "chip-row":
        labels = {"kimi": ("深度思考", "联网搜索", "文件", "收藏"),
                  "doubao": ("深度思考", "联网搜索", "创作", "收藏"),
                  "spotify": ("全部", "歌单", "专辑", "播客", "艺人"),
                  "xiaohongshu": ("推荐", "穿搭", "美食", "旅行", "家居"),
                  "bilibili": ("推荐", "热门", "番剧", "游戏", "知识"),
                  "youtube": ("全部", "音乐", "游戏", "新闻", "直播"),
                  "taobao": ("全部", "百亿补贴", "天猫", "聚划算", "直播"),
                  "amazon": ("全部", "今日 deals", "家居", "电子", "图书"),
                  }.get(style, ("全部", "热门", "最新", "关注", "精选"))
        chips = "".join(f'<button class="chip{" on" if i == 0 else ""}" '
                        f'data-toast="已切到{esc(l)}">{esc(l)}</button>'
                        for i, l in enumerate(labels))
        return f'<div class="chiprow">{chips}</div>'
    if token == "search-bar":
        return search_html("搜索")
    if token == "kpi-row":
        return stats_html(d)
    if token == "chart-panel":
        return chart_panel(d, ctx["pct"])
    if token == "data-table" and style == "supabase":
        rows = [("1", "阿岚", "alan@example.com"), ("2", "白塔", "baita@example.com"),
                ("3", "纸飞机", "paper@example.com"), ("4", "夜航", "yehang@example.com"),
                ("5", "雾岛", "wudao@example.com"), ("6", "青柠檬", "lime@example.com"),
                ("7", "山丘", "hill@example.com"), ("8", "散步者", "walker@example.com")]
        return (f'<section class="panel"><div class="phead"><h2>users</h2></div>'
                f'{table_rows_html(rows, ("id", "name", "email"))}</section>')
    if token == "data-table":
        if ctx.get("is_chat") or ctx.get("items_claimed"):
            rows = [(c, ["进行中", "待办", "已完成"][i % 3],
                     ["阿岚", "你", "白塔"][i % 3])
                    for i, c in enumerate(d[5])]
            body = table_rows_html(rows, ("事项", "状态", "负责人"))
            head = "任务表"
        else:
            claim_items(ctx)
            body, head = table_html(d), "明细"
        return (f'<section class="panel"><div class="phead"><h2>{head}</h2>'
                f'<button class="btn ghost" data-toast="已导出 CSV">'
                f'{icon("download", "ic sm")}导出</button></div>{body}</section>')
    if token == "table-toolbar" and style not in ("airtable", "supabase"):
        return search_html("搜索记录")
    if token == "table-toolbar":
        return (f'<div class="tabletoolbar">{search_html("筛选记录")}'
                f'<button class="btn ghost" data-toast="已新增一行">新增行</button>'
                f'<button class="btn ghost" data-toast="已切换视图">视图</button></div>')
    if token == "checklist" and ctx["scene"] == "portfolio":
        rows = "".join(
            f'<button class="rowitem" data-filter-item data-toast="已打开{esc(n)}">'
            f'<span class="smeta"><strong>{esc(n)}</strong>'
            f'<span class="muted">{esc(m)}</span></span>'
            f'<span class="rowval">{esc(v)}</span></button>'
            for n, m, v in _items(ctx))
        return (f'<section class="panel"><div class="phead"><h2>精选作品</h2>'
                f'<span class="sample">示例数据</span></div>'
                f'<div class="rowlist">{rows}</div></section>')
    if token == "checklist":
        head = {"app": "今日目标", "landing": "筹备清单",
                "portfolio": "下一步", "report": "行动项",
                "docs": "下一步", "blog": "下一步"}.get(ctx["scene"], "待办")
        return checklist_html(d, head)
    if token == "task-queue":
        rows = ""
        for i, (name, meta, val) in enumerate(claim_items(ctx)[0]):
            state = ["已完成", "进行中", "排队中", "排队中", "待确认", "草稿"][i % 6]
            rows += (f'<button class="rowitem taskrow" data-filter-item '
                     f'data-toast="已打开任务：{esc(name)}">'
                     f'<span class="taskstate s{i % 3}">{state}</span>'
                     f'<span class="smeta"><strong>{esc(name)}</strong>'
                     f'<span class="muted">{esc(meta)}</span></span>'
                     f'<span class="rowval">{esc(val)}</span></button>')
        return (f'<section class="panel"><div class="phead"><h2>任务队列</h2>'
                f'<span class="sample">示例数据</span></div><div class="rowlist">{rows}</div></section>')
    if token in ("queue-list", "ticket-list", "inbox-list"):
        rows = {"queue-list": QUEUE_ROWS, "ticket-list": TICKETS,
                "inbox-list": INBOX_ROWS}[token]
        return f'<section class="panel">{_list_rows(ctx, items=rows)}</section>'
    if token == "permission-bar":
        return (f'<div class="permissionbar">{icon("gear", "ic sm")}'
                f'<span>工作区 · 仅当前文件夹</span>'
                f'<button class="chip" data-toast="权限已切换为每次询问">每次询问</button></div>')
    if token == "mode-switch":
        labels = {"claude": ("Chat", "Code"), "gemini": ("快速", "思考"),
                  "doubao": ("对话", "创作"), "qwen": ("思考", "联网"),
                  "perplexity": ("Search", "Computer"),
                  "lovable": ("生成", "预览"), "suno": ("简单", "自定义"),
                  "figma": ("设计", "原型"), "windsurf": ("Chat", "Write"),
                  "workbuddy": ("Working", "Coding")}.get(
                      style, ("概览", "明细"))
        btns = "".join(
            f'<button class="{"on" if i == 0 else ""}" '
            f'data-toast="{esc(l)} 模式">{esc(l)}</button>'
            for i, l in enumerate(labels))
        status = ('<span class="working"><i></i>整理周报中</span>'
                  if style == "workbuddy" else "")
        return (f'<div class="moderow"><div class="modes" role="tablist">'
                f'{btns}</div>{status}</div>')
    if token == "kanban":
        kitems, _ = claim_items(ctx)
        cols = ""
        for ci, col in enumerate(["待办", "进行中", "已完成"]):
            cards = "".join(
                f'<article class="card kcard" data-filter-item><h3>{esc(n)}</h3>'
                f'<p class="muted">{esc(m)}</p><span class="chip">{esc(col if v in ("已发布", "待审", "草稿", "排期中") else v)}</span></article>'
                for n, m, v in kitems[ci::3])
            cols += f'<div class="kcol"><h2>{col}</h2>{cards}</div>'
        return f'<section class="kanban">{cols}</section>'
    if token == "calendar":
        cells = "".join(
            f'<button class="calcell{" on" if i == 13 else ""}" '
            f'data-toast="12月{i + 1}日">{i + 1}'
            f'{"<i></i>" if i in (3, 9, 13, 20) else ""}</button>'
            for i in range(28))
        agenda = "".join(
            f'<button class="rowitem" data-filter-item data-toast="已打开{esc(n)}">'
            f'{icon("cal", "ic sm")}<span class="smeta"><strong>{esc(n)}</strong>'
            f'<span class="muted">{esc(m)}</span></span>'
            f'<span class="rowval">{esc(v)}</span></button>'
            for n, m, v in SCHEDULE_ROWS[:3])
        return (f'<section class="panel"><div class="phead"><h2>12月</h2>'
                f'<span class="sample">示例数据</span></div>'
                f'<div class="calgrid">{cells}</div>'
                f'<div class="rowlist agenda">{agenda}</div></section>')
    if token == "timeline":
        if ctx["scene"] in ("feed", "collab") and style in ("x", "weibo", "instagram"):
            rows = "".join(
                f'<article class="post" data-filter-item><span class="avatar">{esc(a[0])}</span>'
                f'<div><strong>{esc(a.split(" ·")[0])}</strong><span class="muted"> · {esc(a.split(" · ")[-1])}</span>'
                f'<p>{esc(t)}</p><div class="postacts"><button data-toast="已回复">回复</button>'
                f'<button data-toast="已转发">转发</button><button class="likebtn" data-like aria-label="点赞">'
                f'{icon("heart", "ic sm")}<span data-like-num>{esc(l)}</span></button></div></div></article>'
                for t, a, l in FEED_POSTS)
            return f'<section class="postlist">{rows}</section>'
        if ctx.get("is_chat"):
            steps = [("深度思考", "用时 12 秒 · 已展开", "完成"),
                     ("已搜索 6 个网页", "官方文档 · 实测记录 · 行业报告", "来源"),
                     ("交叉核对数字", "三处口径一致", "完成")]
            head = ('<div class="phead"><h2>思考过程</h2>'
                    '<span class="sample">示例数据</span></div>')
        elif ctx.get("items_claimed"):
            steps, head = TIMELINE_EVENTS, ""
        else:
            steps, head = claim_items(ctx)[0], ""
        rows = "".join(
            f'<div class="tlitem" data-filter-item><span class="tldot"></span>{icon("clock", "ic sm")}'
            f'<div><strong>{esc(n)}</strong><p class="muted">{esc(m)} · {esc(v)}</p></div></div>'
            for n, m, v in steps)
        return f'<section class="panel timeline">{head}{rows}</section>'
    if token == "feed-waterfall":
        hues = [8, 200, 36, 160, 280, 96, 330, 52, 210, 24, 120, 300]
        heights = [210, 150, 180, 240, 160, 200, 150, 220, 190, 140, 170, 230]
        notes = FEED_NOTES
        if ctx["scene"] in ("shop", "landing", "portfolio"):
            notes = [(n, m, v) for n, m, v in _items(ctx)] + \
                    [(n, m, v) for n, m, v in
                     (SHOP[5][4] if ctx["scene"] == "shop" else DOC[2][4])]
        cards = ""
        for i, (t, a, likes) in enumerate(notes):
            cards += (f'<article class="card notecard" data-filter-item>'
                      f'<div class="cover" style="height:{heights[i]}px">'
                      f'{cover_art(t + ctx["slug"], ctx["scene"])}</div><h3>{esc(t)}</h3>'
                      f'<div class="notemeta"><span class="avatar sm">{esc(a[0])}</span>'
                      f'<span class="muted">{esc(a)}</span>'
                      f'<button class="likebtn" data-like aria-label="点赞{esc(t)}">'
                      f'{icon("heart", "ic sm")}<span data-like-num>{esc(likes)}</span>'
                      f'</button></div></article>')
        return f'<section class="waterfall">{cards}</section>'
    if token == "file-list":
        files = [(f, "工作区文件", "刚刚") for f in
                 ("周报.md", "价格表.xlsx", "实测截图/", "选题清单.md",
                  "导出.csv", "README.md")]
        rows = "".join(
            f'<button class="rowitem" data-filter-item data-toast="已打开{esc(n)}">'
            f'{icon("folder" if n.endswith("/") else "doc", "ic sm")}'
            f'<span class="smeta"><strong>{esc(n)}</strong>'
            f'<span class="muted">{esc(m)}</span></span>'
            f'<span class="rowval">{esc(v)}</span></button>'
            for n, m, v in files)
        return f'<section class="panel"><div class="rowlist">{rows}</div></section>'
    if token == "thread-list":
        ordered = sorted(CHAT, key=lambda c: c[0] != d[0])
        rows = ""
        for i, c in enumerate(ordered):
            who, text, when = c[4][-1]
            unread = ('<span class="unread">2</span>'
                      if i in (1, 3) else "")
            rows += (f'<button class="rowitem threadrow'
                     f'{" on" if c[0] == d[0] else ""}" data-filter-item '
                     f'data-toast="已打开{esc(c[0])}">'
                     f'<span class="avatar sq">{esc(c[0][0])}</span>'
                     f'<span class="smeta"><strong>{esc(c[0])}</strong>'
                     f'<span class="muted">{esc(who)}：{esc(text)}</span></span>'
                     f'<span class="threadmeta"><span class="rowval">'
                     f'{esc(when)}</span>{unread}</span></button>')
        head = ('<div class="phead"><h2>消息</h2>'
                '<span class="sample">示例数据</span></div>')
        return (f'<section class="panel threadpanel">{head}'
                f'<div class="rowlist">{rows}</div></section>')
    if token in ("feed-list", "comment-list", "note-list",
                 "repo-list", "issue-list", "deploy-list",
                 "order-list", "playlist", "product-list"):
        if token == "feed-list" and style == "instagram":
            posts = "".join(
                f'<article class="igpost" data-filter-item><header>'
                f'<span class="avatar">{esc(a[0])}</span><strong>{esc(a.split(" ·")[0])}</strong></header>'
                f'<div class="igcover">{cover_art(t + "ig")}</div>'
                f'<p><strong>{esc(a.split(" ·")[0])}</strong> {esc(t)}</p>'
                f'<div class="postacts"><button class="likebtn" data-like aria-label="点赞">{icon("heart", "ic sm")}'
                f'<span data-like-num>{esc(l)}</span></button><button data-toast="评论已打开">评论</button></div></article>'
                for i, (t, a, l) in enumerate(FEED_POSTS[:3]))
            return f'<section class="igfeed">{posts}</section>'
        if token == "feed-list":
            rows = "".join(
                f'<article class="post" data-filter-item>'
                f'<span class="avatar">{esc(a[0])}</span><div>'
                f'<strong>{esc(a.split(" ·")[0])}</strong>'
                f'<span class="muted"> · {esc(a.split(" · ")[-1])}</span>'
                f'<p>{esc(t)}</p><div class="postacts">'
                f'<button data-toast="已回复">回复</button>'
                f'<button data-toast="已转发">转发</button>'
                f'<button class="likebtn" data-like aria-label="点赞">'
                f'{icon("heart", "ic sm")}<span data-like-num>{esc(l)}</span>'
                f'</button></div></div></article>'
                for t, a, l in FEED_POSTS + FEED_NOTES[5:11])
            return f'<section class="panel postlist">{rows}</section>'
        dedicated = {"comment-list": COMMENTS,
                     "repo-list": MODELS if style == "huggingface" else REPOS,
                     "issue-list": ISSUES,
                     "deploy-list": DEPLOYS, "order-list": (SUB_ORDERS if "订阅" in d[0] else ORDERS),
                     "playlist": TRACKS}
        if token in dedicated:
            body = _list_rows(ctx, items=dedicated[token])
        else:  # note-list / product-list claim the case items once
            body = _list_rows(ctx, thumb=(token in ("product-list", "note-list")))
        return f'<section class="panel">{body}</section>'
    if token == "video-stage":
        if style == "douyin":
            return (f'<section class="videostage vertical"><div class="videocover">'
                    f'<button class="playbtn" data-play aria-label="播放或暂停">{icon("play")}</button>'
                    f'<div class="videorail"><button data-toast="已点赞">{icon("heart")}<span>12.4万</span></button>'
                    f'<button data-toast="评论已打开">{icon("msg")}<span>3,208</span></button>'
                    f'<button data-toast="已分享">{icon("share")}<span>分享</span></button></div>'
                    f'<div class="videocap"><strong>@羊毛团</strong><p>免费额度又更新了，这次别错过 · 示例数据</p></div>'
                    f'</div></section>')
        return (f'<section class="videostage"><div class="videocover">'
                f'<button class="playbtn" data-play aria-label="播放或暂停">'
                f'{icon("play")}</button></div><h2>{title}</h2>'
                f'<p class="muted">{sub} · 示例数据</p></section>')
    if token == "story-rail":
        cells = "".join(
            f'<button class="story" data-toast="已打开{esc(a)}的故事">'
            f'<span class="avatar">{esc(a[0])}</span><span>{esc(a)}</span></button>'
            for _, a, _ in FEED_NOTES[:6])
        return f'<div class="storyrail">{cells}</div>'
    if token in ("product-grid", "gallery-grid", "album-grid"):
        return _cards(ctx)
    if token == "player-bar":
        return (f'<div class="playerbar"><span class="avatar">{icon("music", "ic sm")}</span>'
                f'<span class="smeta"><strong>{esc(TRACKS[0][0])}</strong>'
                f'<span class="muted">{esc(TRACKS[0][1])}</span></span>'
                f'<div class="track"><i style="width:46%"></i></div>'
                f'<button class="playbtn" data-play aria-label="播放或暂停">'
                f'{icon("play")}</button></div>')
    if token == "code-editor":
        return _code(ctx)
    if token == "diff-panel":
        return ('<section class="panel diff" aria-label="变更">'
                '<div class="add">+ out[\'rate\'] = ok / total</div>'
                '<div class="del">- out = df.sum()</div>'
                '<div>  return out.round(3)</div></section>')
    if token == "canvas":
        return (f'<section class="canvas" aria-label="画布">'
                f'<div class="canvasframe designframe"><h2>{esc(title)}</h2>'
                f'<div class="df-bar"></div><div class="df-bar short"></div>'
                f'<div class="df-row"><span class="df-box"></span><span class="df-box alt"></span><span class="df-box"></span></div>'
                f'<button class="btn" data-toast="已选中按钮图层">按钮</button></div>'
                f'<div class="canvasframe small"><strong>组件库</strong>'
                f'<p class="muted">按钮 · 输入框 · 卡片 · 示例数据</p></div></section>')
    if token == "doc-body":
        paras = "".join(f"<p>{esc(p)}</p>" for p in doc_paras(ctx))
        return (f'<article class="article">{head_block(ctx)}{paras}'
                f'<h2>小结</h2><p>这一期先记到这里。</p>'
                f'<p>下期把没收尾的补上，再对照着看。</p></article>')
    if token == "doc-blocks":
        blocks = "".join(
            f'<div class="docblock" data-filter-item><span class="blockhandle">⠿</span>'
            f'<div><strong>{esc(n)}</strong><p class="muted">{esc(m)} · {esc(v)}</p></div></div>'
            for n, m, v in claim_items(ctx)[0])
        return (f'<article class="article">{head_block(ctx)}'
                f'<button class="btn ghost" data-toast="斜杠菜单已打开">/ 插入块</button>'
                f'{blocks}</article>')
    if token == "answer-card":
        paras = "".join(f"<p>{esc(p)}</p>" for p in doc_paras(ctx))
        head = "" if ctx.get("title_shown") else f"<h1>{title}</h1>"
        ctx["title_shown"] = True
        return (f'<article class="panel article">{head}'
                f'<p class="sub">{sub} · 示例数据</p>{paras}</article>')
    if token == "source-cards":
        ctx["sig_used"] = True
        return sig_html("perplexity", d)
    if token == "pricing-table":
        return _cards(ctx, cover=False, items=PRICING_TIERS)
    if token == "detail-panel":
        if ctx.get("is_chat"):
            members = "".join(
                f'<div class="rowitem"><span class="avatar sm">'
                f'{esc(w[0])}</span><span class="smeta"><strong>{esc(w)}'
                f'</strong><span class="muted">{esc(r)}</span></span></div>'
                for w, r in (("阿岚", "群主"), ("白塔", "成员"),
                             ("你", "成员")))
            files = "".join(
                f'<div class="rowitem">{icon("doc", "ic sm")}'
                f'<span class="smeta"><strong>{esc(f)}</strong>'
                f'<span class="muted">会话文件</span></span></div>'
                for f in ("周报.md", "价格表.xlsx"))
            return (f'<aside class="panel detailpanel"><h2>会话信息</h2>'
                    f'<div class="rowlist">{members}{files}</div></aside>')
        _its = _items(ctx)
        n, m, v = _its[1] if len(_its) > 1 else _its[0]
        FIELDS = {
         "figma": (("图层", "Frame 1"), ("尺寸", "1180 × 800"), ("填充", "#FFFFFF"), ("圆角", "12")),
         "raycast": (("动作", "打开"), ("快捷键", "⌘ ↵"), ("类型", "命令"), ("扩展", "系统")),
         "github": (("About", "85 种 UI 风格"), ("语言", "Python"), ("Stars", "1.2k"), ("License", "MIT")),
         "huggingface": (("任务", "文本生成"), ("参数", "671B"), ("许可", "MIT"), ("下载", "2.4M")),
         "kimi": (("文件", "季度复盘.pdf"), ("页数", "42 页"), ("引用", "12 处"), ("模型", "长上下文")),
         "trello": (("列表", "进行中"), ("成员", "阿岚"), ("截止", "周五 18:00"), ("标签", "高优先级")),
         "linear-dark": (("状态", "进行中"), ("负责人", "阿岚"), ("截止", "周五"), ("优先级", "高")),
         "atlassian": (("状态", "进行中"), ("经办人", "阿岚"), ("截止", "周五"), ("优先级", "高")),
         "vercel": (("环境", "生产"), ("分支", "main"), ("构建", "42 秒"), ("域名", "ymtuan.live")),
        }
        fields = "".join(
            f'<div class="detailfield"><span class="muted">{icon("check", "ic sm")} {esc(k)}</span>'
            f'<strong>{esc(val)}</strong></div>'
            for k, val in FIELDS.get(style, (("说明", m), ("数值", v),
                                            ("更新", "刚刚"))))
        return (f'<aside class="panel detailpanel"><h2>{esc(n)}</h2>'
                f'<p class="muted">{esc(m)}</p><p class="price">{esc(v)}</p>'
                f'{fields}<div class="detailactions">'
                f'<button class="btn" data-toast="已打开{esc(n)}">'
                f'{icon("arrow", "ic sm")}打开</button>'
                f'<button class="btn ghost" data-toast="链接已复制">'
                f'{icon("share", "ic sm") if "share" in ICON_PATHS else icon("arrow", "ic sm")}分享</button>'
                f'</div></aside>')
    if token == "form-panel":
        labels = {"landing": ("姓名", "手机号", "人数"),
                  "shop": ("收货人", "地址", "电话"),
                  "music": ("主题", "风格", "歌词"),
                  "admin": ("项目", "数值", "日期"),
                  "dashboard": ("项目", "数值", "日期")}.get(
                      ctx["scene"], ("标题", "日期", "备注"))
        fields = "".join(
            f'<label class="field"><span>{esc(c)}</span>'
            f'<input type="text" placeholder="填写{esc(c)}" aria-label="{esc(c)}"></label>'
            for c in labels)
        form_head = {"landing": "报名", "shop": "下单", "music": "创作",
                     "admin": "新增记录", "dashboard": "新增记录"}.get(ctx["scene"], "填写")
        return (f'<section class="panel formpanel"><h2>{form_head}</h2>{fields}'
                f'<button class="btn wide" data-toast="已提交">提交</button></section>')
    if token == "settings-list":
        rows = "".join(
            f'<div class="rowitem">{icon("gear", "ic sm")}'
            f'<span class="smeta"><strong>{esc(n)}</strong>'
            f'<span class="muted">{esc(m)}</span></span>'
            f'<button class="chip" data-toast="已切换{esc(n)}">{esc(v)}</button></div>'
            for n, m, v in SETTINGS_ROWS)
        head = ('<div class="phead"><h2>设置</h2>'
                '<span class="sample">示例数据</span></div>')
        return (f'<section class="panel">{head}'
                f'<div class="rowlist">{rows}</div></section>')
    if token == "terminal-stream":
        stream = "".join(
            f'<p class="tline"><span class="tprompt">[{esc(m)}]</span> {esc(n)} '
            f'<span class="tval">{esc(v)}</span></p>' for n, m, v in claim_items(ctx)[0])
        return (f'<section class="panel termstream" data-stream aria-label="命令输出">'
                f'<p class="tline"><span class="tprompt">$</span> status --today</p>'
                f'{stream}</section>'
                f'<form class="composer termform" data-termform>'
                f'<span class="tprompt">$</span>'
                f'<input type="text" data-terminput placeholder="输入命令，回车执行" '
                f'aria-label="命令输入"><button type="submit" class="btn">执行</button></form>')
    if token == "newspaper-columns":
        nitems, _ = claim_items(ctx)
        heads = "".join(
            f'<article class="newsitem" data-filter-item><h3>{esc(n)}</h3>'
            f'<p class="muted">{esc(m)} · {esc(v)}</p></article>'
            for n, m, v in nitems[1:])
        paras = "".join(f"<p>{esc(p)}</p>" for p in doc_paras(ctx)[1:])
        return (f'<section class="columns"><article class="leadstory">'
                f'<h2>{esc(nitems[0][0])}</h2>'
                f'<p class="lead">{esc(doc_paras(ctx)[0])}</p>{paras}</article>'
                f'<aside class="newslist">{heads}</aside></section>')
    if token == "poster-type":
        if ctx.get("title_shown"):
            big, small = sub, "示例数据"
        else:
            big, small = title, f"{sub} · 示例数据"
            ctx["hero_title"] = True
            ctx["title_shown"] = True
        if big == sub:
            return f'<section class="hero poster">{sig_once(ctx)}</section>'
        return (f'<section class="hero poster"><p class="sub">{small}</p>'
                f'<h1 class="bigtitle">{big}</h1>{sig_once(ctx)}</section>')
    if token == "geometric-blocks":
        hues = [8, 48, 150, 210, 280, 330]
        blocks = "".join(
            f'<button class="geoblock" data-toast="已切到{esc(label)}">'
            f'{icon(ic)}<strong>{esc(label)}</strong></button>'
            for i, (ic, label) in enumerate(d[2]))
        return (f'<section class="geoblocks">{sig_once(ctx)}'
                f'<div class="geogrid">{blocks}</div></section>')
    if token == "profile-header":
        if ctx.get("title_shown"):
            return (f'<header class="profilehead"><span class="avatar big">团</span>'
                    f'<div><h2>羊毛团</h2><p class="muted">{sub} · 示例数据</p></div>'
                    f'<button class="btn" data-toast="已关注">关注</button></header>')
        ctx["title_shown"] = True
        return (f'<header class="profilehead"><span class="avatar big">团</span>'
                f'<div><h1>{title}</h1><p class="muted">{sub} · 示例数据</p></div>'
                f'<button class="btn" data-toast="已关注">关注</button></header>')
    if token == "profile-stats" and style in ("cyberpunk", "pixel-art"):
        cells = "".join(f'<div>{icon(ic, "ic sm")}<strong>{esc(v)}</strong><span>{esc(l)}</span></div>'
                        for ic, l, v in (("star", "等级", "42"), ("heart", "生命", "1,280"),
                                         ("flame", "能量", "86%")))
        return f'<div class="profilestats">{cells}</div>'
    if token == "profile-stats":
        cells = "".join(f'<div>{icon(ic, "ic sm")}<strong>{esc(v)}</strong><span>{esc(l)}</span></div>'
                        for (ic, _), (l, v, _) in zip(d[2], d[3][:3]))
        return f'<div class="profilestats">{cells}</div>'
    if token == "bottom-tabs":
        return bottom_bar(d, style)
    # 未知 token 直接报错，不许静默套模板
    raise KeyError(f"unknown layout region token: {token}")


def grammar_body(ctx):
    regions = ctx["regions"]
    side = [r for r in regions if r in SIDEBAR_REGIONS]
    bottom = [r for r in regions if r in BOTTOM_REGIONS]
    # 会话列表 + 聊天流是桌面分栏（列表列 + 聊天列），不是上下叠两屏；
    # DOM 顺序保持语法顺序，移动端只留聊天屏（见 GRAMMAR_CSS）。
    thread_col = ("thread-list" in regions
                  and bool({"chat-plain", "chat-bubbles"} & set(regions)))
    main_regions = [r for r in regions
                    if r not in SIDEBAR_REGIONS and r not in BOTTOM_REGIONS
                    and not (thread_col and r == "thread-list")]
    # Render in grammar order so dataset claiming / sig-once follow
    # the visual order, then assemble columns.
    rendered = {}
    for r in regions:
        if r in BOTTOM_REGIONS:
            continue
        rendered[r] = block_html(r, ctx)
    main = "".join(
        f'<div data-region="{r}" class="region region-{r}">{rendered[r]}</div>'
        for r in main_regions)
    # 标志组件只补一次：hero/poster/geometric 已渲染过就不再 prepend
    if "terminal-stream" not in regions and "mode-switch" not in regions and "source-cards" not in regions \
            and ctx["style"] in ("bauhaus", "swiss", "memphis", "vaporwave",
                                 "art-deco", "wabi-sabi", "pixel-art",
                                 "hand-drawn", "terminal"):
        sig = sig_once(ctx)
        if sig:
            main = (f'<div data-region="signature" class="region">{sig}</div>'
                    + main)
    if "示例数据" not in main:
        main = ('<p class="samplefoot"><span class="sample">示例数据</span></p>' + main
                if "composer" in regions else
                main + '<p class="samplefoot"><span class="sample">示例数据</span></p>')
    bottom_html = "".join(
        f'<div data-region="{r}" class="region region-{r}">'
        f'{block_html(r, ctx)}</div>' for r in bottom)
    cols = ""
    for r in side:
        cols += (f'<aside data-region="{r}" class="sidebar region-{r}">'
                 f'{rendered[r]}</aside>')
    if thread_col:
        cols += (f'<aside data-region="thread-list" '
                 f'class="threadcol region-thread-list">'
                 f'{rendered["thread-list"]}</aside>')
    if cols:
        n = len(side) + (1 if thread_col else 0)
        cls = f"layout-grammar has-side sides-{n}"
        if "chat-plain" in regions and ctx["style"] not in (
                "slack", "discord"):
            cls += " has-chatplain"
        if thread_col:
            cls += " has-threadcol"
        if "bottom-tabs" in regions:
            cls += " has-bottomtabs"
        return (f'<div class="{cls}">{cols}'
                f'<main class="main grammar-main">{main}</main></div>'
                f'{bottom_html}')
    cls = "layout-grammar"
    if "chat-plain" in regions and ctx["style"] not in ("slack", "discord"):
        cls += " has-chatplain"
    if "bottom-tabs" in regions:
        cls += " has-bottomtabs"
    return (f'<div class="{cls}"><main class="main grammar-main">'
            f'{main}</main></div>{bottom_html}')


GRAMMAR_CSS = """
.layout-grammar.has-side{display:grid;grid-template-columns:248px minmax(0,1fr);min-height:100vh}
.layout-grammar.has-side.sides-2{grid-template-columns:64px 248px minmax(0,1fr)}
.layout-grammar.has-side.sides-3{grid-template-columns:64px 228px minmax(0,1fr) 208px}
.layout-grammar.has-side.sides-3 .grammar-main{grid-column:3;grid-row:1}
.layout-grammar.has-side.sides-3 .region-outline-rail{grid-column:4;grid-row:1}
.layout-grammar.has-side.sides-2 .sidebar:first-child{padding:20px 8px;align-items:center}
.layout-grammar.has-side.sides-2 .sidebar:first-child .sidebrand strong,.layout-grammar.has-side.sides-2 .sidebar:first-child .sidefoot,.layout-grammar.has-side.sides-3 .sidebar:first-child .sidebrand strong,.layout-grammar.has-side.sides-3 .sidebar:first-child .sidefoot{display:none}
.layout-grammar .main{padding:22px 26px 110px;max-width:1180px;margin:0 auto;width:100%}
.layout-grammar.has-side .main{margin:0;max-width:none}
.grammar-main{display:flex;flex-direction:column;min-height:calc(100vh - 44px)}
.region{margin:0 0 20px}
.region-chat-plain,.region-chat-bubbles{padding-bottom:88px}
.region-composer{margin-top:auto;padding-top:24px;padding-bottom:14px;background:var(--bg);border-radius:var(--radius)}
.region-composer .composer{margin-bottom:0}
.has-bottomtabs .region-composer{bottom:92px}
.coverart{position:absolute;inset:0;width:100%;height:100%;display:block}
.itemcard .cover{height:132px;min-height:132px;width:calc(100% + 12px)}
.notecard .cover{position:relative}
.cover{overflow:hidden}
.igcover{overflow:hidden;position:relative;aspect-ratio:1}.igcover .coverart{aspect-ratio:1}
.recentgrid{margin-top:26px}.recentgrid h2{margin-bottom:12px}
.recentcard{display:grid;gap:6px;text-align:left;min-height:104px;align-content:start}
.agenda{margin-top:16px}
.grammar-main{min-height:calc(100vh - 44px)}
.region-composer{width:100%}
.postlist .post:last-child{border-bottom:none}
.itemcard h3{margin-top:2px}
.waterfall .cover{border-radius:calc(var(--radius) - 4px)}
.rowthumb{position:relative;width:64px;height:44px;border-radius:8px;overflow:hidden;flex:none}.region-chat-plain .stream{max-width:680px;margin:0 auto}
.region-chat-bubbles .stream{max-width:760px;margin:0 auto}
[data-style="slack"] .stream,[data-style="discord"] .stream{max-width:980px}
.layout-grammar.has-threadcol{grid-template-columns:320px minmax(0,1fr)}
.layout-grammar.has-threadcol.sides-2{grid-template-columns:64px 300px minmax(0,1fr)}
.layout-grammar.has-threadcol.sides-3{grid-template-columns:64px 248px 300px minmax(0,1fr)}
.threadcol{border-right:1px solid var(--line);padding:18px 14px;min-height:100vh}
.threadpanel{box-shadow:none}
.threadrow.on{background:rgba(127,127,127,.16);
box-shadow:inset 3px 0 0 var(--accent)}
.has-chatplain .region-composer{max-width:680px;margin-left:auto;
margin-right:auto}
.modes{display:inline-flex;gap:4px;background:var(--surface);
border:1px solid var(--line);border-radius:999px;padding:4px}
.modes button{min-height:40px;padding:6px 18px;border-radius:999px;
font-weight:600}
.modes button.on{background:var(--accent);color:var(--accent-ink)}
.cover{min-height:104px}
.itemcard .cover{margin:0 0 12px;align-self:stretch;width:100%}
.threadmeta{display:grid;justify-items:end;gap:4px}
.unread{min-width:20px;height:20px;padding:0 6px;border-radius:999px;
background:#c92a30;color:#fff;font-size:12px;font-weight:700;
display:inline-grid;place-items:center}
.avatar.sq{border-radius:9px}
.chathead{display:flex;align-items:center;gap:10px;padding:12px 4px;
border-bottom:1px solid var(--line);margin-bottom:16px}
.chathead .sample{margin-left:auto}
.region-chat-bubbles .msg.mine .bubble{background:var(--accent);
color:var(--accent-ink);border-color:transparent}
.region-chat-bubbles .msg.mine .bubble time{color:inherit}
.bubblewrap{display:grid;gap:3px;max-width:min(640px,86%)}
.bubblewrap .bubble{max-width:none}
.msgname{font-size:12.5px;color:var(--muted-on-bg,var(--muted));padding-left:4px}
.msg.flat{align-items:flex-start}
.flatbody{min-width:0}
.flathead{display:flex;gap:8px;align-items:baseline}
.flathead time{color:var(--muted-on-bg,var(--muted));font-size:12px}
.crumbs{display:flex;gap:8px;align-items:center;color:var(--muted-on-bg,var(--muted));padding:6px 0}
.tabhead{display:flex;gap:26px;border-bottom:1px solid var(--line);margin-bottom:16px}
.tabhead button{min-height:48px;font-weight:600;color:var(--muted-on-bg,var(--muted));border-bottom:3px solid transparent}
.tabhead button.on{color:var(--on-bg,var(--text));border-bottom-color:var(--accent)}
.wintool{display:flex;gap:8px;align-items:center;padding:8px 0}
.wintool .sample{margin-left:auto}
.igpost{max-width:520px;margin:0 auto 28px}.igpost header{display:flex;gap:10px;align-items:center;padding:10px 0}.igcover{aspect-ratio:1;border-radius:var(--radius)}
.post{display:flex;gap:12px;padding:16px 4px;border-bottom:1px solid var(--line)}
.postacts{display:flex;gap:18px;margin-top:8px;color:var(--muted-on-bg,var(--muted))}
.videostage.vertical{max-width:430px;margin:0 auto}
.videostage.vertical .videocover{aspect-ratio:9/14;position:relative;background:linear-gradient(160deg,#1a1a2e,#533483 60%,#e94560)}
.videorail{position:absolute;right:12px;bottom:90px;display:grid;gap:16px;color:#fff}
.videorail button{display:grid;justify-items:center;gap:3px;color:#fff;font-size:12px;min-height:44px;background:rgba(0,0,0,.45);border-radius:12px;padding:6px 8px}
.videocap{position:absolute;left:14px;right:76px;bottom:16px;color:#fff;text-align:left;background:rgba(0,0,0,.45);border-radius:12px;padding:8px 12px}
.designframe{display:grid;gap:14px;padding:28px}
.df-title{font-size:28px;font-weight:800}
.df-bar{height:12px;border-radius:6px;background:var(--line);width:72%}
.df-bar.short{width:46%}
.df-row{display:flex;gap:12px}.df-box{flex:1;height:84px;border-radius:var(--radius);background:var(--surface);border:1px solid var(--line)}
.df-box.alt{background:var(--accent);opacity:.55}
.hero.compact .bigtitle{font-size:32px}
.moderow{display:flex;align-items:center;gap:14px;flex-wrap:wrap}
.detailfield{display:flex;justify-content:space-between;gap:16px;
padding:9px 0;border-bottom:1px solid var(--line)}
.detailactions{display:flex;gap:10px;margin-top:16px}
.geogrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px}
.geoblock{min-height:56px;align-items:center;border-radius:var(--radius);padding:16px;background:var(--surface);border:1px solid var(--line);
display:flex;gap:8px;color:var(--text)}
.has-bottomtabs .region-player-bar .playerbar{position:static;margin:0}
.msg.plain{justify-content:flex-start}.msg.mine.plain{flex-direction:row;justify-content:flex-end}
.plainreply{max-width:88%;line-height:1.75;padding:6px 2px}
.modelbar{display:flex;align-items:center;gap:12px;padding:10px 0}
.modelbar .sample{margin-left:auto}
.rowlist{display:grid;gap:2px;width:100%}
.rowitem{display:flex;align-items:center;gap:12px;width:100%;text-align:left;
min-height:56px;padding:9px 10px;border-radius:12px}
.rowitem:hover{background:rgba(127,127,127,.14)}
.rowitem .smeta{flex:1;min-width:0;display:grid}
.card .rowval,.panel .rowval{color:var(--muted)}
.rowval{color:var(--muted-on-bg,var(--muted));font-variant-numeric:tabular-nums;white-space:nowrap}
.taskstate{font-size:12px;font-weight:700;border:1px solid var(--line);
border-radius:999px;padding:3px 10px;white-space:nowrap}
.permissionbar{display:flex;align-items:center;gap:10px;background:var(--surface);
border:1px solid var(--line);border-radius:999px;padding:8px 16px;flex-wrap:wrap}
.kanban{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;align-items:start}
.kcol{display:grid;gap:12px}.kcard{padding:16px}
.calgrid{display:grid;grid-template-columns:repeat(7,1fr);gap:6px}
.calcell{min-height:52px;border:1px solid var(--line);border-radius:10px;position:relative}
.calcell.on{background:var(--accent);color:var(--accent-ink)}
.calcell i{position:absolute;left:50%;bottom:7px;width:6px;height:6px;border-radius:50%;
background:var(--accent-text);transform:translateX(-50%)}
.timeline{display:grid;gap:16px}
.tlitem{display:flex;gap:14px}.tldot{width:12px;height:12px;border-radius:50%;
background:var(--accent);margin-top:7px;flex:none}
.videostage{display:grid;gap:12px}
.videocover{aspect-ratio:16/7;border-radius:var(--radius);display:grid;place-items:center;
background:linear-gradient(140deg,var(--accent),var(--surface-solid))}
.storyrail{display:flex;gap:18px;overflow-x:auto;padding:6px 2px}
.story{display:grid;justify-items:center;gap:6px;min-width:64px;min-height:44px}
.story .avatar{width:54px;height:54px;border:3px solid var(--accent)}
.region-player-bar{position:sticky;bottom:14px;z-index:6}
body:has(.region-player-bar) .sidebar{height:calc(100vh - 98px)}.playerbar{position:static;display:flex;align-items:center;gap:14px;
background:var(--surface-solid,var(--surface));border:1px solid var(--line);border-radius:999px;
padding:10px 18px;margin:0 16px 16px;box-shadow:var(--shadow);z-index:5}
.playerbar .smeta{display:grid;flex:0 1 190px;min-width:130px}
.playerbar .track{flex:1;min-width:70px}
.canvas{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:18px;
background:var(--surface);border:1px dashed var(--line);border-radius:var(--radius);padding:22px}
.canvasframe{background:var(--bg);border:1px solid var(--line);border-radius:12px;padding:20px;display:grid;gap:10px;align-content:start}
.docblock{display:flex;gap:12px;padding:12px 8px;border-bottom:1px solid var(--line)}
.blockhandle{color:var(--muted-on-bg,var(--muted))}
.field{display:grid;gap:6px;margin:0 0 14px}
.field input{min-height:48px;border:1px solid var(--line);border-radius:10px;
background:var(--surface);color:var(--text);padding:0 14px;font:inherit}
.profilehead{display:flex;align-items:center;gap:18px;flex-wrap:wrap}
.avatar.big{width:72px;height:72px;font-size:26px}
.profilestats{display:flex;gap:34px;flex-wrap:wrap}
.profilestats div{display:grid}.profilestats span{color:var(--muted-on-bg,var(--muted));font-size:13px}
.tabletoolbar{display:flex;gap:10px;flex-wrap:wrap;align-items:center}
.serverrail,.iconrail{display:grid;gap:10px;justify-items:center}
.serverrail .avatar{width:48px;height:48px;cursor:pointer}
.samplefoot{margin-top:26px}.region-app-topbar .brand{max-width:calc(100% - 168px);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.region-bottom-tabs .bottombar{display:flex;position:sticky;bottom:10px;margin:0 12px 12px}
@media(max-width:820px){
.layout-grammar.has-side,.layout-grammar.has-side.sides-2,
.layout-grammar.has-side.sides-3,.layout-grammar.has-threadcol,
.layout-grammar.has-threadcol.sides-2,
.layout-grammar.has-threadcol.sides-3{grid-template-columns:minmax(0,1fr)}
.layout-grammar.has-threadcol .threadcol{display:none}
.layout-grammar.has-side .sidebar{position:static;height:auto;border-right:none;
border-bottom:1px solid var(--line)}
.layout-grammar .main{padding:16px 16px 110px}
.kanban,.canvas{grid-template-columns:minmax(0,1fr)}
.region-bottom-tabs .bottombar{position:fixed;left:10px;right:10px;bottom:10px;margin:0}
}
"""



# ---------------------------------------------------------------- css / js
BASE_CSS = """
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--on-bg,var(--text));position:relative}
body::before{content:'';position:fixed;inset:0;background:linear-gradient(var(--bg-overlay),var(--bg-overlay)),var(--bg);z-index:-1}font-family:var(--font);
font-size:15px;line-height:1.6;-webkit-font-smoothing:antialiased}
h1{font-size:30px;line-height:1.25;margin:0;letter-spacing:-.01em}
h2{font-size:17px;margin:0}h3{font-size:15.5px;margin:0;line-height:1.45}
p{margin:0}.muted{color:var(--muted-on-bg,var(--muted))}.sub{color:var(--muted-on-bg,var(--muted));margin-top:6px}
.card .muted,.panel .muted,.stat .muted,.sidebar .muted,.bubble .muted,.composer .muted,.bottombar .muted,.playerbar .muted,.permissionbar .muted,.canvas .muted,.geoblock .muted,.notecard .muted,.search .muted,.card .sub,.panel .sub{color:var(--muted)}
button{font:inherit;color:inherit;background:none;border:none;cursor:pointer}
:focus-visible{outline:3px solid var(--accent-text);outline-offset:2px;border-radius:6px}
.ic{width:21px;height:21px;flex:none}.ic.sm{width:17px;height:17px}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:7px;
min-height:44px;padding:9px 18px;border-radius:calc(var(--radius) + 4px);
background:var(--accent);color:var(--accent-ink);font-weight:600;
box-shadow:var(--shadow);transition:transform var(--dur) var(--ease),
opacity var(--dur) var(--ease)}
.btn:hover{transform:translateY(calc(var(--lift) * -1))}
.btn:active{transform:translateY(1px) scale(.98)}
.btn.ghost{background:var(--surface);color:var(--text);
border:1px solid var(--line);box-shadow:none}
.btn.big{min-height:52px;padding:12px 26px;font-size:16px}
.btn.wide{width:100%}
.iconbtn{position:relative;width:44px;height:44px;border-radius:50%;
display:inline-grid;place-items:center;flex:none;
transition:background var(--dur) var(--ease)}
.iconbtn:hover{background:var(--surface)}
.iconbtn.on{color:var(--accent-text)}
.dotbadge{position:absolute;top:9px;right:10px;width:9px;height:9px;
border-radius:50%;background:#e5484d;border:2px solid var(--surface-solid)}
.chip{display:inline-flex;align-items:center;gap:5px;min-height:32px;
padding:4px 12px;border-radius:999px;background:var(--surface);
border:1px solid var(--line);color:var(--text);font-size:13px;white-space:nowrap}
button.chip{min-height:44px}
.chip.on{background:var(--accent);color:var(--accent-ink);border-color:transparent}
.chiprow{display:flex;gap:8px;flex-wrap:wrap;margin:16px 0}
.sample{font-size:12px;color:var(--muted);background:var(--surface);border:1px solid var(--line);
border-radius:999px;padding:2px 9px;white-space:nowrap}
.brand{display:flex;align-items:center;gap:9px;min-width:0}
.brand strong{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.search{display:flex;align-items:center;gap:8px;background:var(--surface);
border:1px solid var(--line);border-radius:999px;padding:0 14px;min-height:44px;
flex:1 1 180px;max-width:420px;color:var(--muted)}
input::placeholder,textarea::placeholder{color:var(--muted);opacity:1}
.search input{border:none;background:transparent;color:var(--text);
font:inherit;width:100%;min-width:0;outline:none;min-height:42px}
.topbar{display:flex;align-items:center;gap:14px;flex-wrap:wrap;
padding:14px 0 18px}
.topactions{display:flex;align-items:center;gap:8px;margin-left:auto}
.headblock{margin:6px 0 20px}
.card,.panel{color:var(--text);background:var(--surface);border:1px solid var(--line);
border-radius:var(--radius);box-shadow:var(--shadow);padding:20px;
transition:transform var(--dur) var(--ease)}
.card:hover{transform:translateY(calc(var(--lift) * -1))}
.panel{margin:0 0 20px}
.phead{display:flex;align-items:center;justify-content:space-between;
gap:12px;margin-bottom:14px;flex-wrap:wrap}
.stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;
margin:0 0 20px}
.stat{color:var(--text);background:var(--surface);border:1px solid var(--line);
border-radius:var(--radius);box-shadow:var(--shadow);padding:16px 18px;
display:flex;flex-direction:column;gap:2px;min-width:0}
.sl{color:var(--muted);font-size:13px}
.sv{font-size:25px;line-height:1.2;letter-spacing:-.01em;overflow-wrap:anywhere}
.sd{color:var(--accent-text);font-size:13px;font-weight:600}
.grid2{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);
gap:20px;align-items:start}
.grid3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;
margin:0 0 20px}
.tabs{display:flex;gap:4px;background:var(--surface);border:1px solid var(--line);
border-radius:999px;padding:3px}
.tab{min-height:38px;padding:6px 16px;border-radius:999px;color:var(--muted);
font-weight:600}
.tab.on{background:var(--accent);color:var(--accent-ink)}
.tabpane{display:none}.tabpane.on{display:block}
.chartwrap{display:flex;gap:16px;align-items:center}
.chart{flex:1;min-width:0;width:100%;height:auto}
.gridline{stroke:var(--line);stroke-width:1}
.line{fill:none;stroke:var(--accent-text);stroke-width:3;
stroke-linecap:round;stroke-linejoin:round}
.area{fill:var(--accent);opacity:.16}
.bar{fill:var(--accent)}
.dot{fill:var(--surface-solid);stroke:var(--accent-text);stroke-width:2.5}
.axis{fill:var(--text);font-size:16px;text-anchor:middle}
.donut{width:118px;height:118px;flex:none;transform:rotate(-90deg)}
.donut-bg{fill:none;stroke:var(--line);stroke-width:13}
.donut-fg{fill:none;stroke:var(--accent-text);stroke-width:13;
stroke-linecap:round}
.donut-num{fill:var(--text);font-size:27px;font-weight:700;
text-anchor:middle;transform:rotate(90deg);transform-origin:center}
.donut-lab{fill:var(--muted);font-size:13px;text-anchor:middle;
transform:rotate(90deg);transform-origin:center}
.tablewrap{overflow-x:auto;overflow-y:hidden;border-radius:calc(var(--radius) - 2px);
scrollbar-width:auto;-webkit-overflow-scrolling:touch}
.tablewrap::-webkit-scrollbar{height:10px}
.tablewrap::-webkit-scrollbar-thumb{background:var(--muted);border-radius:6px}
.tablewrap::-webkit-scrollbar-track{background:var(--surface)}
table{width:100%;min-width:560px;border-collapse:collapse}
th,td{text-align:left;padding:12px 14px;border-bottom:1px solid var(--line);
vertical-align:middle}
th{color:var(--muted);font-size:13px;font-weight:600;white-space:nowrap}
td{min-width:96px;max-width:320px}
td:first-child{min-width:180px}
td.num,th.num{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
.tname{font-weight:600}
.scrollhint{display:none;color:var(--muted);font-size:12.5px;margin-top:8px}
.checks{list-style:none;margin:0;padding:0;display:grid;gap:4px}
.check{display:flex;align-items:center;gap:11px;min-height:48px;
padding:6px 8px;border-radius:10px;cursor:pointer}
.check:hover{background:var(--surface)}
.check input{position:absolute;opacity:0;width:44px;height:44px;margin:0}
.check .box{width:24px;height:24px;flex:none;border:2px solid var(--muted);
border-radius:7px;display:grid;place-items:center;color:transparent;
transition:all var(--dur) var(--ease)}
.check input:checked + .box{background:var(--accent);
border-color:var(--accent);color:var(--accent-ink)}
.check input:focus-visible + .box{outline:3px solid var(--accent-text);
outline-offset:2px}
.check input:checked ~ .ctext{color:var(--muted);text-decoration:line-through}
.count{font-weight:700;color:var(--accent-text);font-variant-numeric:tabular-nums}
.progress{height:9px;border-radius:99px;background:var(--surface);
border:1px solid var(--line);overflow:hidden;margin-top:14px}
.progress i{display:block;height:100%;background:var(--accent);
border-radius:99px;transition:width var(--dur) var(--ease)}
.sig{margin:0 0 20px;display:flex;align-items:center;gap:12px;flex-wrap:wrap}
.avatar{width:38px;height:38px;flex:none;border-radius:50%;
background:var(--accent);color:var(--accent-ink);display:grid;
place-items:center;font-weight:700}
.avatar.sm{width:26px;height:26px;font-size:12.5px}
.toast{position:fixed;left:50%;bottom:96px;transform:translate(-50%,16px);
background:var(--text);color:var(--surface-solid);padding:12px 20px;
border-radius:999px;font-weight:600;opacity:0;pointer-events:none;
transition:all var(--dur) var(--ease);z-index:30;max-width:calc(100vw - 32px);
text-align:center;box-shadow:0 10px 30px rgba(0,0,0,.25)}
.toast.show{opacity:1;transform:translate(-50%,0)}
.bottombar{display:none}
.reveal{animation:rise var(--dur) var(--ease) both}
@keyframes rise{from{opacity:0;transform:translateY(10px)}}
@media (prefers-reduced-motion:reduce){
*,*:before,*:after{animation:none!important;transition:none!important;
scroll-behavior:auto!important}}
"""

FAMILY_CSS = """
.layout-sidebar,.layout-chat,.layout-doc{display:grid;
grid-template-columns:248px minmax(0,1fr);min-height:100vh}
.sidebar{color:var(--text);border-right:1px solid var(--line);background:var(--surface);
padding:20px 14px;display:flex;flex-direction:column;gap:14px;
position:sticky;top:0;height:100vh;overflow-y:auto}
.sidebar .search{flex:none;width:100%;max-width:none}
.sidebrand{display:flex;align-items:center;gap:9px;padding:4px 8px}
.sidebrand .iconbtn{margin-left:auto}
.sidenav{display:grid;gap:3px}
.navitem{color:var(--text);display:flex;align-items:center;gap:11px;min-height:48px;
padding:8px 12px;border-radius:calc(var(--radius) - 2px);text-align:left;
font-weight:550;width:100%}
.navitem:hover{background:rgba(127,127,127,.16)}
.navitem.on{background:var(--accent);color:var(--accent-ink)}
.sidefoot{margin-top:auto;display:flex;align-items:center;gap:10px;
padding:10px 8px;border-top:1px solid var(--line)}
.sidefoot div{display:flex;flex-direction:column;line-height:1.35;min-width:0}
.main{padding:10px 30px 56px;min-width:0;max-width:1180px;width:100%;
margin:0 auto}
.traffic{gap:8px}.tdot{width:14px;height:14px;border-radius:50%;flex:none;
min-width:14px;padding:0}.tdot.r{background:#ff5f57}.tdot.y{background:#febc2e}
.tdot.g{background:#28c840}
.capsule{background:var(--surface);border:1px solid var(--line);
border-radius:999px;padding:4px;width:max-content;max-width:100%}
.capsule button{min-height:44px;padding:8px 20px;border-radius:999px;
font-weight:600}.capsule button.on{background:var(--accent);
color:var(--accent-ink)}
.flatrow{gap:0}.flatb{width:56px;height:34px;display:block}
.sunrow{gap:18px}.big{font-size:21px;font-weight:700}
.sessions{display:grid;gap:3px}
.session{display:flex;align-items:center;gap:11px;min-height:56px;
padding:8px 10px;border-radius:14px;text-align:left;width:100%}
.session:hover{background:rgba(127,127,127,.14)}
.session.on{background:rgba(127,127,127,.18);outline:1px solid var(--line)}
.smeta{display:flex;flex-direction:column;line-height:1.35;min-width:0;flex:1}
.smeta strong,.smeta .muted{white-space:nowrap;overflow:hidden;
text-overflow:ellipsis}
.stream{display:grid;gap:12px;padding:8px 0 22px}
.msg{display:flex;gap:11px;align-items:flex-start}
.msg.mine{flex-direction:row-reverse}
.bubble{color:var(--text);max-width:min(640px,86%);padding:13px 17px;border-radius:20px;
background:var(--surface);border:1px solid var(--line)}
.bubble p{line-height:1.7}
.bubble time{display:block;color:var(--muted);font-size:12px;margin-top:5px}
.msg.mine .bubble{border-bottom-right-radius:6px}
.msg:not(.mine) .bubble{border-bottom-left-radius:6px}
.composer{color:var(--text);display:flex;align-items:center;gap:6px;background:var(--surface);
border:1px solid var(--line);border-radius:999px;padding:6px 8px 6px 6px;
box-shadow:var(--shadow);margin:0 0 22px;position:sticky;bottom:18px;z-index:5}
.composer textarea{flex:1;min-width:0;border:none;background:transparent;
color:var(--text);font:inherit;resize:none;outline:none;padding:10px 6px;
max-height:110px}
.sendbtn{width:44px;height:44px;flex:none;border-radius:50%;
background:var(--surface);border:1px solid var(--line);color:var(--muted);display:grid;place-items:center;
transition:all var(--dur) var(--ease)}
.sendbtn.ready{background:var(--accent);color:var(--accent-ink)}
.sendbtn.generating{background:var(--text);color:var(--surface-solid)}
.sendbtn.generating .ic{display:none}
.sendbtn.generating:after{content:'';width:14px;height:14px;
background:currentColor;border-radius:3px}
.docmain .article{max-width:780px}
.article p{line-height:1.85;margin:0 0 16px}
.article .lead{font-size:18px;line-height:1.8}
.layout-poster .main,.layout-shop .main,.layout-feed .main,
.layout-terminal .main,.layout-paper .main{padding-top:6px}
.posternav,.shopbar,.feedhead,.termbar{display:flex;align-items:center;
gap:16px;flex-wrap:wrap;padding:16px 30px;max-width:1180px;margin:0 auto;
width:100%}
.topnav{display:flex;gap:2px;flex-wrap:wrap;align-items:center}
.topbar-row{display:flex;align-items:center;gap:18px;flex-wrap:wrap}
.region-top-nav .sidebar{display:flex;align-items:center;gap:18px;flex-wrap:wrap}
.region-top-nav .sidefoot{display:none}
.topnav .navitem{width:auto;min-height:44px;color:var(--on-bg,var(--text))}
.topnav .navitem.on,.sidebar .navitem.on{color:var(--accent-ink)}
.hero{padding:34px 0 8px}
.bigtitle{font-size:clamp(44px,8vw,88px);line-height:1.08;font-weight:850;
letter-spacing:-.03em;margin:10px 0 22px;overflow-wrap:anywhere}
.herocta{display:flex;gap:12px;flex-wrap:wrap;margin:0 0 26px}
.itemcard{display:flex;flex-direction:column;gap:10px;align-items:flex-start}
.itemcard .btn{margin-top:auto}
.price{font-size:21px;font-weight:800}
.cover{position:relative;border-radius:calc(var(--radius) - 2px);
min-height:150px;display:flex;align-items:flex-end;padding:14px;
margin:-6px -6px 4px}
.covernum{font-size:26px;font-weight:850;color:#fff;background:rgba(0,0,0,.48);
border-radius:10px;padding:2px 12px;text-shadow:0 2px 12px rgba(0,0,0,.35)}
.product{display:flex;flex-direction:column;gap:7px}
.product .muted{font-size:13.5px}
.buyrow{display:flex;align-items:center;justify-content:space-between;gap:10px}
.qty{display:inline-flex;align-items:center;gap:4px;border:1px solid var(--line);
border-radius:999px;padding:2px}
.qty button{width:44px;height:44px;border-radius:50%;font-size:19px}
.qty b{min-width:22px;text-align:center}
.like{position:absolute;top:10px;right:10px;background:rgba(255,255,255,.88);
color:#333}
.like.liked{color:#d91b36}
.like.liked svg{fill:#d91b36}
.layout-mobile{display:flex;justify-content:center;padding:26px 14px 0}
.phone{width:min(430px,100%);background:var(--bg);
border:1px solid var(--line);border-radius:38px;box-shadow:var(--shadow);
overflow:hidden;display:flex;flex-direction:column;min-height:calc(100vh - 52px)}
.phonehead{display:flex;align-items:center;justify-content:space-between;
padding:16px 18px 4px}
.phonemain{padding:8px 18px 26px;flex:1}
.phonemain .stats{grid-template-columns:repeat(2,minmax(0,1fr))}
.phonemain .chartwrap{flex-direction:column}
.phonemain .search{max-width:none;width:100%;margin-bottom:16px}
.player{display:flex;flex-direction:column;gap:12px;align-items:center;
text-align:center}
.track{width:100%;height:8px;border-radius:99px;background:var(--surface);
border:1px solid var(--line);overflow:hidden}
.track i{display:block;height:100%;background:var(--accent)}
.playrow{display:flex;align-items:center;gap:18px}
.playbtn{width:62px;height:62px;border-radius:50%;background:var(--accent);
color:var(--accent-ink);display:grid;place-items:center}
.playbtn .ic{width:27px;height:27px}
.layout-editor{display:grid;grid-template-columns:58px 228px minmax(0,1fr);
min-height:100vh}
.activity{border-right:1px solid var(--line);background:var(--surface);
display:flex;flex-direction:column;align-items:center;gap:8px;padding:16px 0}
.fileside{position:static;height:auto}
.editortabs{display:flex;align-items:center;gap:8px;flex-wrap:wrap;
padding:14px 0 6px}
.etab{min-height:44px;padding:8px 16px;border-radius:10px 10px 0 0;
border:1px solid var(--line);background:var(--surface);font-family:ui-monospace,Menlo,monospace}
.etab.on{border-bottom-color:transparent;font-weight:700}
.editortabs .btn{margin-left:auto}
.codepanel{padding:14px 0;overflow-x:auto}
.codeline{display:flex;gap:16px;padding:2.5px 18px;white-space:pre;
font-family:ui-monospace,"SF Mono",Menlo,monospace;font-size:13.5px;
line-height:1.65;min-width:max-content}
.codeline .ln{color:var(--muted);width:26px;text-align:right;flex:none;
user-select:none}
.codeline.add{background:rgba(46,160,67,.14)}
.codeline.del{background:rgba(229,72,77,.13)}
.feeds{display:flex;gap:26px}
.feeds button{min-height:48px;font-size:17px;font-weight:600;
color:var(--muted-on-bg,var(--muted));border-bottom:3px solid transparent;padding:8px 2px}
.feeds button.on{color:var(--on-bg,var(--text));border-bottom-color:#ff2442}
.waterfall{columns:2;column-gap:16px;margin:0 0 22px}
.notecard{break-inside:avoid;margin:0 0 16px;padding:12px}
.notecard .cover{margin:0 0 10px;min-height:0}
.notecard h3{margin-bottom:9px}
.notemeta{display:flex;align-items:center;gap:8px}
.notemeta .muted{flex:1;min-width:0;white-space:nowrap;overflow:hidden;
text-overflow:ellipsis;font-size:13px}
.likebtn{display:inline-flex;align-items:center;gap:5px;min-height:44px;
padding:6px 8px;color:var(--muted);font-size:13px;font-weight:600}
.likebtn.liked{color:#d91b36}
.likebtn.liked svg{fill:#d91b36}
.termbar{font-family:ui-monospace,Menlo,monospace}
.termstream{font-family:ui-monospace,"SF Mono",Menlo,monospace;
font-size:13.5px;line-height:1.9}
.tline{overflow-wrap:anywhere}
.tprompt{color:var(--accent-text);font-weight:700}
.tval{color:var(--accent-text)}
.termform{border-radius:12px;padding:8px 8px 8px 16px}
.termform input{flex:1;min-width:0;background:transparent;border:none;
color:var(--text);font:inherit;outline:none;min-height:44px}
.masthead{text-align:center;padding:30px 20px 4px;max-width:1180px;
margin:0 auto;width:100%}
.dateline{color:var(--muted-on-bg,var(--muted));font-size:13.5px;letter-spacing:.08em}
.papername{font-size:clamp(40px,7vw,72px);font-weight:900;margin:8px 0 4px}
.paperbar{display:flex;align-items:center;gap:14px;flex-wrap:wrap;
justify-content:space-between;padding:10px 0;text-align:left}
.columns{display:grid;grid-template-columns:minmax(0,1.45fr) minmax(0,1fr);
gap:34px;margin:0 0 22px}
.leadstory p{line-height:1.9;margin:0 0 15px}
.leadstory .lead{font-size:18px}
.leadstory .lead:first-letter{font-size:52px;font-weight:900;float:left;
line-height:.95;padding:4px 10px 0 0}
.newslist{display:grid;gap:0;align-content:start}
.newsitem{padding:13px 2px;border-bottom:1px solid var(--line)}
.newsitem .muted{font-size:13.5px;margin-top:3px}
@media (max-width:980px){
.layout-sidebar,.layout-chat,.layout-doc{grid-template-columns:76px minmax(0,1fr)}
.sidebar{padding:18px 10px;align-items:center}
.sidebar .navitem,.sidebar .session{justify-content:center;padding:8px}
.sidebar .navitem span,.sidebar .smeta,.sidebar .sidebrand strong,
.sidebar .sidefoot div,.sidebar .search,.sidebar .sidebrand .iconbtn,
.sidebar .badge{display:none}
.sidebar .sidebrand{justify-content:center;padding:4px 0}
.sidebar .sessions{width:100%}
.sidebar .session{justify-content:center;padding:8px 4px}
.sidebar .sidefoot{justify-content:center}
.layout-editor{grid-template-columns:54px 76px minmax(0,1fr)}
.grid3{grid-template-columns:repeat(2,minmax(0,1fr))}
.grid2{grid-template-columns:minmax(0,1fr)}
.stats{grid-template-columns:repeat(2,minmax(0,1fr))}
.columns{grid-template-columns:minmax(0,1fr)}
.scrollhint{display:block}
.main{padding:8px 20px 52px}
.posternav,.shopbar,.feedhead,.termbar{padding:14px 20px}}
@media (max-width:640px){
body{font-size:14.5px}h1{font-size:25px}
.layout-sidebar,.layout-chat,.layout-doc,.layout-editor{display:block}
.sidebar,.activity{display:none}
.main{padding:6px 16px 118px}
.posternav,.shopbar,.feedhead,.termbar{padding:12px 16px}
.topnav{display:none}
.search{max-width:none;flex-basis:100%;order:3}
.topactions{margin-left:auto}
.grid3{grid-template-columns:minmax(0,1fr)}
.products{grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.product{padding:13px}.cover{min-height:104px}
.buyrow{flex-direction:column;align-items:flex-start;gap:6px}
.chartwrap{flex-direction:column}
.donut{width:104px;height:104px}
table{min-width:0}
thead{display:none}
tbody,tr,td{display:block}
tr{background:var(--surface);border:1px solid var(--line);
border-radius:var(--radius);padding:8px 14px;margin-bottom:12px}
td{display:flex;align-items:center;justify-content:space-between;gap:16px;
min-width:0;max-width:none;padding:9px 0;border-bottom:1px dashed var(--line)}
td:last-child{border-bottom:none}
td:before{content:attr(data-label);color:var(--muted);font-size:13px;
flex:none}
td.num{text-align:right}
.scrollhint{display:none}
.composer{bottom:92px}
.layout-mobile{padding:0}
.phone{border:none;border-radius:0;min-height:100vh}
.phonemain{padding-bottom:104px}
.bottombar{display:flex;position:fixed;left:10px;right:10px;bottom:10px;
z-index:20;background:var(--surface-solid,var(--surface));border:1px solid var(--line);
border-radius:24px;box-shadow:0 12px 34px rgba(0,0,0,.18);
backdrop-filter:blur(18px) saturate(1.6);padding:5px}
.layout-mobile .bottombar{left:50%;right:auto;transform:translateX(-50%);
width:min(410px,calc(100vw - 20px))}
.bitem{flex:1;min-height:56px;display:flex;flex-direction:column;
align-items:center;justify-content:center;gap:2px;font-size:11.5px;
color:var(--muted);border-radius:18px;padding:5px 2px}
.bitem.on{color:var(--accent-text);font-weight:700}
.pluscell{flex:0 0 64px}
.toast{bottom:104px}
.waterfall{column-gap:10px}.notecard{padding:9px;margin-bottom:10px}
.feeds{gap:18px}.feeds button{font-size:16px}
.bigtitle{font-size:42px}
.hero{padding-top:18px}}
@media print{.bottombar,.toast,.composer{display:none!important}
body{background:#fff}}
"""

JS = """
const toastEl=document.createElement('div');toastEl.className='toast';
toastEl.setAttribute('role','status');document.body.appendChild(toastEl);
let toastTimer;function toast(msg){toastEl.textContent=msg;
toastEl.classList.add('show');clearTimeout(toastTimer);
toastTimer=setTimeout(()=>toastEl.classList.remove('show'),2200)}
document.querySelectorAll('[data-toast]').forEach(el=>{
el.addEventListener('click',()=>toast(el.dataset.toast))});
document.querySelectorAll('.navitem,.bitem,.chip,.capsule button,.modes button,.feeds button,.etab').forEach(el=>{
el.addEventListener('click',()=>{const p=el.parentElement;
p.querySelectorAll('.on').forEach(x=>x.classList.remove('on'));
el.classList.add('on')})});
document.querySelectorAll('.tabs').forEach(tabs=>{
tabs.querySelectorAll('.tab').forEach(tab=>tab.addEventListener('click',()=>{
tabs.querySelectorAll('.tab').forEach(x=>x.classList.remove('on'));
tab.classList.add('on');const panel=tabs.closest('.panel');
panel.querySelectorAll('.tabpane').forEach(p=>p.classList.toggle('on',
p.dataset.pane===tab.dataset.tab));toast(tab.textContent.trim()+'图')}))});
const search=document.querySelector('[data-search]');
if(search){search.addEventListener('input',()=>{
const q=search.value.trim().toLowerCase();let shown=0;
document.querySelectorAll('[data-filter-item]').forEach(item=>{
const hit=!q||item.textContent.toLowerCase().includes(q);
item.style.display=hit?'':'none';if(hit)shown++});
if(q)toast('找到 '+shown+' 项')})}
document.querySelectorAll('.checkpanel').forEach(panel=>{
const boxes=panel.querySelectorAll('input[type=checkbox]');
const count=panel.querySelector('[data-count]');
const bar=panel.querySelector('[data-progress]');
function sync(){const done=[...boxes].filter(b=>b.checked).length;
count.textContent=done+' / '+boxes.length;
bar.style.width=(done/boxes.length*100)+'%'}
boxes.forEach(b=>b.addEventListener('change',()=>{sync();
toast(b.checked?'已完成一项':'已取消完成')}));sync()});
document.querySelectorAll('[data-like]').forEach(btn=>{
btn.addEventListener('click',()=>{const on=btn.classList.toggle('liked');
const num=btn.querySelector('[data-like-num]');
if(num){const v=parseInt(num.textContent.replace(/,/g,''),10)||0;
num.textContent=(v+(on?1:-1)).toLocaleString('en-US')}
toast(on?'已点赞':'已取消点赞')})});
document.querySelectorAll('.qty').forEach(qty=>{
const num=qty.querySelector('[data-qty-num]');
qty.querySelectorAll('[data-qty]').forEach(btn=>
btn.addEventListener('click',()=>{let v=parseInt(num.textContent,10)+
parseInt(btn.dataset.qty,10);v=Math.max(1,Math.min(9,v));
num.textContent=v;toast('数量 '+v)}))});
const composer=document.querySelector('[data-composer]');
if(composer){const input=composer.querySelector('[data-composer-input]');
const send=composer.querySelector('[data-send]');
input.addEventListener('input',()=>send.classList.toggle('ready',
input.value.trim().length>0));
composer.addEventListener('submit',e=>{e.preventDefault();
const text=input.value.trim();if(!text){toast('先写点什么');return}
send.classList.remove('ready');send.classList.add('generating');
send.setAttribute('aria-label','停止生成');
const stream=document.querySelector('[data-stream]');
const mine=document.createElement('div');mine.className='msg mine';
mine.innerHTML='<span class="avatar">我</span><div class="bubble bubble-u"><p></p><time>刚刚</time></div>';
mine.querySelector('p').textContent=text;stream.appendChild(mine);
input.value='';mine.scrollIntoView({behavior:'smooth',block:'end'});
setTimeout(()=>{send.classList.remove('generating');
send.setAttribute('aria-label','发送');
const reply=document.createElement('div');reply.className='msg';
reply.innerHTML='<span class="avatar">助</span><div class="bubble"><p>收到，我记下了。清单和数字都同步更新。</p><time>刚刚</time></div>';
stream.appendChild(reply);reply.scrollIntoView({behavior:'smooth',block:'end'});
toast('已回复')},900)})}
const play=document.querySelector('[data-play]');
if(play){let playing=false;play.addEventListener('click',()=>{
playing=!playing;play.innerHTML=playing?
'<svg class="ic" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="6" y="5" width="4" height="14" rx="1"/><rect x="14" y="5" width="4" height="14" rx="1"/></svg>':
'<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" aria-hidden="true"><path d="M7 4.5v15l13-7.5z"/></svg>';
toast(playing?'正在播放':'已暂停')})}
const term=document.querySelector('[data-termform]');
if(term){term.addEventListener('submit',e=>{e.preventDefault();
const input=term.querySelector('[data-terminput]');
const cmd=input.value.trim()||'status';
const stream=document.querySelector('[data-stream]');
const line=document.createElement('p');line.className='tline';
line.innerHTML='<span class="tprompt">$</span> ';
line.appendChild(document.createTextNode(cmd));
stream.appendChild(line);
const out=document.createElement('p');out.className='tline';
out.textContent='ok · '+cmd+' · 0.42s';stream.appendChild(out);
input.value='';out.scrollIntoView({behavior:'smooth',block:'end'});
toast('命令已执行')})}
const io='IntersectionObserver'in window?new IntersectionObserver(es=>{
es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('reveal');
io.unobserve(e.target)}})},{threshold:.08}):null;
document.querySelectorAll('.panel,.card,.stat').forEach(el=>{
if(io)io.observe(el);else el.classList.add('reveal')});
"""


# ---------------------------------------------------------------- render
def render_case(slug):
    scene, style = split_slug(slug)
    family = family_of(slug)
    info = read_style(style)
    tok = info["tokens"]
    bg_raw = tok.get("background", "#ffffff")
    bg_base = first_hex(bg_raw, "#ffffff")
    surface_raw = tok.get("surface", "#ffffff")
    surface_solid = composite(surface_raw, bg_base)
    # Text sits on cards (surface); page chrome sits on the page
    # background. Adjusting one colour against BOTH grounds whitened
    # Trello text (blue board + white cards -> white on white), so
    # each ground gets its own token: --text/--muted/--accent-text on
    # surface, --on-bg/--muted-on-bg/--accent-on-bg on the page bg.
    # 2026-12-21 rendered-pixel audit: a translucent surface must be
    # composited over EVERY gradient stop, not just the first — a
    # card low on a vaporwave/glass gradient sits on the light end,
    # and token math against the dark first stop passed white-on-
    # near-white text. Same for on-bg colours vs every stop; when no
    # ink can reach 5.2 against the worst stop (white on the rose
    # end of a gradient), a translucent overlay darkens/lightens the
    # whole backdrop until it can.
    stops = re.findall(r"#[0-9a-fA-F]{6}", bg_raw) or [bg_base]
    # Translucent radial washes over the gradient (glass pink/blue
    # glows) are real grounds too: composite each strong rgba stop
    # over every hex stop and judge against those as well.
    for rgba in re.findall(r"rgba\([^)]+\)", bg_raw):
        parts = [float(x) for x in re.findall(r"[\d.]+", rgba)]
        if len(parts) == 4 and parts[3] >= 0.25:
            stops += [composite(rgba, s) for s in list(stops)]
    adjustments = []
    on_bg, _ = adjust_for_contrast(
        first_hex(tok.get("text", "#111111")), stops)
    muted_on_bg, _ = adjust_for_contrast(
        first_hex(tok.get("muted", "#666666")), stops)
    bg_overlay = "rgba(0,0,0,0)"
    if min(contrast(on_bg, s) for s in stops) < 5.2 or \
            min(contrast(muted_on_bg, s) for s in stops) < 5.2:
        dark_ink = luminance(hex_rgb(on_bg)) < 0.5
        bg_overlay = ("rgba(255,255,255,.22)" if dark_ink
                      else "rgba(0,0,0,.22)")
        stops = [composite(bg_overlay, s) for s in stops]
        adjustments.append(f"bg overlay {bg_overlay} for on-bg contrast")
        on_bg, _ = adjust_for_contrast(on_bg, stops)
        muted_on_bg, _ = adjust_for_contrast(muted_on_bg, stops)
    grounds = [composite(surface_raw, s) for s in stops]
    text_hex, changed = adjust_for_contrast(
        first_hex(tok.get("text", "#111111")), grounds)
    if changed:
        adjustments.append(f"text {tok.get('text')} -> {text_hex}")
    muted_hex, changed = adjust_for_contrast(
        first_hex(tok.get("muted", "#666666")), grounds)
    if changed:
        adjustments.append(f"muted {tok.get('muted')} -> {muted_hex}")
    if on_bg != text_hex:
        adjustments.append(f"on-bg -> {on_bg}")
    accent_raw = tok.get("accent", "#333333")
    accent_hex = first_hex(accent_raw, "#333333")
    accent_text, changed = adjust_for_contrast(accent_hex, grounds)
    if changed:
        adjustments.append(f"accent-text {accent_hex} -> {accent_text}")
    accent_on_bg, _ = adjust_for_contrast(accent_hex, stops)
    accent_ink = "#ffffff" if contrast("#ffffff", accent_hex) >= \
        contrast("#111111", accent_hex) else "#111111"
    if contrast(accent_ink, accent_hex) < 4.5:
        accent_hex, _ = adjust_for_contrast(accent_hex, [accent_ink])
        adjustments.append(f"accent bg -> {accent_hex} for ink contrast")
    border_raw = tok.get("border", "")
    line = composite(border_raw, bg_base) if ("#" in border_raw
           or "rgb" in border_raw) else (
        "rgba(255,255,255,.22)" if luminance(hex_rgb(bg_base)) < 0.18
        else "rgba(0,0,0,.14)")
    if luminance(hex_rgb(bg_base)) < 0.18 and "#" in border_raw:
        line = adjust_for_contrast(line, grounds, target=1.6)[0]
    radius = tok.get("radius", "12px")
    if not re.fullmatch(r"\d+px", radius or ""):
        radius = "12px"
    shadow = tok.get("shadow", "none") or "none"
    dur, lift, ease = motion_params(info)
    grammar = grammar_of(style)
    # 同一风格的第二个案例用 alt_regions，避免两案同骨架
    seen = [s for s in FLAGSHIPS + NEW_CASES
            if split_slug(s)[1] == style]
    regions = grammar["regions"] if seen.index(slug) == 0 \
        else grammar.get("alt_regions") or grammar["regions"]
    pool, pool_idx, data = data_entry_for_grammar(slug, style, regions)
    TITLES = {
     "canva": ("设计模板", "海报 · 封面 · 演示"), "netflix": ("今晚看什么", "剧集 · 电影 · 纪录片"),
     "cyberpunk": ("夜之城竞技场", "赛季 · 段位 · 任务"), "pixel-art": ("像素冒险", "关卡 · 排行 · 装备"),
     "runway": ("视频生成", "文生视频 · 图生视频"), "midjourney": ("图片生成", "探索 · 我的作品"),
     "v0": ("一句话生成页面", "提示词 · 预览 · 部署"), "lovable": ("一句话建站", "描述 · 生成 · 发布"),
     "figma": ("产品设计稿", "画框 · 组件 · 原型"), "raycast": ("命令面板", "搜索命令与文件"),
     "github": ("ymt-ui-style-system", "85 种 UI 风格"), "huggingface": ("模型库", "文本 · 图像 · 音频"),
     "spotify": ("夜航电台", "歌单 · 专辑 · 播客"), "suno": ("AI 作曲", "创作 · 我的歌曲"),
     "douyin": ("抖音推荐", "短视频"), "instagram": ("动态", "关注的人"), "x": ("主页", "为你推荐"),
     "weibo": ("微博热榜", "关注 · 热门"), "youtube": ("视频首页", "订阅 · 推荐"),
     "bilibili": ("视频首页", "番剧 · 游戏 · 知识"), "xiaohongshu": ("发现", "穿搭 · 美食 · 旅行"),
     "pinterest": ("灵感收藏", "家居 · 穿搭 · 美食"), "reddit": ("社区帖子", "热门讨论"),
     "taobao": ("淘宝店铺", "百亿补贴"), "jd": ("京东店铺", "自营 · 秒杀"),
     "pinduoduo": ("拼多多", "百亿补贴 · 拼单"), "amazon": ("Amazon", "今日 deals"),
     "obsidian": ("城市散步手记", "笔记 · 双向链接"), "notion": ("季度复盘", "文档 · 数据库"),
     "perplexity": ("深度研究报告", "来源 · 引用"), "supabase": ("数据库", "表编辑器"),
     "airtable": ("项目台账", "表格视图"), "trello": ("训练计划看板", "待办 · 进行中 · 已完成"),
     "linear-dark": ("开发任务", "周期 · 优先级"), "atlassian": ("项目看板", "事项 · 冲刺"),
     "vercel": ("部署控制台", "生产 · 预览"), "workbuddy": ("任务工作台", "Working · Coding"),
     "fluent": ("日程安排", "日历 · 待办"), "ios": ("设置", "通用 · 通知"),
     "claymorphism": ("今日打卡", "习惯 · 连续天数"), "liquid-glass": ("音乐", "专辑 · 播放"),
     "gemini": ("有什么可以帮你", "对话 · 创作"), "copilot": ("有什么可以帮你", "对话 · 搜索"),
     "doubao": ("有什么可以帮你", "对话 · 创作"), "grok": ("有什么可以帮你", "对话 · 搜索"),
     "chatgpt": ("有什么可以帮你", "对话"), "deepseek": ("代码答疑", "深度思考"),
     "kimi": ("长文档问答", "文件 · 引用"), "qwen": ("有什么可以帮你", "对话 · 联网"),
     "wechat": ("羊毛团群聊", "群聊"), "telegram": ("频道消息", "群组"),
     "discord": ("社区频道", "文字频道"), "slack": ("团队频道", "消息 · 文件"),
     "feishu": ("团队消息", "文档 · 日历"), "wecom": ("企业消息", "客户群"),
     "dingtalk": ("工作通知", "审批 · 日程"), "terminal": ("系统状态", "命令 · 进程"),
     "arc": ("浏览器空间", "标签 · 收藏"), "glass": ("冬日陶艺课", "6 周 · 小班 8 人"),
    }
    SLUG_TITLES = {"search-perplexity": ("搜索结果", "来源 · 引用"),
                   "app-muse": ("对话助手", "工作区 · 文件"),
                   "landing-gemini": ("Gemini", "对话 · 创作 · 编程"),
                   "landing-lovable": ("一句话建站", "描述 · 生成 · 发布"),
                   "landing-liquid-glass": ("城市夜跑 10K", "滨江线 · 夜跑"),
                   "portfolio-swiss": ("作品集", "品牌 · 编辑设计"),
                   "portfolio-bauhaus": ("作品集", "海报 · 品牌 · 空间")}
    if slug in SLUG_TITLES:
        data = SLUG_TITLES[slug] + data[2:]
    elif style in TITLES and scene in ("chat", "collab", "feed", "editor", "music",
                                       "game", "search", "docs", "report", "admin",
                                       "dashboard", "workbench", "app", "website"):
        data = (TITLES[style][0], TITLES[style][1]) + data[2:]
    pct = 62 + int(hashlib.md5((slug + "pct").encode()).hexdigest(), 16) % 34
    ctx = {"slug": slug, "scene": scene, "style": style, "data": data,
           "pool": pool, "pool_idx": pool_idx, "is_chat": pool is CHAT,
           "items_claimed": 0, "sig_used": False,
           "pct": pct, "family": grammar["archetype"], "regions": regions}
    body = grammar_body(ctx)
    root_vars = (
        f":root{{--bg:{bg_raw};--surface:{surface_raw};"
        f"--surface-solid:{surface_solid};--line:{line};--text:{text_hex};"
        f"--muted:{muted_hex};--on-bg:{on_bg};--accent:{accent_hex};"
        f"--muted-on-bg:{muted_on_bg};--accent-on-bg:{accent_on_bg};"
        f"--bg-overlay:{bg_overlay};"
        f"--accent-ink:{accent_ink};--accent-text:{accent_text};"
        f"--radius:{radius};--shadow:{shadow};--font:{font_stack(style)};"
        f"--dur:{dur}ms;--ease:{ease};--lift:{lift}px}}")
    sig_list = "；".join(info["signature_components"][:3])
    donts = "；".join(info["donts"][:4])
    comment_body = (
        f"case {slug}: scene={scene} style={style} archetype={grammar['archetype']} regions={regions} forbidden={grammar['forbidden']}\n"
        f"tokens from styles/{style}.yaml; typography: "
        f"{info['typography'].get('font', '')} / "
        f"{info['typography'].get('chinese', '')} (system stack, no "
        f"external fonts so the case stays self-contained)\n"
        f"motion: {info['motion'].get('signature', '')}\n"
        f"signature components: {sig_list}\n"
        f"icon system: {info['icon_system'][:160]}\n"
        f"donts: {donts}\n"
        f"contrast adjustments (>=4.5 vs bg {bg_base} and surface "
        f"{surface_solid}): {'; '.join(adjustments) or 'none needed'}; "
        f"text {text_hex} {contrast(text_hex, bg_base):.2f}/"
        f"{contrast(text_hex, surface_solid):.2f}, muted {muted_hex} "
        f"{contrast(muted_hex, bg_base):.2f}/"
        f"{contrast(muted_hex, surface_solid):.2f}"
    ).replace("--", "-")
    comment_body = re.sub(r"[\U0001f000-\U0001faff\u2600-\u27bf]", "", comment_body)
    comment = f"<!-- {comment_body} -->"
    title = f"{SCENE_LABEL[scene]} · {info['label']} | ymt-ui-style-system"
    page = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
{comment}
<style>{root_vars}{BASE_CSS}{FAMILY_CSS}{GRAMMAR_CSS}{STYLE_CSS.get(style, '')}</style>
</head>
<body data-style="{style}" data-scene="{scene}">
{body}
<script>{JS}</script>
</body>
</html>
"""
    return page, {"slug": slug, "scene": scene, "style": style,
                  "family": grammar["archetype"], "label": info["label"],
                  "data_title": data[0], "adjustments": adjustments,
                  "bytes": len(page.encode("utf-8"))}


FLAGSHIP_META = [
    ("workbench-linear", "workbench", "linear-dark", "Linear 暗色",
     "内容队列、⌘K 命令框、清单", "sidebar"),
    ("website-glass", "website", "glass", "玻璃拟态风",
     "福利价格、中转站对比、订阅表单", "poster"),
    ("app-muse", "app", "muse", "Muse 风格",
     "对话、福利卡、底部五标签", "mobile"),
    ("dashboard-stripe", "dashboard", "stripe", "Stripe 商务风",
     "收入趋势、明细筛选、CSV 导出", "sidebar"),
    ("report-notion", "report", "notion", "Notion 文档风",
     "目录、数据库、待办、斜杠菜单", "document"),
    ("landing-brutalist", "landing", "brutalist", "粗野主义风",
     "议程、票价、报名表单", "poster"),
]
FAMILY_LABEL = {"sidebar": "侧栏应用", "chat": "对话", "document": "文档",
                "poster": "海报落地页", "shop": "店铺", "mobile": "手机 App",
                "editor": "编辑器", "feed": "瀑布流", "terminal": "终端流",
                "newspaper": "报纸"}


def case_meta(slug):
    scene, style = split_slug(slug)
    grammar = grammar_of(style)
    info = read_style(style)
    data = data_for_grammar(slug, style, grammar["regions"])
    return (slug, scene, style, info["label"],
            f"{data[0]} · {grammar['flow'][:28]}", grammar["archetype"])


def build_index():
    metas = [case_meta(s) for s in FLAGSHIPS + NEW_CASES]
    scenes = []
    for m in metas:
        if m[1] not in scenes:
            scenes.append(m[1])
    styles = sorted({m[2] for m in metas})
    scene_chips = "".join(
        f'<button class="chip{" on" if i == 0 else ""}" data-scene-filter="'
        f'{s}">{"全部" if s == "all" else SCENE_LABEL.get(s, s)}</button>'
        for i, s in enumerate(["all"] + scenes))
    style_opts = "".join(f'<option value="{s}">{s}</option>' for s in styles)
    cards = ""
    for slug, scene, style, label, desc, family in metas:
        cards += f'''<article class="card" data-card data-scene="{scene}"
data-style="{style}" data-search="{slug} {esc(label)} {esc(desc)} {SCENE_LABEL.get(scene, scene)}">
<a class="shot" href="{slug}.html"><img src="{slug}.jpg" alt="{esc(label)}案例截图" loading="lazy"></a>
<div class="b"><span class="tag">{esc(style)}</span>
<span class="tag alt">{SCENE_LABEL.get(scene, scene)}</span>
<h2>{SCENE_LABEL.get(scene, scene)} · {esc(label)}</h2><p>{esc(desc)}</p></div>
<a class="open" href="{slug}.html">打开 →</a></article>
'''
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>案例库 · 110 个案例 · ymt-ui-style-system</title>
<style>
*{{box-sizing:border-box}}
body{{margin:0;font-family:-apple-system,"PingFang SC","Noto Sans CJK SC",sans-serif;background:#f5f5f7;color:#1d1d1f;line-height:1.6}}
header{{position:sticky;top:0;background:rgba(251,251,253,.85);backdrop-filter:blur(20px) saturate(1.8);border-bottom:1px solid #d2d2d7;padding:13px 20px;display:flex;align-items:center;gap:9px;z-index:5}}
.dot{{width:12px;height:12px;border-radius:50%}}.r{{background:#ff5f57}}.y{{background:#febc2e}}.g{{background:#28c840}}
header b{{font-size:16.5px}}header span{{color:#515154;font-size:14px}}
main{{max-width:1180px;margin:0 auto;padding:52px 20px 80px}}
h1{{font-size:40px;margin:0 0 8px;letter-spacing:-.02em}}
.sub{{color:#515154;font-size:16.5px;margin:0 0 26px}}
.tools{{display:flex;gap:12px;flex-wrap:wrap;align-items:center;margin-bottom:14px}}
.search{{display:flex;align-items:center;gap:8px;background:#fff;border:1px solid #d2d2d7;border-radius:999px;padding:0 16px;min-height:48px;flex:1 1 240px;max-width:440px;color:#515154}}
.search input{{border:none;background:transparent;font:inherit;width:100%;outline:none;min-height:46px;color:#1d1d1f}}
select{{min-height:48px;border-radius:999px;border:1px solid #d2d2d7;background:#fff;padding:0 16px;font:inherit;color:#1d1d1f}}
.chips{{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:8px}}
.chip{{min-height:44px;padding:8px 16px;border-radius:999px;border:1px solid #d2d2d7;background:#fff;font:inherit;font-weight:600;cursor:pointer;color:#1d1d1f}}
.chip.on{{background:#0071e3;border-color:#0071e3;color:#fff}}
.count{{color:#515154;margin:6px 0 0;font-size:14.5px}}
.grid{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px;margin-top:24px}}
.card{{background:#fff;border-radius:18px;overflow:hidden;box-shadow:0 4px 24px rgba(0,0,0,.08);display:flex;flex-direction:column}}
.card img{{width:100%;height:230px;object-fit:cover;object-position:top left;display:block}}
.card .b{{padding:18px 20px 8px}}
.card h2{{margin:0 0 5px;font-size:18.5px}}
.card p{{margin:0;color:#515154;font-size:14.5px}}
.tag{{display:inline-block;background:#e8f0fe;color:#0057d9;border-radius:999px;padding:3px 10px;font-size:12.5px;font-weight:600;margin:0 6px 10px 0}}
.tag.alt{{background:#f0f0f2;color:#3a3a3c}}
.open{{margin-top:auto;padding:8px 18px 16px;color:#0066cc;text-decoration:none;font-weight:600;min-height:48px;display:flex;align-items:center}}
.note{{margin-top:34px;background:#fff;border-radius:18px;padding:20px;line-height:1.75}}
.empty{{display:none;background:#fff;border-radius:18px;padding:34px;text-align:center;color:#515154;margin-top:24px}}
:focus-visible{{outline:3px solid #0071e3;outline-offset:2px}}
nav.bottom{{display:none}}
@media(max-width:900px){{.grid{{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
@media(max-width:600px){{.grid{{grid-template-columns:minmax(0,1fr)}}h1{{font-size:29px}}
main{{padding:34px 16px 116px}}
nav.bottom{{position:fixed;left:12px;right:12px;bottom:12px;background:rgba(255,255,255,.92);backdrop-filter:blur(20px);border-radius:22px;box-shadow:0 8px 32px rgba(0,0,0,.16);display:flex;z-index:5;padding:4px}}
nav.bottom a{{flex:1;min-height:56px;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#1d1d1f;text-decoration:none;font-size:12px;gap:2px;border-radius:18px}}
nav.bottom svg{{width:22px;height:22px}}}}
@media (prefers-reduced-motion:reduce){{*{{transition:none!important}}}}
</style>
</head>
<body>
<header><span class="dot r"></span><span class="dot y"></span><span class="dot g"></span><b>案例库</b><span>ymt-ui-style-system · 110 个案例</span></header>
<main>
<h1>110 个案例，85 种风格</h1>
<p class="sub">工作台、店铺、看板、对话、文档、落地页、手机 App——每个都是能打开用的成品，示例数据。</p>
<div class="tools">
<label class="search"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg>
<input type="search" id="q" placeholder="搜索场景、风格、内容" aria-label="搜索案例"></label>
<select id="styleSel" aria-label="按风格筛选"><option value="all">全部风格</option>{style_opts}</select>
</div>
<div class="chips" id="sceneChips">{scene_chips}</div>
<p class="count" id="count">110 个案例</p>
<div class="grid" id="grid">
{cards}</div>
<div class="empty" id="empty">没有符合的案例，换个词试试。</div>
<div class="note">用法：「用 <b>linear-dark</b> 风格做工作台，内容是……」风格名见卡片标签。</div>
</main>
<nav class="bottom" aria-label="底部导航">
<a href="#grid"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="3" y="3" width="7" height="7" rx="2"/><rect x="14" y="3" width="7" height="7" rx="2"/><rect x="3" y="14" width="7" height="7" rx="2"/><rect x="14" y="14" width="7" height="7" rx="2"/></svg>案例</a>
<a href="workbench-linear.html"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h10"/></svg>工作台</a>
<a href="app-muse.html"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="7" y="2" width="10" height="20" rx="3"/><path d="M11 18h2"/></svg>App</a>
<a href="dashboard-stripe.html"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M4 20V10M10 20V4M16 20v-8M22 20H2"/></svg>看板</a>
<a href="../.."><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" aria-hidden="true"><path d="M3 11l9-8 9 8v10H3z"/></svg>仓库</a>
</nav>
<script>
let scene='all';
const q=document.getElementById('q'),sel=document.getElementById('styleSel');
const cards=[...document.querySelectorAll('[data-card]')];
const count=document.getElementById('count'),empty=document.getElementById('empty');
function apply(){{const text=q.value.trim().toLowerCase();let shown=0;
cards.forEach(c=>{{const hit=(scene==='all'||c.dataset.scene===scene)
&&(sel.value==='all'||c.dataset.style===sel.value)
&&(!text||c.dataset.search.toLowerCase().includes(text));
c.style.display=hit?'':'none';if(hit)shown++}});
count.textContent=shown+' 个案例';empty.style.display=shown?'none':'block'}}
document.getElementById('sceneChips').addEventListener('click',e=>{{
const btn=e.target.closest('[data-scene-filter]');if(!btn)return;
scene=btn.dataset.sceneFilter;
document.querySelectorAll('[data-scene-filter]').forEach(b=>
b.classList.toggle('on',b===btn));apply()}});
q.addEventListener('input',apply);sel.addEventListener('change',apply);
</script>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--only", default="", help="comma-separated slugs")
    ap.add_argument("--no-index", action="store_true")
    args = ap.parse_args()
    only = [s for s in args.only.split(",") if s]
    targets = only or FLAGSHIPS + NEW_CASES
    unknown = [s for s in targets if s not in FLAGSHIPS + NEW_CASES]
    if unknown:
        print(f"unknown case slug: {unknown}")
        return 2
    CASES_DIR.mkdir(parents=True, exist_ok=True)
    families = {}
    sizes = []
    for slug in targets:
        page, meta = render_case(slug)
        (CASES_DIR / f"{slug}.html").write_text(page, encoding="utf-8")
        families[meta["family"]] = families.get(meta["family"], 0) + 1
        sizes.append(meta["bytes"])
        adj = "; ".join(meta["adjustments"]) or "contrast ok as-is"
        print(f"{slug}: {meta['bytes']} bytes family={meta['family']} {adj}")
    if not args.no_index:
        (CASES_DIR / "index.html").write_text(build_index(),
                                              encoding="utf-8")
        print("index.html: 110 cases")
    print(f"generated {len(targets)} cases; families={families}; "
          f"bytes min={min(sizes)} max={max(sizes)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
