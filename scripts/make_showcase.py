#!/usr/bin/env python3
"""Regenerate docs/showcase/*.jpg + showcase.json manifest.

Guardrails baked in (Yang caught all three on 2026-12-16):
- Screenshots are inset inside a card by SAFE_MARGIN; the card's small
  corner radius only ever cuts card background, never screenshot text.
- Scene labels match real source sizes: workbench/website use desktop
  1180 screenshots (landscape), App uses the phone 390 screenshot
  (portrait). No desktop image labelled as an app.
- Selector chrome (width slider, copy-prompt bar) is cropped out;
  only the case itself is shown.
The manifest records every panel's source, crop, geometry and radius
so scripts/check_showcase.py can verify all of the above in CI.
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "showcase"
BG = (250, 243, 227)
INK = (26, 22, 18)
MUTED = (110, 100, 88)
CARD = (255, 255, 255)
BORDER = (222, 210, 190)
RADIUS = 4           # card corner radius; must stay <= 4 (checker)
SAFE_MARGIN = 14     # screenshot inset inside card; must stay >= 12
CANVAS_W = 1800
PAD = 48

# Case region inside evidence screenshots (selector chrome cropped out).
DESKTOP_CROP = (20, 214, 1240, 945)   # 1220x731 landscape, metrics row complete
PHONE_CROP = (42, 170, 428, 772)      # 386x602 portrait, ends after icon row

FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"


def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)


def shot(style, width):
    # macos evidence screenshot is 1180x900 (older capture); its
    # test screenshot matches the common 1260x1000 geometry.
    name = "test-screenshot-light-1180.png" if style == "macos" \
        else f"screenshot-{width}.png"
    path = ROOT / "evidence" / style / name
    crop = DESKTOP_CROP if width == 1180 else PHONE_CROP
    return path, crop, Image.open(path).convert("RGB").crop(crop)


def panel(canvas, draw, x, y, w, style, width, label, scene=None):
    """Paste screenshot inset in a card; return (panel_h, manifest entry)."""
    path, crop, img = shot(style, width)
    inner_w = w - 2 * SAFE_MARGIN
    inner_h = round(inner_w * img.height / img.width)
    h = inner_h + 2 * SAFE_MARGIN
    draw.rounded_rectangle([x, y, x + w, y + h], RADIUS,
                           fill=CARD, outline=BORDER, width=2)
    canvas.paste(img.resize((inner_w, inner_h), Image.LANCZOS),
                 (x + SAFE_MARGIN, y + SAFE_MARGIN))
    entry = {
        "label": label, "scene": scene, "style": style,
        "source": str(path.relative_to(ROOT)), "source_width": width,
        "crop": list(crop),
        "panel": [x, y, w, h],
        "screenshot_box": [x + SAFE_MARGIN, y + SAFE_MARGIN, inner_w, inner_h],
        "radius": RADIUS, "safe_margin": SAFE_MARGIN,
    }
    return h, entry


def header(draw, title, subtitle):
    draw.text((PAD, 36), title, font=font(54, True), fill=INK)
    draw.text((PAD, 104), subtitle, font=font(30), fill=MUTED)
    return 168


def save(canvas, name, panels):
    OUT.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT / name, quality=88)
    return {"file": f"docs/showcase/{name}",
            "canvas": [canvas.width, canvas.height], "panels": panels}


def same_product():
    styles = [("macos", "macOS 风格"), ("linear-dark", "Linear 暗色"),
              ("retro-newspaper", "复古报纸风"), ("terminal", "终端黑客风"),
              ("brutalist", "粗野主义风"), ("chatgpt", "GPT 风格")]
    col_w = (CANVAS_W - 2 * PAD - 2 * 28) // 3
    probe_h = round((col_w - 2 * SAFE_MARGIN) * 731 / 1220) + 2 * SAFE_MARGIN
    row_h = probe_h + 58
    canvas = Image.new("RGB", (CANVAS_W, 168 + 2 * row_h + 24), BG)
    draw = ImageDraw.Draw(canvas)
    y0 = header(draw, "同一个产品，6 种完全不同的样子",
                "同一份内容，换风格就是换一张脸——不是换个颜色")
    panels = []
    for i, (style, label) in enumerate(styles):
        x = PAD + (i % 3) * (col_w + 28)
        y = y0 + (i // 3) * row_h
        h, entry = panel(canvas, draw, x, y, col_w, style, 1180, label)
        draw.text((x + 2, y + h + 10), label, font=font(32, True), fill=INK)
        panels.append(entry)
    return save(canvas, "same-product-6-styles.jpg", panels)


def three_scenes():
    # Desktop panels wide+landscape, App panel narrow+portrait, bottoms aligned.
    desk_w, app_w = 600, 372
    desk_h = round((desk_w - 2 * SAFE_MARGIN) * 731 / 1220) + 2 * SAFE_MARGIN
    app_h = round((app_w - 2 * SAFE_MARGIN) * 602 / 386) + 2 * SAFE_MARGIN
    top = 168
    bottom = top + app_h
    canvas = Image.new("RGB", (CANVAS_W, bottom + 118), BG)
    draw = ImageDraw.Draw(canvas)
    header(draw, "工作台、网站、App，一个技能全包",
           "做什么产品都行，选风格就行，做出来就专业")
    specs = [
        ("linear-dark", 1180, "工作台", "每天盯着用的后台 · 桌面 1180", "workbench", PAD, desk_w),
        ("glass", 1180, "网站", "首页 / 落地页 · 桌面 1180", "website", PAD + desk_w + 36, desk_w),
        ("muse", 390, "App", "手机上的对话界面 · 手机 390", "app", CANVAS_W - PAD - app_w, app_w),
    ]
    panels = []
    for style, width, label, sub, scene, x, w in specs:
        h = desk_h if width == 1180 else app_h
        y = bottom - h
        _, entry = panel(canvas, draw, x, y, w, style, width, label, scene)
        draw.text((x + 2, bottom + 12), label, font=font(36, True), fill=INK)
        draw.text((x + 2, bottom + 58), sub, font=font(26), fill=MUTED)
        panels.append(entry)
    return save(canvas, "three-scenes.jpg", panels)


def distill():
    left_w, right_w = 760, 820
    right_h = round((right_w - 2 * SAFE_MARGIN) * 731 / 1220) + 2 * SAFE_MARGIN
    top = 168
    canvas = Image.new("RGB", (CANVAS_W, top + right_h + 84), BG)
    draw = ImageDraw.Draw(canvas)
    header(draw, "看到好设计？截图给我，蒸馏成你的",
           "左边是普通 AI 的廉价脸，右边是蒸馏入库后一句话做出来的")
    # Left: generic AI face, drawn inset in a card like every panel.
    x, y = PAD, top
    draw.rounded_rectangle([x, y, x + left_w, y + right_h], RADIUS,
                           fill=CARD, outline=BORDER, width=2)
    ix, iy = x + SAFE_MARGIN, y + SAFE_MARGIN
    iw, ih = left_w - 2 * SAFE_MARGIN, right_h - 2 * SAFE_MARGIN
    for row in range(ih):  # blue-purple gradient, the AI face
        t = row / ih
        draw.line([(ix, iy + row), (ix + iw, iy + row)],
                  fill=(int(80 + 60 * t), int(90 - 20 * t), 235))
    draw.rounded_rectangle([ix + 70, iy + 60, ix + iw - 70, iy + 190], RADIUS,
                           fill=(255, 255, 255))
    draw.text((ix + 105, iy + 88), "Welcome to Our Platform",
              font=font(38, True), fill=(50, 50, 80))
    draw.text((ix + 105, iy + 140), "Empower your workflow with AI",
              font=font(28), fill=(120, 120, 150))
    for i in range(3):
        cx = ix + 70 + i * ((iw - 140) // 3)
        draw.rounded_rectangle([cx, iy + 230, cx + (iw - 180) // 3, iy + ih - 50],
                               RADIUS, fill=(255, 255, 255))
        r = 42
        ccx, ccy = cx + (iw - 180) // 6, iy + 230 + (ih - 280) // 2
        draw.ellipse([ccx - r, ccy - r, ccx + r, ccy + r], fill=(170, 160, 250))
    left_entry = {"label": "蒸馏前：AI 脸", "scene": "before", "style": None,
                  "source": None, "source_width": None, "crop": None,
                  "panel": [x, y, left_w, right_h],
                  "screenshot_box": [ix, iy, iw, ih],
                  "radius": RADIUS, "safe_margin": SAFE_MARGIN}
    # Arrow + label between panels.
    ax = x + left_w + 18
    ay = top + right_h // 2
    draw.text((ax, ay - 62), "蒸馏", font=font(40, True), fill=INK)
    draw.line([(ax, ay), (ax + 92, ay)], fill=INK, width=8)
    draw.polygon([(ax + 92, ay - 16), (ax + 122, ay), (ax + 92, ay + 16)], fill=INK)
    rx = CANVAS_W - PAD - right_w
    _, right_entry = panel(canvas, draw, rx, top, right_w,
                           "chatgpt", 1180, "蒸馏后：GPT 风格入库", "after")
    draw.text((x + 2, top + right_h + 14), "蒸馏前：AI 脸",
              font=font(34, True), fill=(170, 60, 40))
    draw.text((rx + 2, top + right_h + 14), "蒸馏后：GPT 风格入库",
              font=font(34, True), fill=(30, 130, 70))
    return save(canvas, "distill-before-after.jpg", [left_entry, right_entry])


def main():
    manifest = {"generated_by": "scripts/make_showcase.py",
                "images": [same_product(), three_scenes(), distill()]}
    (OUT / "showcase.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    for img in manifest["images"]:
        print(img["file"], img["canvas"], len(img["panels"]), "panels")


if __name__ == "__main__":
    main()
