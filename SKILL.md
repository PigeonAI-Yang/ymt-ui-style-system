---
name: ymt-ui-style-system
description: 给任意内容套上85种现成UI风格做页面（macOS、Linear、Notion、Stripe、报纸、终端等），落地页/工作台/看板/文档/报告/长文/手机页面都能做。用户说做页面、换风格、美化界面、选UI风格、页面太丑/太像AI做的时使用。每种风格有自己的排版、零件、字体、质感、图标和动效，做完自动检查，不过关不许交。
---

# YMT Infinite UI Style System

## What a style is (read this first)

- A style is **not** colours, radius and shadow on a shared skeleton. A style is a signature layer: its own layout structure, signature components, actually-loaded typography, material implementation, SVG icon system, and signature motion — recognisable with its name hidden, against the original style it imitates.
- A 2026-12-14 audit proved why this rule exists: 25 cases built from thin definitions (8 colour tokens each) became one layout recoloured 25 times — same titlebar/sidebar/hero/stats/chapters/bars/phase-cards/checklist, one component set, two fonts actually loaded while the rest were named but never loaded, one icon set drawn five ways, materials approximated with gradient+shadow+blur, one fade-in renamed 25 times. Faithfully following a thin definition produces simplified cases. The definition file must therefore carry the signature layer, so following the file means following the original.
- Never simplify complete content the user did not ask to simplify. Never ship a simplified sample preview when the user asked to see the full effect. The selector card preview must use the same tokens and signature layer as the full case it opens.

## Separate content from style — without flattening style

- Content model = semantic sections only (title, stats, chapters, checklist, buttons, charts), no colours/fonts/layout in it. Changing style never changes content; changing content never edits a style file.
- Separation does **not** mean every style gets the same DOM. Each style file's `signature_layout` decides how the same content is structured: a newspaper gets masthead + multi-column + drop cap, a terminal gets command stream, wabi-sabi gets single-column slow reading with large whitespace, art deco gets a symmetry axis. If two styles would produce identical structure differing only in CSS variables, at least one is wrong.
- Components likewise: each style must include at least one signature component that really works (Material FAB + ripple, Linear command palette, Notion blocks/slash menu, Fluent reveal light, terminal typing stream + blinking cursor, Stripe slanted gradient + real chart, newspaper masthead, pixel block bars, hand-drawn sticky notes). Rounded bars + pills + checkbox-and-progress in every style is a failed set.

## Choose a style

- Read `styles/registry.yaml` first; registry order and style ids are stable, do not rename or reorder existing styles.
- Match style to purpose (daily workbench vs report vs cover), recommend durable low-noise for daily use, loud styles only for covers/one-offs. Fall back to `macos` when none is named. Ask only when two fit equally, showing names only.

## The signature layer (every style, every case)

Each `styles/<name>.yaml` must define, concretely and executably — no empty fields, no vague words like "premium/clean" alone:

1. `original_reference` — the original style's signature features checklist (what makes it recognisable: e.g. neumorphism = same-colour surface + dual soft shadows; liquid glass = bright refractive floating capsules + dark text).
2. `signature_layout` — desktop/tablet/mobile structure in this style's own terms, including its own navigation shape. Mobile must express the style (its navigation shape, card shape, type, colour, motion), never collapse into a generic stacked list or generic pill nav.
3. `signature_components` — at least one, preferably three, signature components with real interaction and states (normal/hover/pressed/selected/disabled/empty/error). No dead buttons, no checklist that cannot be ticked, no button that is only text.
4. `typography` — display/body/mono fonts **with loading method** (Google Fonts link, system stack, or self-hosted) and a distinguishable Chinese counterpart. Writing a font-family name without loading it is a simplification failure: Roboto/Segoe UI/Futura/Comic Sans/Georgia named-but-not-loaded, and all-Chinese-falling-back-to-one-font, were audit findings. Pixel style needs a pixel font; hand-drawn needs a handwriting font (incl. Chinese handwriting); newspaper/deco/wabi need real serif loading.
5. `material` — how the material is implemented, not approximated: glass needs orbs/scene behind to refract; liquid glass needs refractive edges/highlights distinct from glassmorphism's deep frost; skeuomorphism needs leather/wood/metal texture + stitching; hand-drawn needs jittered strokes; clay needs inner-highlight volume; neumorphism needs same-colour dual shadows. Gradient+shadow+blur alone is not a material.
6. `icon_system` — this style's own SVG icon language (grid, stroke/fill, treatment; 图标线宽随尺寸自适应分档（2026-12-15 Muse右上角电话/礼物教训：28px盒内字形仅18px+线宽2.2有效2.57px、线宽/字形比0.14，小尺寸显粗）：自适应不只是缩放尺寸——渲染尺寸越小，线宽档位越细，且字形要占满网格（约19-20/24单位），禁止小字形配粗线、禁止靠缩放凑小图标。量测与定义必须写清每档：渲染px→24网格线宽→有效线宽（线宽/网格×渲染）→线宽/字形比及上限（Muse样本比0.07-0.086，上限0.09；分档≥24px:1.5、≤22px:1.35、预览≤21px:1.3）。`numericChecks` 必须含 `icon-stroke-ratio` 断言（实测渲染宽/字形bbox/有效线宽/比例上限，muse起新风格强制，老风格grandfather），checker校验 measurement/icon_system 写明线宽分档+比例上限。**文字密度对着样本量（2026-12-17 杨批评，蒸馏必量）**：原版首屏可见字数（桌面/手机样本各量，注明样本尺寸与首屏高度口径）、标签/按钮长度（最长与典型）、说明行数（解释功能的文字有几行——原版通常为零）、图标:文字比（首屏图标数与带字控件数）、留白占比（1−文字行盒面积/首屏面积），全部写进 `reference_evidence.measurement`；量不到的标推定。蒸馏出的 `text_restraint` 预算必须由这组量测推出，不许套通用预算；案例首屏比原版密一档、或出现原版没有的元解释文字，reference/signature_check 失败。) : SF-Symbols-like coloured tiles for macOS, Fluent icons, Material Symbols, Bauhaus geometry, pixel blocks, terminal command symbols. **Forbidden:** text/glyph/emoji as icons; one symbol set redrawn with different stroke widths passed off as 25 icon systems; **brand styles: send/plus/mic/voice/search/new-chat icons must be distilled per brand (线宽/端点/描边或填充/特征形状 in `icon_system`, `send_icon_path` recorded) — checker fails identical send-icon path vs other brand styles (colour-only difference = same shape = fail), tests assert `icon-distinct` path hash differs from the other brands; `send_control` signature required (shape/diameter/empty-typed-generating three states/line width/arrow-button ratio/timing) — fingerprint comparison ignoring colours, colour-only difference = same mould = fail; do NOT invent different arrow directions (all three originals use up-arrow; distil line width/proportion/shape/three states, never fake a paper plane); tests assert `send-states` empty/typed/generating;** macOS traffic lights or rainbow sidebar icons in non-macOS styles.
7. `motion.signature` — this style's own motion (ripple, glitch, typing, spring morph, hard cut, slow fade…). Reusing one fade-in renamed per style is forbidden. Follow motion tokens exactly (no hover lift if defined 0, no count-up if off) and always respect `prefers-reduced-motion`, with content fully visible without JS/animation. **动画交互护栏（2026-12-15，全部29种强制）**: 查长得对还要查动得对、点得对。`tests/styles/<id>.json` 必填 `motionChecks`≥2（签名动画+状态切换，真触发+rAF逐帧采样量实测时长/曲线/过冲/中间位置，阈值先量后定且每条写 `source` 样本量测或推定）、`interactionMatrix`≥3控件（声明状态逐个真操作，hover/active/focus-visible/selected等无可测差异=声明未实现=fail）、`perfBudget`（长帧/最长帧/帧率，放宽写理由）、回归基线 `evidence/<id>/regression/baseline.json`（截图哈希+动画数值，变化>阈值须人工确认记录，基线只能 `--update-baseline` 显式更新）。证据 `motion-samples.json`/`interaction-matrix.json` checker强制；故意弄坏验证（transition改0s/删hover/改曲线）是护栏验收的一部分。29种已全部推广、grandfather已清空、全部强制。
8. `tokens` — every visible token from this style only: surface, border, radius, shadow, section number, sidebar icon, chart palette, phase card, pill, code block, callout, checklist box, button, window chrome, background decoration, `accent_ink` (contrast-checked text on accent). Never reuse a light style's card token on a dark/saturated style; never white text on a near-white card; shared blue-purple gradients across styles are a failure.
9. `donts` — hard constraints, not flavour: a no-gradient style gets no gradient anywhere (headline, badges, phase cards included); a no-cards style gets ruled sections; a don't-fill-the-page style (wabi-sabi) must not become a dense dashboard.
10. `acceptance` — including the name-hidden test (below).
11. `reference_source` — **查证来源必填（新风格强制）**: before defining a style that imitates a real product/brand, research that product's *current* interface (official help/docs, dated screenshots/reviews) and record source + check date (e.g. `2026-12 查证: <url/出处>, 界面结构…`). Memory/impression of an old version is a reference-state failure. 扩展新品牌风（如 WorkBuddy）第一步就是查它最新界面，不是凭印象画。
12. `text_restraint` — **文字克制必填（全部29种强制，2026-12-17 杨批评）**: 原版文字极克制，靠图标、交互和习惯传意，不到处写字解释功能用法；我们的设计文字堆满、认知负担重，说明蒸馏没学到原版的文字密度。每种风格按原版性格写差异化预算（terminal 可密、wabi-sabi 极疏、retro-newspaper/notion/claude 正文属内容、brutalist 大字少字），字段含：性格档、首屏字数预算（桌面1180/手机390）、标签/按钮/卡片描述上限、说明段上限、图标代替文字、留白下限。checker 强制字段关键词，`tests/run.mjs` 的 `text-restraint-1180/390` 按本字段预算量案例首屏，超预算即失败。详见下节「文字克制/高级感」。
13. `design_tokens` — **设计语言数值必填且分档（新风格强制）**: quantifiable numbers, not atmosphere words, written as `design_tokens: {desktop: "...", mobile: "..."}` — 两套数值，**禁止桌面数值直接缩放/硬塞手机** (2026-12-15 杨手机实测: 桌面输入框+44px黑圆发送钮塞进390 = 输入框巨大、发送钮大黑圈无箭头). 每档必填: 字号层级/字重/行高, 图标尺寸与图标-文字比例+间距, 间距系统, 圆角/边框, 图标线宽/填充, 颜色层级, hover/selected 态, 阅读列宽/段距; 对话类风格另必填 输入框高/圆角、发送钮视觉直径+命中区+箭头图标尺寸. Mobile hard ranges (checker-enforced): 正文 15–16px, 大标题 ≤28px, 行高 ≥1.6, 边距 14–20px, 输入框高 48–72px, 图标按钮**视觉直径 ≤40px 但命中区 ≥44px** (视觉小圆+透明命中区, 不许把命中区画成实心大圆), 发送钮必须有可见箭头 SVG. `tests/styles/<id>.json` `numericChecks` must include kinds `send-diameter`, `composer-height`, `mobile-body-font`, `arrow-icon` measured at 390 (plus desktop checks). Checker enforces all for new styles; original 25 grandfathered, must not be retro-broken.


## Layout grammar (2026-12-21 Yang — mandatory, all 85 styles)

Yang caught cases sharing one skeleton: ChatGPT and WorkBuddy both got
KPI four-cards + search + a save button, because the case generator had
10 layout families and stuffed the same content blocks into every style.
Numeric fidelity did not stop it; the layout grammar was never distilled.

- Every `styles/<id>.yaml` carries `layout_grammar`: archetype, ordered
  `regions` (the product's own information architecture), primary flow,
  signature blocks, `forbidden_blocks` (generic blocks this product
  never has — chat/task styles forbid `kpi-row` and `save-button`),
  and `alt_regions` for a second case. Source of truth for generation:
  `scripts/grammar-*.json`, mirrored into the YAML; drift fails CI.
- Cases are assembled from the style's region sequence
  (`scripts/build_cases.py` grammar renderer), never from a shared
  family template. A block appears only if the grammar calls for it.
  ChatGPT = icon rail + thread sidebar + model bar + plain chat stream
  (user grey bubble right, assistant no bubble) + composer, no KPI
  cards, no save button. WorkBuddy = workspace rail + Working/Coding
  mode switch + task queue + file list + permission bar + composer.
- Guardrail `scripts/check_layout_grammar.py` (in CI, with
  `--self-test` deliberate-break verification): 85 grammars present and
  in sync, no identical region sequences, pairwise grammar Jaccard
  <= 0.65, every case's `data-region` DOM skeleton matches its grammar
  (alt for second case), forbidden blocks absent, pairwise case
  skeleton LCS <= 0.75. Injecting KPI cards + save into ChatGPT or
  duplicating a skeleton must fail — and is tested every CI run.
- Distilling a new style now includes distilling its layout grammar
  from real samples: regions in order, what the primary flow is, and
  which generic blocks are forbidden. Colour/radius-only distillation
  without grammar is incomplete.
- **One coherent screen per case (2026-12-21 duplicate-rendering
  defect).** Grammar regions must not each re-render the same dataset:
  DeepSeek showed one conversation as a timeline list *and* a chat
  stream, WeChat stacked the message list above the chat page,
  ChatGPT's group chat read as two unrelated monologues with the
  wrong thread selected. Rules: each region claims its own dataset
  slice (second list/card/table region shows different content, the
  signature component renders once, detail panels show the selected
  item's fields — not the whole checklist again); a conversation
  list beside a chat stream is a desktop split column (mobile: chat
  screen only), never two screens stacked; the selected thread is
  the conversation shown; AI chat styles get 你/助手 conversations,
  messenger styles get named group conversations. The guardrail
  fails any substantial text block rendered by two content regions
  (chrome titles, list summaries and capped master-detail repeats
  exempt) and any un-split thread-list+chat, with deliberate-break
  self-tests in CI.


- **Generator root rules (2026-12-21 full 110-case audit: only 18
  clean).** (1) Scene decides the dataset, never region tokens — a
  search page must not inherit finance nav/KPIs from its rail, an
  admin page must not show a social feed. (2) The case title renders
  exactly once: sidebar brand is the product/workspace, chrome
  tokens (breadcrumb/tab/window/command) are differentiated, a
  second hero/poster/profile never re-renders title or subtitle as
  a giant heading. (3) Contrast is per ground: card text adjusts
  against the surface, page chrome against the page background
  (`--on-bg`) — adjusting one colour against both whitened Trello
  text on white cards; gradient backgrounds sit under texture
  layers, never replaced by them. (4) Chat composer is pinned:
  main column is flex, composer `margin-top:auto` + sticky bottom.
  (5) Generic tokens render product content (HF model rows, Canva
  templates, YouTube videos, shop waterfall prices, style-aware
  detail fields/nav/file trees), never the case's generic item
  list with like buttons. Guardrail: one `<h1>`, chat composer
  present + pinned, scene bans on generic blocks, deliberate-break
  self-tests in CI.

## Case copy rules (2026-12-18 Yang)

- Cases use real scenario content only: workbench = task queue, chat = conversation, document = body text, dashboard = numbers. No slogan hero, no invented motto repeated across styles (the old shared "先定规则，再出图" design-manual content in all 35 cases was rejected).
- No meta-explanation in case copy; labels are nouns, state shown by numbers/badges.
- Case library first: `docs/cases/` holds 110 real cases (at least one per style, organised by scene in `docs/cases/index.html`). Before building a page, find a same-scene case and compare layout, components and numbers against it, then swap in the user's content — do not guess a scene the library already demonstrates.
- Shared content model must itself be a real artefact (e.g. weekly ops review with data, queue, schedule, checklist), labelled 示例数据 when invented.

## 文字克制/高级感 (text restraint — mandatory, all 85 styles, 2026-12-17)

Yang's criticism, verbatim in substance: the originals are extremely
text-restrained — meaning is carried by icons, interaction and habit,
not by writing explanations of what everything does everywhere. Our
designs piled text everywhere, cognitive load was heavy, and that
proved distillation had not learned the original's text density.
Premium feel （高级感） is largely this restraint: fewer words, larger
whitespace, meaning you grasp without reading. Rules, no exceptions:

- **No meta-explanation.** Visible copy must be the content itself,
  never an explanation of the UI: no "点击查看详情/点击切换…", no
  "使用说明/功能介绍/操作指南", no "本页面展示了…/在这里你可以…",
  no "支持…功能", no hover/click instructions. If a control needs a
  sentence to explain it, the control (icon/label/affordance) is
  wrong — fix the control, delete the sentence. Honesty labels about
  data （示例数据/推广链接） are content, not meta-explanation.
- **Icons and habit over words.** Familiar actions （搜索/新建/发送/
  关闭/返回/更多） are icon-only or icon + ≤4字； navigation labels
  are nouns, not sentences; state is shown by position/colour/count,
  not narrated ("已选3项，点击…" → a badge `3`).
- **Budgets per style, in the definition.** Every
  `styles/<name>.yaml` carries `text_restraint` differentiated by the
  original's character — terminal may be dense (command stream is its
  content), wabi-sabi extremely sparse, retro-newspaper/notion/claude
  body text is content (chrome still terse), brutalist big type few
  words. Fields: 性格档， 首屏字数预算桌面1180/手机390,
  标签/按钮上限， 卡片描述上限， 说明段上限 （单段字数+首屏长块数）,
  图标代替文字， 留白下限桌面/手机. Copying one budget set to all
  85 styles is the recoloured-skeleton failure in text form.
- **First screen definition (measured):** from the case's top edge,
  desktop 800px tall / phone 700px tall; visible characters
  whitespace-excluded, partially-visible lines counted pro-rata;
  留白占比 = 1 − 文字行盒面积/首屏面积. 2026-12-17 measurement of
  all 29 selector cases (after the same-day text-reduction pass on the
  cases; before it desktop first screens ran ~520–590字）: desktop
  182–325字 (median 241), phone 76–152字 (median 120), zero blocks
  over 60字 in any first screen, visible leaf labels ≤12字 (mostly ≤6;
  aria-labels are accessibility text, not visible copy, not counted), desktop whitespace ≈86–93%, phone ≈77–90%. Budgets are
  tiered by character （极疏 280/135, 克制 320/175, 中密 370/165,
  密/正文 400/180 desktop/phone) with headroom over the measured
  tier — a ratchet against re-piling, not a target to fill.
  Dense/content tiers get higher ceilings because the original
  allows it, not because the current case needs it.
- **Guardrails.** `tests/run.mjs` `text-restraint-1180` /
  `text-restraint-390` measure the selector case first screen against
  that style's own `text_restraint` budget: visible chars, long
  explanation blocks, over-long labels, meta-explanation phrases,
  whitespace floor. Checker forces the `text_restraint` keywords in
  every definition and the two passing test ids in fresh test results
  (pre-2026-12-17 evidence follows the written transition rule in
  `scripts/check_state_machine.py` — old results warn, never silently
  pass as if measured). `scripts/check_text_restraint.py` applies the
  same idea to the 110 real cases in `docs/cases/` (per-scene budgets +
  meta-explanation blacklist), wired into `scripts/ci_check.py`.
- **Distillation must measure text density** (see 蒸馏 step 3):
  first-screen visible chars, label lengths, explanation lines,
  icon:text ratio and whitespace share of the *original* samples,
  recorded in `reference_evidence.measurement`. A distilled style
  whose chrome explains itself has failed reference even if colours
  and icons match.
- **Content is not chrome.** Long-form body the user asked for
  (report, article, chat replies, agenda) is content and is never
  cut to meet a chrome budget — restraint applies to UI copy,
  labels, descriptions and explanations around the content. Never
  simplify complete content in the name of restraint.

## Execution state machine (mandatory, no skipping)

Authoritative definition: [`execution-state-machine.yaml`](execution-state-machine.yaml); human summary: [`STATE_MACHINE.md`](STATE_MACHINE.md). Every render/repair runs as **one state-machine instance for one style** — never a batch. Each style file's `execution.states` gives that style's own input/output contract per state; generic output text that does not reference the style's own contract values fails as recoloured skeleton.

State flow, in order, each a hard gate:

`intake → brief → reference → layout → components → typography → material → icons → motion → render → contrast_audit → signature_check → deliver`, with `fix_loop` entered from any failed gate.

- **intake** — in: complete content (never pre-simplified) + one registry style + its definition file read in full. Out: intake record (style, content sections, count/hash, surface).
- **brief** — in: intake record + best_for + donts. Out: six-item design brief incl. tiers 1180/768/390 and how it will be checked.
- **reference** — in: `original_reference` + `reference_source`（查证来源/日期，新风格必填）+ `design_tokens`（数值必填）+ acceptance. Out: checklist mapping every original feature to a landing spot + neighbour confusion pairs. No dated source, or design_tokens without numbers = fail here.
- **layout** — in: `signature_layout`. Out: 1180/768/390 layout specs in this style's own structure + diff vs shared skeleton. Same DOM recoloured, generic mobile pill nav, or occluding dock = fail here.
- **components** — in: `signature_components` + `components`. Out: component inventory with states + proof ≥1 signature component really interacts. Dead/text-only buttons = fail.
- **typography** — in: display/body/mono/loading/chinese. Out: font-loading evidence + distinguishable Chinese evidence. Named-but-not-loaded fonts, all-Chinese-one-fallback = fail.
- **material** — in: `material` + background/surface/shadow tokens. Out: concrete implementation + where it is visible in render. Gradient+shadow+blur impersonating texture/refraction/jitter/volume = fail.
- **icons** — in: `icon_system`. Out: SVG icon inventory in this style's language. Text/emoji icons, one set with changed stroke width, macOS traffic lights outside macOS = fail.
- **motion** — in: `motion.signature` + motion tokens. Out: motion inventory + reduced-motion evidence. One fade-in renamed = fail.
- **render** — in: all previous outputs + tokens + donts. Out: screenshots at 1180/768/390 actually opened (mobile auto-tier proof), interaction exercise log, proof style-specific CSS classes actually apply. Code-inspection-only, sample-based batch claims, dead style blocks = fail.
- **contrast_audit** — in: screenshots + tokens. Out: scripted contrast report, zero groups <4.5:1 on actual composited background across tiers/schemes/previews/states. Eyeballing instead of script = fail. **Measure rendered pixels, never declared variables** (2026-12-21: Yang caught white-on-white in case images that token-math guardrails passed — inheritance, gradient ends, translucent surfaces over the light stop, placeholder default opacity, and wrong-ground tokens all escape variable checks). For the case library the gate is `node scripts/check_case_contrast.mjs` (110 cases x 1180/390, double-screenshot glyph-vs-actual-background per text node, `--self-test` must catch injected white-on-white; wired into CI). Generator rules that came out of it: surface-ground ink (`--text/--muted/--accent-text`) and page-bg ink (`--on-bg/--muted-on-bg/--accent-on-bg`) are separate tokens, never one colour judged against both; a translucent surface is composited over **every** background stop (hex and strong rgba washes), not the first; `::placeholder` is explicit muted at opacity 1; hover/selected states tint the current ground instead of swapping to the other ground; hard-coded brand button grounds use the contrast-adjusted `--accent`/`--accent-ink`; token adjustment targets 5.2:1, not the audit's 4.5 — a lone thin glyph (landing-y2k's em-dash like-count, muted at a theoretical 4.65) read 2.95 in CI's font environment while passing locally (2026-12-23), so token math carries margin for antialiasing thinning and font-fallback variance, and small count/label text is semibold, never a hairline glyph on a marginal colour.
- **signature_check** — in: reference checklist + acceptance + donts. Out: name-hidden verdict per original feature, neighbour-distinction verdict, donts audit. Numeric pass but unrecognisable/confusable, or any signature layer missing = fail.
- **fix_loop** — in: any fail evidence. Out: fix record (failed state, root cause, change, states rerun). Fix in the owning state, rerun it and all downstream states with new evidence; patching downstream only or skipping the failed state = fail.
- **deliver** — in: pass evidence records for every previous state. Out: delivery evidence package (intake, brief, reference checklist, three-tier layouts, components, font/material/icon/motion evidence, three screenshots, interaction log, zero-failing contrast report, name-hidden + neighbour verdicts, donts audit, fix records, unchecked items named plainly). **Missing one state = not done**, however good it looks.

Rules: no output evidence, no transition. Simplification is a failure verdict in its owning state, not a shortcut. A checker must reject missing evidence records, generic cross-style-identical outputs in layout/components/typography/material/icons/motion, and delivery without three screenshots + contrast report + name-hidden verdict.

### Mandatory checker gate (entry + delivery)

Calling this skill for any style render/repair means entering the state machine above — there is no other entry. Before claiming completion or delivering, the agent **must** run the checker script and get exit code 0:

```bash
# 1. At intake, generate the evidence package for the one style:
python3 scripts/check_state_machine.py --init <style> --out evidence/<style>/evidence.json
# 2. Fill every state with real evidence (screenshots saved as files,
#    contrast report, name-hidden verdict, fix records, unchecked items).
# 3. Before delivery, run the gate:
python3 scripts/check_state_machine.py --style <style> --evidence evidence/<style>/evidence.json
echo $?   # must be 0
```

- Non-zero exit = delivery forbidden, completion must not be claimed. Follow the script's output: return via `fix_loop` to the named owning state(s), rerun them and all downstream states with new evidence, then re-run the checker.
- The checker validates: 14 states present in order, each verdict pass, inputs/outputs non-empty and referencing this style's own `execution` contract values (generic/placeholder/copied text fails), evidence files exist, render screenshots at 1180/768/390 exist, interaction log present, `contrast_report.failing_groups == 0` with `min_ratio >= 4.5`, name-hidden + neighbour verdicts, donts audit, well-formed fix records, unchecked items named.
- **Frontend tests are part of the gate.** Before delivery, run the automated frontend test suite for this one style and record its result in the evidence package:

```bash
cd tests && npm install   # once; playwright-core + system Chromium
node run.mjs --style <style>   # exit 0 only if every case passes
```

  The suite (`tests/run.mjs`, per-style config `tests/styles/<style>.json`, see `tests/README.md`) covers the must-verify list by actually running the page: 1180/768/390 x light/dark screenshots with no overflow/truncation/occlusion, mobile auto-tier, complete content, signature elements, SVG icons, fonts really loaded, material applied, checklist/search/window-button/copy-to-clipboard interaction, hover + keyboard focus, phone touch targets width AND height both >=44px (height-only judgement let 36x44 targets pass — a known hole), spring/sliding-selection animation process sampled per animation frame (real click + rAF transform sampling; animation process is automatable and must never be listed as a waivable unchecked item or asserted by end state only), and scripted contrast audit >=4.5:1 on composited backgrounds. The checker requires `deliver.test_results` pointing at a `test-results.json` with `failed == 0`; a failing case names the state to return to via fix_loop. Never edit a test to match a broken page — only when the test itself is wrong, and say so. Unchecked items no longer pass by being named: every `unchecked_items` entry needs a matching recorded user waiver (`deliver.waivers[{item,waived_by,reason}]`), and only waivable items (real-device Safari/iOS/Android rendering, font subsets with no real equivalent, clipboard read-back forbidden by permission) may be waived. Everything else is verified by the agent running the tests — never by asking the user to check.
- **Standing waiver (Yang, 2026-12-14):** Yang said “OK OK，以后这种都是豁免掉了哈” and “这两项我豁免，macOS 过门”. Waivable items of the same kind — real-device Safari/iOS/Android rendering (incl. real-device frosted-glass/container-query behaviour the cloud browser cannot verify) and animation frame-by-frame screenshots beyond automated process sampling — are standing-waived (where an animation process can be sampled automatically, as with the macOS spring, sampling is must-verify and is not waived): record them automatically in `deliver.waivers[{item,waived_by:"Yang",reason,date}]` citing this standing waiver, without asking Yang again each time. This standing waiver covers **only** that waivable kind. Must-verify items the frontend tests can run (three tiers x light/dark, contrast, interaction, clipboard write, hover/focus, fonts really loaded, SVG icons, signature elements, no truncation/occlusion/overflow, complete content) are **never** waived by it: unchecked or failing must-verify items fail the gate and return via fix_loop.
- Honest boundary: the script is a hard gate **inside this skill's workflow**, enforced by the agent running it and reporting its exit code. It is not a system-level interceptor that physically blocks a tool call if the agent never runs it — which is exactly why running it, and quoting its result, is a mandatory step of every delivery under this skill, and a delivery report without the checker's PASS line is incomplete.

## Render a page

- Build with `artifact.create_web_static` (fixed page) or `create_web_fullstack` (saved state). Pass content as the user wrote it; name the style file in the brief rather than pasting it whole.
- Keep reference interactions (copy buttons with feedback, progress, checklist toggling with count) unless the style file redefines their form — form changes, function stays real. Checklist state is session-only unless saving was explicitly asked.
- Design brief before building, six things: who for, what for, content that must appear, style, width tiers, how it will be checked. Flow: explore → converge → land with real content, real interactions, real check.
- Picker/selector pages themselves: clean, macOS style, no explanatory-text piles; only style name, preview, actions; view/copy buttons in one design language at the card footer, never floating alone over imagery. Controls sit with existing buttons.
- No previous-version/revision commentary inside deliverables; no time-sensitive news/prices/model names as long-lived copy.

## Work one at a time, self-check, in order

- Work through styles **one at a time in registry order** (or the user-agreed repair order), self-checking each before starting the next. Never batch-claim a set from representative samples; never deliver 25 knowing one fails.
- For each style, actually open desktop 1180px, tablet 768px and mobile 390px and look — selector card, full page, phone tier. Mobile opening must auto-select the mobile tier; width switching must show all three tiers conveniently.
- Verify no style-specific CSS block is dead from a mistyped class name (the hand-drawn `.p-hand` vs `p-drawn` block that never matched is the cautionary case): confirm the signature rules actually apply in the rendered page, not only in source.
- Report honestly what was actually opened/checked and what was not (dark mode not screenshot, hover not verified, font blocked in check environment…). A builder audit pass is not user confirmation.

## Highest design standard (non-negotiable checks)

- **Name-hidden recognition:** hide the style name; it must still be recognisable as its original and not confusable with neighbours (glass vs liquid glass vs vaporwave; macOS vs Fluent vs liquid glass; clay vs neumorphism). Check against `original_reference`, not only numeric metrics.
- **Contrast ≥4.5:1** for body, muted, pill/badge, button and coloured-tile text, on the actual composited background (gradient position, orb reach, opacity chain, gradient text), all tiers, light+dark, previews and checklist done states. Prove it with a scripted audit reaching zero failing groups — screenshots alone missed 368 light / 550 dark failing groups on 2026-12-14, mostly mobile/dark rules hard-coding light surfaces over dark tokens and muted text on saturated tiles. Mobile/dark surfaces must come from style tokens, never a shared light default. Never fake muted with opacity over unknown background.
- **No occlusion:** navigation/dock/toolbar never floats over title or body text; it sits in flow or reserved space. Acceptance includes a no-occlusion look at mobile.
- **No truncation/wrapping mess/horizontal overflow** at any tier; top navigation in one clean row on mobile; touch targets ≥44px in both width and height; search icons must not overlap placeholder text; preview bottom rows must not clip.
- **Real interaction:** every button/checklist/tab/width switch responds; copy buttons really copy with feedback.
- **Full fidelity:** complete content, real icons/charts, signature layer present. If full fidelity is heavy, say so and let the user choose — never silently substitute a reduced sample.

## Table rules (all 85 styles, mandatory — 2026-12-16 lesson)

A colleague applied the GPT template to a 14-column table: at 768/390,
54 of 84 cells became one-character-per-line vertical text, rows ballooned
to 169–190px, and every check stayed green — squeezed columns overflow
*less*, so overflow/truncation checks cannot see it. Every style file
carries `table_rules`; checker enforces it for all 85 styles, no
grandfathering. Rules for any table in any style:

- **Column floors, never squeeze:** title column ≥180px, ordinary text
  column ≥96px, short-field column (status/platform/owner) ≥72px,
  number/date columns `nowrap`. Chinese text can break between any two
  characters, so a column without a floor collapses to padding + 1 char
  ≈34px. More columns never justify breaking the floor.
- **Scroll preserves width:** when total width exceeds the container, the
  wrapper scrolls horizontally (`overflow-x:auto`, table
  `width:max-content;min-width:100%`). Width outside the scroll area is
  not usable width; never compress columns to fit the container.
- **Hidden columns must be discoverable (Yang, 2026-12-16):** a
  horizontally scrolling table needs an always-visible scrollbar plus
  a scroll hint — later columns must never hide silently behind an
  invisible overlay scrollbar. Every column also has a max width
  (320px): beyond it, ellipsis, with the full text in a bubble on
  hover/click/focus (`title` + click bubble, keyboard focusable).
- **Tablet 768:** sidebar collapses to an icon rail (≤76px) to give the
  table room; many-column tables scroll with floors intact or hide
  secondary columns. Never force 14 columns into 768.
- **Phone 390 navigation:** the sidebar automatically becomes a top bar plus a bottom bar — sidebar hidden, top bar keeps this style's own navigation form, bottom tab bar (≤5 tabs, sticky at the bottom, content padded so nothing hides behind it) carries the main destinations. A phone layout that simply deletes the sidebar, or keeps a squeezed sidebar, fails. `mobile-top-bottom-bar` test enforces it for every style.
- **Phone 390:** tables become labelled cards — one card per row, field
  label from the header on every cell. Hide only `thead`; hiding the
  first data row with a `tr:first-child` rule is a known bug.
- **Markdown/document tables are not exempt:** rendered MD tables
  (selector MD 文档 tab, doc/report surfaces) get the same wrapper,
  column floors, scroll-preserves-width and phone labelled cards
  (`data-label` on every cell, hide only `thead`). A bare `<table>`
  with `width:100%` and no floors is the same failure in document form.
- **Guardrail cases (tests/run.mjs, every style):** `table-layout-1180/
  768/390` fail on vertical one-char-per-line text (≤2 chars/line over
  ≥3 lines), text columns <72px, data rows >96px, and inputs/buttons
  occluded at their centre; `md-table-layout-1180/768/390` measure the
  MD document pane itself (wrapper, floors, vertical text, first row,
  labels); `floating-bubble-overflow-390` fails when floating bubble/nameplate/identity/toast/tooltip/popover text (long-text stressed, shared probe included so all 85 styles are measured) extends outside its bubble or the case at 390 — wrap or ellipsis-clip inside, never overflow the pill (2026-12-17 Muse top nameplate); `table-overflow-768` injects a 14-column table into case + MD
  pane and fails without scroll hint, 320px cap, ellipsis title and
  click bubble; `table-icons-cross-tier` fails when table
  icons vanish at smaller tiers. Checker requires these passing plus
  `deliver.visual_inspection` — all three tier screenshots actually
  opened, looked at, verdict + notes recorded. Test-green never
  substitutes for eyeballing; screenshots that are only filed, not
  looked at, are a render failure.

## AI UI/UX knowledge (apply inside this skill)

- AI is fast at exploring styles/colours/layouts, weak at judging real-phone usability — so check on real widths instead of guessing.
- Content first, style second; describe visuals in concrete tokens (values, radius, shadow, sizes, spacing), not adjectives.
- Responsive in three tiers with style-specific forms (desktop sidebar / tablet icon rail / mobile style-own navigation), verified by switching width.
- Every component defined with states; acceptance on real mobile width before delivery.

## 蒸馏一个新风格 (distill a new style — core capability, serious research)

蒸馏是严肃查证，不是临场发挥（2026-12-15 教训：Muse 风拿二手报道量数值差特别大；只拿一张截图、右上角图标线条太粗被缩放，护栏都没拦）。给 AI 一个**名字、网址或截图**，按下面确定性流程入库；**样本搜集是能力考验：全网找不到真界面样本是搜集没做够，不是借口。**

1. **全网搜集真界面样本（蒸馏前，凑不齐不许开始）**：渠道逐个搜：官网产品图、应用商店截图、官方发布帖/视频帧、媒体评测实拍、用户晒图、更新日志配图、截图库（如 Marvlous 真机屏库）。样本存 `evidence/<id>/reference/`，清单 `sample-manifest.md` 每张写出处 URL+日期+版本判断（最新/旧版）+页面/状态；旧版剔除并写理由。数量门槛：至少桌面+手机两档、空/有字/生成中三状态、两个不同页面；凑不齐逐项标缺口请用户截图，或标注推定降级（降级项不得当事实），缺口未标=reference 失败。
2. **多来源交叉**：至少两源互证，`reference_evidence.sources` 逐条记录；单源 = 失败。
3. **数值对着样本量**：量测方法写进 `reference_evidence.measurement`（截图尺寸、换算比例、取色）；图标必填线宽+尺寸+图标文字比例（线宽/图标尺寸比），小图标禁止靠缩放凑（缩放使线条显粗=失败）；字号/间距/圆角/颜色写分档 `design_tokens`。图标线宽随尺寸自适应分档（2026-12-15 Muse右上角电话/礼物教训：28px盒内字形仅18px+线宽2.2有效2.57px、线宽/字形比0.14，小尺寸显粗）：自适应不只是缩放尺寸——渲染尺寸越小，线宽档位越细，且字形要占满网格（约19-20/24单位），禁止小字形配粗线、禁止靠缩放凑小图标。量测与定义必须写清每档：渲染px→24网格线宽→有效线宽（线宽/网格×渲染）→线宽/字形比及上限（Muse样本比0.07-0.086，上限0.09；分档≥24px:1.5、≤22px:1.35、预览≤21px:1.3）。`numericChecks` 必须含 `icon-stroke-ratio` 断言（实测渲染宽/字形bbox/有效线宽/比例上限，muse起新风格强制，老风格grandfather），checker校验 measurement/icon_system 写明线宽分档+比例上限。
4. **推定标注**：查不到写 `reference_evidence.inferred` 标推定，不得当事实。
5. **并排比对清单**：案例与样本逐项对（气泡/顶栏/底栏/输入框/图标粗细与尺寸/首屏字数与文字密度/标签长度/留白占比），存 `comparison-checklist.md`。
6. **写定义**：照 `_template.yaml` 填 signature layer + execution + `reference_evidence`（含 `sample_manifest`），registry 加一行；不冒充官网、不放 logo。
7. **做案例+测试+checker**：`numericChecks` 断言数值与图标线宽区间真生效，checker 强制样本清单文件/数量门槛/出处/线宽，exit 0 才入库（muse 起新风格适用，老风格 grandfather）；分支+PR+CI，人点头才合并。
示范：GPT/Claude/Gemini（26-28）；Muse（29）全网样本补齐重蒸。

## Add a new style

- **First research the product's current interface** and record `reference_source` (source + date); then copy `styles/_template.yaml`, fill **every** field including `design_tokens` numeric values, the full signature layer and the `execution.states` contract, add one registry row, and add `numericChecks` (>=3) to its test config. Checker rejects new styles missing any of these. Do not edit SKILL.md or existing style files to add a style.
- A new style whose definition is only colour tokens, or whose execution contract is generic copy-paste, is not finished. Test by running one full state-machine instance on an existing content model, then run the delivery checklist.

## Delivery checklist (per style, all must pass)

- [ ] State machine run for this one style with a pass evidence record for every state (intake→…→deliver); missing state = not done.
- [ ] `scripts/check_state_machine.py --style <style> --evidence evidence/<style>/evidence.json` run before delivery and exited 0; PASS line quoted in the delivery report. Non-zero = not delivered, return via fix_loop.
- [ ] `tests/run.mjs --style <style>` run and all cases passed (`test-results.json` failed=0 recorded in evidence); unchecked items only waivable ones with recorded user waivers.

- [ ] Content unchanged, complete, not simplified; preview = full case tokens/signature.
- [ ] Layout is this style's own structure (desktop/tablet/mobile), not shared skeleton recoloured.
- [ ] ≥1 signature component present and really interactive; no dead controls.
- [ ] Fonts actually loaded (incl. Chinese counterpart distinguishable); icons are this style's SVG system, no text/emoji icons.
- [ ] Material implemented (texture/refraction/jitter/volume as applicable), not gradient approximation.
- [ ] Motion is this style's signature; reduced-motion respected; content visible without JS.
- [ ] Name-hidden test passes vs original and vs neighbouring styles.
- [ ] Contrast script audit zero groups <4.5:1 across tiers/schemes/states/previews.
- [ ] No occlusion, truncation, wrapping mess, horizontal overflow; mobile auto-tier; targets ≥44px in both dimensions.
- [ ] Mobile tier uses its own `design_tokens.mobile` numbers (not desktop scaled): body ≤16px, title ≤28px, line-height ≥1.6, composer height/send visual diameter/arrow icon measured by numericChecks at 390; selector phone top description collapsed so case gets first screen.
- [ ] Copy/checklist/width-switch interactions exercised; donts honoured everywhere.
- [ ] Checked by opening 1180/768/390 and looking; unchecked items reported plainly, not implied passed.
- [ ] 文字克制：首屏字数在 `text_restraint` 预算内、无元解释文字、标签/按钮不超上限、留白不低于下限；`text-restraint-1180/390` 通过（docs/cases 另跑 `scripts/check_text_restraint.py`）。
- [ ] Tables obey `table_rules`: column floors 180/96/72, scroll never squeezes, tablet sidebar icon rail, phone labelled cards with first data row visible; `table-layout-*` + `table-icons-cross-tier` pass and `deliver.visual_inspection` records all three tiers actually looked at.

## Available connectors

- Use `muse.connector_search` / `muse.skill_search` for related capabilities; if nothing fits, see [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md).
