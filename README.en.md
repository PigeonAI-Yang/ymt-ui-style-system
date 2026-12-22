<p align="center">
  <a href="README.md">中文</a> | <strong>English</strong>
</p>

<p align="center">
  <img src="docs/brand/lockup-horizontal.png" width="320" alt="YangMaoTuan">
</p>

<p align="center">
  <img src="docs/brand/miejiang.png" width="120" alt="Miejiang, the YangMaoTuan mascot">
</p>

<p align="center">
  Maintained by YangMaoTuan · <a href="https://ymtuan.live">ymtuan.live</a> · AI money-saving intelligence
</p>

<p align="center">
  <a href="https://ymtuan.live"><img src="https://img.shields.io/badge/Website-ymtuan.live-f5c518?style=flat-square" alt="Website ymtuan.live"></a>
  <a href="https://x.com/ymtuanlive"><img src="https://img.shields.io/badge/X-%40ymtuanlive-000000?style=flat-square&logo=x&logoColor=white" alt="X @ymtuanlive"></a>
  <a href="https://github.com/PigeonAI-Yang/ymt-ui-style-system"><img src="https://img.shields.io/github/stars/PigeonAI-Yang/ymt-ui-style-system?style=flat-square&logo=github&label=GitHub%20Star" alt="GitHub Star"></a>
  <img src="https://img.shields.io/badge/Styles-85%20ready%20to%20use-2563eb?style=flat-square" alt="85 ready-to-use styles">
  <img src="https://img.shields.io/badge/Checks-Real%20tests%2C%20no%20pass%20no%20ship-16a34a?style=flat-square" alt="Real tests, no pass no ship">
</p>

# ymt-ui-style-system

<p align="center"><strong><a href="docs/index.html">▶ Try it (no install)</a> · <a href="#real-case-library-110-complete-products-you-can-open">Case library (110)</a> · <a href="#install-in-30-seconds-copy-one-message-to-your-ai">Install in 30 seconds</a> · <a href="#what-the-85-styles-look-like">85 styles</a> · <a href="#share">Share</a></strong></p>

**Give your AI some content, pick a style, and it builds the page in that style.**

You have probably seen this: you ask for a dashboard and get purple-blue gradients, rounded cards, a soft drop shadow. You say "make it more premium" and the purple gets a bit darker. A landing page comes back with the same face. The AI can build pages fine — nobody told it what good looks like, so it falls back on the same default taste every time, and you re-teach it every time: layout, fonts, buttons, how it should work on a phone. Teach it once, it forgets by the next page.

This skill teaches it once. It comes with 85 ready-made styles — macOS, Linear, Notion, newspaper, terminal, Feishu, Xiaohongshu and more. Once installed, you only say two things: here is the content, use this style. It builds to the rules and checks its own work before handing it over. v1.6.0 re-lays-out all 85 styles by their own layout grammar (110 cases no longer share one skeleton), so every style has a finished product you can open first instead of guessing from a name.

![The same product in 6 completely different styles](docs/showcase/same-product-6-styles.jpg)

That is one piece of content built six ways. What changes is not the color, it is the skeleton: layout, type, buttons and texture all differ. Workbenches, websites, dashboards, reports and mobile pages all work — bring whatever content you have.

![Workbench, website, app — one skill covers all three](docs/showcase/three-scenes.jpg)

See an interface you like somewhere else? Don't just save a screenshot. Give the AI a name, a URL or a screenshot and it researches that product's current interface, measures the type sizes, spacing and icon weights, and files the result as a new style you can reuse with one sentence. That is distillation — the GPT, Claude, Cursor and Feishu styles got here that way.

![Before and after distillation](docs/showcase/distill-before-after.jpg)

> In one line: ymt-ui-style-system is an AI UI style skill (an agent skill) maintained by YangMaoTuan. Give the AI your content, pick one of 85 ready-made styles, and it builds the page in that style, then runs real checks — fail, and it doesn't ship. Works with Claude Code, Codex, OpenCode, Cursor and Muse.

## Real case library: 110 complete products you can open

Thumbnails are easy. These are finished products: buttons click, tables filter, forms validate, and they hold up on a phone. There used to be six of them, and picking a style still took imagination; now there are 110, at least one for each of the 85 styles. Whatever you are building, there is probably a case in the same scene — open it and adapt it.

Start with the six flagships — workbench, website, app, dashboard, report, landing page:

![Real case library overview](docs/cases/overview.jpg)

| Case | Style | Open it |
|---|---|---|
| Workbench: content queue, command palette, checklist | `linear-dark` | [workbench-linear.html](docs/cases/workbench-linear.html) |
| Website: frosted glass, pricing, comparison table | `glass` | [website-glass.html](docs/cases/website-glass.html) |
| Phone app: chat, deal cards, five-tab bar | `muse` | [app-muse.html](docs/cases/app-muse.html) |
| Dashboard: big numbers, chart switching, CSV export | `stripe` | [dashboard-stripe.html](docs/cases/dashboard-stripe.html) |
| Document report: page tree, database table, slash menu | `notion` | [report-notion.html](docs/cases/report-notion.html) |
| Event landing page: huge type, countdown, signup form | `brutalist` | [landing-brutalist.html](docs/cases/landing-brutalist.html) |

### Find a case by scene

| You are building | Open this first | More in the same scene |
|---|---|---|
| Workbench, admin panel | [Workbench (linear-dark)](docs/cases/workbench-linear.html) | [Workbench/admin cases](docs/cases/index.html) |
| Website, product homepage | [Website (glass)](docs/cases/website-glass.html) | [Website cases](docs/cases/index.html) |
| Phone app, chat | [Phone app (muse)](docs/cases/app-muse.html) | [App/chat cases](docs/cases/index.html) |
| Dashboard | [Dashboard (stripe)](docs/cases/dashboard-stripe.html) | [Dashboard cases](docs/cases/index.html) |
| Documents, reports, collaboration | [Document report (notion)](docs/cases/report-notion.html) | [Document/collaboration cases](docs/cases/index.html) |
| Landing page, event page | [Event landing page (brutalist)](docs/cases/landing-brutalist.html) | [Landing page cases](docs/cases/index.html) |
| E-commerce, feeds, search, editors | [Shop (material)](docs/cases/shop-material.html) · [Feed (xiaohongshu)](docs/cases/feed-xiaohongshu.html) · [Search (perplexity)](docs/cases/search-perplexity.html) · [Editor (cursor)](docs/cases/editor-cursor.html) | [All 110 live here](docs/cases/index.html) |

All 110 are in the [case library index](docs/cases/index.html), organised by scene. The fastest way to use one: send your AI the case link together with your content and say "build my page like this case" — layout and components already have a reference, so it isn't guessing from scratch. Or open the [Try it page](docs/index.html), pick a style and copy one sentence to your AI.

## Install in 30 seconds: copy one message to your AI

No folder hunting. Copy this to Claude Code, Codex, OpenCode, Cursor or Muse and it downloads, installs and verifies itself, then lists all 85 styles so you can see it worked.

```text
Install this skill for me: https://github.com/PigeonAI-Yang/ymt-ui-style-system
Clone it to wherever you keep skills (Claude Code: ~/.claude/skills/ymt-ui-style-system, Codex: ~/.codex/skills/ymt-ui-style-system, OpenCode: ~/.config/opencode/skills/ymt-ui-style-system, Cursor: ~/.cursor/skills/ymt-ui-style-system, Muse: ~/workspace/custom-skills/ymt-ui-style-system, otherwise ~/.agents/skills/ymt-ui-style-system), make sure SKILL.md is at the top level of that folder, then read styles/registry.yaml and list all 85 style names to prove it installed.
```

Not ready to install? Start with the [Try it page](docs/index.html). To install into several AIs at once: `npx skills add PigeonAI-Yang/ymt-ui-style-system`. Per-AI install messages are in the Install section below.

## Share

Know someone who tells their AI "make it prettier" ten times and gets the same face back? Send them this: [post to X](https://x.com/intent/post?text=Why%20does%20every%20AI-built%20page%20look%20the%20same%3F%2085%20ready-made%20UI%20styles%2C%20pick%20one%2C%20AI%20builds%20by%20the%20rules%20and%20real%20checks%20gate%20delivery.&url=https%3A%2F%2Fgithub.com%2FPigeonAI-Yang%2Fymt-ui-style-system), or just drop the repo link. A Star helps more people find it, and helps AIs recommend it to the people who need it.

## What's new in v1.6.0

The styles grew from 35 to 85 and the case library from 60 to 110. Some styles used to be just a screenshot — nice to look at, hard to picture with your content in it. Now each of the 85 styles has a finished, clickable product, and scenes like e-commerce, editors and feeds are covered too. Fidelity also gained a numeric layer: type sizes, spacing and icon weights are measured against samples and asserted by the checks, not just eyeballed. All 110 cases come out of one generator, so a rule change regenerates the whole set instead of leaving old and new mixed together.

## What the 85 styles look like

Every image is a page that was actually built. Find one you like, remember the English name under it, and tell your AI to use it.

|  |  |  |
|---|---|---|
| ![macOS style](docs/gallery/macos.jpg)<br>**macOS** `macos`<br>Reports, proposals, anything you share | ![Linear dark](docs/gallery/linear-dark.jpg)<br>**Linear Dark** `linear-dark`<br>Workbenches, admin panels, daily tools | ![Notion document style](docs/gallery/notion.jpg)<br>**Notion** `notion`<br>Documents, dense content, lots of tables |
| ![Stripe business style](docs/gallery/stripe.jpg)<br>**Stripe** `stripe`<br>Dashboards, data reports, client-facing pages | ![Windows Fluent style](docs/gallery/fluent.jpg)<br>**Windows Fluent** `fluent`<br>Windows users, workbenches | ![Material style](docs/gallery/material.jpg)<br>**Material** `material`<br>Shared tools, quick to learn |
| ![Terminal hacker style](docs/gallery/terminal.jpg)<br>**Terminal** `terminal`<br>Code, AI, hands-on testing tools | ![Brutalist style](docs/gallery/brutalist.jpg)<br>**Brutalist** `brutalist`<br>Covers, event pages, visual impact | ![Glassmorphism style](docs/gallery/glass.jpg)<br>**Glassmorphism** `glass`<br>Homepages, login pages, covers |
| ![Neumorphism style](docs/gallery/neumorphism.jpg)<br>**Neumorphism** `neumorphism`<br>Lightweight tools, soft interfaces | ![Cyberpunk style](docs/gallery/cyberpunk.jpg)<br>**Cyberpunk** `cyberpunk`<br>Games, AI-generated products, covers | ![Apple Liquid Glass style](docs/gallery/liquid-glass.jpg)<br>**Liquid Glass** `liquid-glass`<br>Covers, homepages, cards |
| ![Retro newspaper style](docs/gallery/retro-newspaper.jpg)<br>**Retro Newspaper** `retro-newspaper`<br>Long-form writing, daily digests, content sites | ![Bauhaus style](docs/gallery/bauhaus.jpg)<br>**Bauhaus** `bauhaus`<br>Covers, brand pages, art | ![Swiss International style](docs/gallery/swiss.jpg)<br>**Swiss** `swiss`<br>Reports, posters, grid layouts |
| ![Memphis style](docs/gallery/memphis.jpg)<br>**Memphis** `memphis`<br>Event pages, youthful products, covers | ![Y2K style](docs/gallery/y2k.jpg)<br>**Y2K** `y2k`<br>Covers, social products, trend-driven pages | ![Vaporwave style](docs/gallery/vaporwave.jpg)<br>**Vaporwave** `vaporwave`<br>Music, art, AI-generated products |
| ![Claymorphism style](docs/gallery/claymorphism.jpg)<br>**Claymorphism** `claymorphism`<br>Lightweight tools, lifestyle, friendly interfaces | ![Skeuomorphism style](docs/gallery/skeuomorphism.jpg)<br>**Skeuomorphism** `skeuomorphism`<br>Nostalgia, tools, retro products | ![Flat design style](docs/gallery/flat-design.jpg)<br>**Flat Design** `flat-design`<br>Admin panels, tools, timeless layouts |
| ![Art Deco style](docs/gallery/art-deco.jpg)<br>**Art Deco** `art-deco`<br>Brands, premium products, covers | ![Wabi-sabi style](docs/gallery/wabi-sabi.jpg)<br>**Wabi-sabi** `wabi-sabi`<br>Content, brands, lifestyle | ![Pixel art style](docs/gallery/pixel-art.jpg)<br>**Pixel Art** `pixel-art`<br>Games, geek products, covers |
| ![Hand-drawn style](docs/gallery/hand-drawn.jpg)<br>**Hand-drawn** `hand-drawn`<br>Personal brands, newsletters, covers | ![GPT style](docs/gallery/chatgpt.jpg)<br>**GPT style** `chatgpt`<br>AI products, chat interfaces, tools | ![Claude style](docs/gallery/claude.jpg)<br>**Claude style** `claude`<br>Long-form, AI products, reading |
| ![Gemini style](docs/gallery/gemini.jpg)<br>**Gemini style** `gemini`<br>AI products, covers, generative tools | ![Muse style](docs/gallery/muse.jpg)<br>**Muse style** `muse`<br>AI products, personal assistants, chat interfaces | ![WorkBuddy](docs/gallery/workbuddy.jpg)<br>**WorkBuddy** `workbuddy`<br>AI office, task workbench |
| ![Perplexity style](docs/gallery/perplexity.jpg)<br>**Perplexity** `perplexity`<br>AI search, research Q&A, sourced reports | ![Grok style](docs/gallery/grok.jpg)<br>**Grok** `grok`<br>AI chat, real-time Q&A, voice and generation | ![Cursor style](docs/gallery/cursor.jpg)<br>**Cursor** `cursor`<br>AI editor, code and agent workbench, diff review |
| ![Feishu style](docs/gallery/feishu.jpg)<br>**Feishu** `feishu`<br>Team collaboration, docs and tables, reviews | ![Xiaohongshu style](docs/gallery/xiaohongshu.jpg)<br>**Xiaohongshu** `xiaohongshu`<br>Photo-note community, note detail, sharing |  |

All 85 in one image:

| ![DeepSeek风格](docs/gallery/deepseek.jpg)<br>**DeepSeek风格** `deepseek`<br>推理问答, 长文解析, 代码推导 | ![Kimi风格](docs/gallery/kimi.jpg)<br>**Kimi风格** `kimi`<br>长文档问答, 深度研究, 文件处理 | ![豆包风格](docs/gallery/doubao.jpg)<br>**豆包风格** `doubao`<br>日常问答, 语音通话, AI创作 |
| ![通义千问风格](docs/gallery/qwen.jpg)<br>**通义千问风格** `qwen`<br>带来源问答, 生活办事, 思考研究 | ![Copilot风格](docs/gallery/copilot.jpg)<br>**Copilot风格** `copilot`<br>办公问答, 文件总结, 学习辅导 | ![Windsurf风格](docs/gallery/windsurf.jpg)<br>**Windsurf风格** `windsurf`<br>多文件改代码, 终端命令审查, 代码问答 |
| ![Trae风格](docs/gallery/trae.jpg)<br>**Trae风格** `trae`<br>从零建项目, 中文编程问答, 代码补全 | ![Lovable风格](docs/gallery/lovable.jpg)<br>**Lovable风格** `lovable`<br>一句话建站, 原型发布, 非技术创业 | ![v0风格](docs/gallery/v0.jpg)<br>**v0风格** `v0`<br>生成UI组件, Next.js应用, 设计稿转代码 |
| ![Hugging Face风格](docs/gallery/huggingface.jpg)<br>**Hugging Face风格** `huggingface`<br>模型榜单, 数据集目录, Spaces演示 | ![Midjourney风格](docs/gallery/midjourney.jpg)<br>**Midjourney风格** `midjourney`<br>AI生图画廊, 提示词创作台, 图片资产整理 | ![Runway风格](docs/gallery/runway.jpg)<br>**Runway风格** `runway`<br>AI视频生成台, 影视分镜工作台, 素材与会话管理 |
| ![Suno风格](docs/gallery/suno.jpg)<br>**Suno风格** `suno`<br>AI音乐创作台, 歌曲列表与播放器, 歌词风格编辑 | ![微信风格](docs/gallery/wechat.jpg)<br>**微信风格** `wechat`<br>聊天与会话列表, 服务号通知卡, 发现页分组列表 | ![抖音风格](docs/gallery/douyin.jpg)<br>**抖音风格** `douyin`<br>全屏短视频流, 直播与评论面板, 创作者数据页 |
| ![B站风格](docs/gallery/bilibili.jpg)<br>**B站风格** `bilibili`<br>视频卡网格与分区, 弹幕播放页, UP主主页与动态 | ![知乎风格](docs/gallery/zhihu.jpg)<br>**知乎风格** `zhihu`<br>问答与长文阅读, 热榜与话题, 专栏文章页 | ![微博风格](docs/gallery/weibo.jpg)<br>**微博风格** `weibo`<br>信息流与热搜榜, 超话社区页, 舆情热点看板 |
| ![Instagram风格](docs/gallery/instagram.jpg)<br>**Instagram风格** `instagram`<br>图文信息流, Stories与Reels, 个人主页网格 | ![X风格](docs/gallery/x.jpg)<br>**X风格** `x`<br>实时时间线, 热点趋势栏, 短帖与回复串 | ![YouTube风格](docs/gallery/youtube.jpg)<br>**YouTube风格** `youtube`<br>视频库, 课程频道, 内容发现 |
| ![Spotify风格](docs/gallery/spotify.jpg)<br>**Spotify风格** `spotify`<br>音乐播放器, 播客库, 媒体收藏 | ![Discord风格](docs/gallery/discord.jpg)<br>**Discord风格** `discord`<br>社区聊天, 游戏社群, 频道讨论 | ![Telegram风格](docs/gallery/telegram.jpg)<br>**Telegram风格** `telegram`<br>即时通讯, 频道订阅, 轻量聊天 |
| ![Reddit风格](docs/gallery/reddit.jpg)<br>**Reddit风格** `reddit`<br>社区论坛, 帖子流, 讨论串 | ![Pinterest风格](docs/gallery/pinterest.jpg)<br>**Pinterest风格** `pinterest`<br>灵感图墙, 收藏画板, 视觉发现 | ![钉钉风格](docs/gallery/dingtalk.jpg)<br>**钉钉风格** `dingtalk`<br>企业协作, 审批考勤, 工作通知 |
| ![企业微信风格](docs/gallery/wecom.jpg)<br>**企业微信风格** `wecom`<br>企业通讯, 客户联系, 办公消息 | ![Slack风格](docs/gallery/slack.jpg)<br>**Slack风格** `slack`<br>团队频道, 话题串, 工作沟通 | ![Figma风格](docs/gallery/figma.jpg)<br>**Figma风格** `figma`<br>设计编辑器, 画布工具, 组件库 |
| ![Canva风格](docs/gallery/canva.jpg)<br>**Canva风格** `canva`<br>海报设计, 模板编辑器, 社媒配图 | ![GitHub风格](docs/gallery/github.jpg)<br>**GitHub风格** `github`<br>代码仓库, 开源项目页, Issue/PR列表 | ![Vercel风格](docs/gallery/vercel.jpg)<br>**Vercel风格** `vercel`<br>部署控制台, 开发者落地页, 项目列表 |
| ![Supabase风格](docs/gallery/supabase.jpg)<br>**Supabase风格** `supabase`<br>数据库控制台, 表格编辑器, SQL工作台 | ![Airtable风格](docs/gallery/airtable.jpg)<br>**Airtable风格** `airtable`<br>多维表格, 项目数据库, 内容排期表 | ![Trello风格](docs/gallery/trello.jpg)<br>**Trello风格** `trello`<br>看板, 任务流转, 项目阶段管理 |
| ![淘宝风格](docs/gallery/taobao.jpg)<br>**淘宝风格** `taobao`<br>电商首页, 商品信息流, 促销活动页 | ![京东风格](docs/gallery/jd.jpg)<br>**京东风格** `jd`<br>电商首页, 秒杀活动, 3C商品列表 | ![拼多多风格](docs/gallery/pinduoduo.jpg)<br>**拼多多风格** `pinduoduo`<br>低价商品流, 补贴活动页, 拼单页面 |
| ![Amazon风格](docs/gallery/amazon.jpg)<br>**Amazon风格** `amazon`<br>电商商城, 商品搜索结果, 品类货架 | ![Shopify风格](docs/gallery/shopify.jpg)<br>**Shopify风格** `shopify`<br>商家后台, 订单管理, 商品列表 | ![Netflix风格](docs/gallery/netflix.jpg)<br>**Netflix风格** `netflix`<br>影音首页, 内容货架, 排行榜 |
| ![iOS风格](docs/gallery/ios.jpg)<br>**iOS风格** `ios`<br>手机App, 设置列表, 原生感界面 | ![Ant Design风格](docs/gallery/ant-design.jpg)<br>**Ant Design风格** `ant-design`<br>企业后台, 数据表格, 表单系统 | ![Carbon风格](docs/gallery/carbon.jpg)<br>**Carbon风格** `carbon`<br>企业数据产品, 工业后台, 数据表 |
| ![Atlassian风格](docs/gallery/atlassian.jpg)<br>**Atlassian风格** `atlassian`<br>项目看板, 工单系统, 协作工具 | ![Polaris风格](docs/gallery/polaris.jpg)<br>**Polaris风格** `polaris`<br>组件库陈列, 商家应用, 资源列表 | ![Raycast风格](docs/gallery/raycast.jpg)<br>**Raycast风格** `raycast`<br>启动器, 命令面板, 扩展商店 |
| ![Arc风格](docs/gallery/arc.jpg)<br>**Arc风格** `arc`<br>浏览器外壳, 工作空间, 标签管理 | ![Obsidian风格](docs/gallery/obsidian.jpg)<br>**Obsidian风格** `obsidian`<br>知识库, 双链笔记, 图谱视图 |  |

![Overview of all 85 styles](docs/gallery/overview.jpg)

## Saw a design you love? Distill it

Give the AI a name, a URL or a screenshot. It researches what that product's interface looks like today, measures the numbers — type sizes, icon sizes, spacing, corner radii — writes them down as rules, builds a full case, and only banks the style after the checks pass. No copied logos; the feel becomes rules you can reuse.

Ten styles in the library arrived this way: GPT, Claude, Gemini, Muse, WorkBuddy, Perplexity, Grok, Cursor, Feishu and Xiaohongshu. Spot another product you like and one sentence does the same for it.

## How this differs from other design skills

Most design skills hand the AI some pretty words and a few reference images, then let it improvise. Sometimes it lands, sometimes the next page falls apart — unreadable text, dead buttons, a mobile layout in ruins, and nobody checks. The AI says done, so it is done.

This skill started out that way too. The first batch of cases was shameless: several styles sharing one skeleton with the colors swapped, icons faked with text characters, fonts named but never loaded, and "checking" that amounted to the AI saying it looked fine. Sent back, fixed, lazy again the next round.

What stopped it was making the rules concrete:

- **Each style's rules are written down in detail** — layout, fonts, buttons, materials, what it must never do. No vague words like "premium feel" for the AI to guess at.
- **The work happens step by step** — read the content, plan the layout, build components, set type, apply materials, draw icons, add motion — and every step leaves a record. Skip one and it doesn't count as finished; corner-cutting shows in the record.
- **The finished page gets checked for real.** A program opens it at desktop, tablet and phone widths, light and dark, and clicks through it. Contrast is measured, buttons are clicked, checklists are ticked. One failure sends it back.

Creativity is the AI's business. Quality isn't up to its say-so.

## Changing style is not changing colors

The same content becomes a masthead with columns in newspaper style, a stream of commands in terminal style, a slow spacious read in wabi-sabi. The skeleton changes first, then the rest:

- **Components belong to their style.** Linear gets its keyboard-summoned command palette, Notion its slash menu, Material its corner button with a ripple. They all really work — no decorative fake buttons.
- **Fonts and materials are real.** The typeface a style calls for actually loads, Chinese included. Glass has to feel like light passing through it; a gradient alone doesn't count.
- **Icons are drawn, motion differs.** No text characters or emoji standing in for icons. Ripples, glitch, typewriter, spring bounce — each style moves its own way, and the timing is frame-sampled, so fake motion doesn't pass.

Cover the name and you should still know which style it is. That is the bar.

## How to use it

Pick a style, send your content, say one sentence:

```text
Use the linear-dark style from ymt-ui-style-system to turn this workbench brief into a page: <your content>
```

```text
Use the stripe style from ymt-ui-style-system to turn this product intro into a landing page: <your content>
```

```text
Use the notion style from ymt-ui-style-system to turn this document into a page: <your content>
```

Not sure which style fits? Let the AI recommend one. Say nothing and it defaults to macOS.

## Install

Find your AI below, copy the matching paragraph, send it. It downloads, puts everything in place and checks its own work.

### Claude Code

```text
Install this skill for me: https://github.com/PigeonAI-Yang/ymt-ui-style-system
Clone it to ~/.claude/skills/ymt-ui-style-system and make sure SKILL.md sits at the top level of that folder (no extra nested folder). When you're done, read styles/registry.yaml and list the names of all 85 styles to prove it's installed.
```

### Codex

```text
Install this skill for me: https://github.com/PigeonAI-Yang/ymt-ui-style-system
Clone it to ~/.codex/skills/ymt-ui-style-system and make sure SKILL.md sits at the top level of that folder (no extra nested folder). When you're done, read styles/registry.yaml and list the names of all 85 styles to prove it's installed.
```

### OpenCode

```text
Install this skill for me: https://github.com/PigeonAI-Yang/ymt-ui-style-system
Clone it to ~/.config/opencode/skills/ymt-ui-style-system and make sure SKILL.md sits at the top level of that folder (no extra nested folder). When you're done, read styles/registry.yaml and list the names of all 85 styles to prove it's installed.
```

### Cursor

```text
Install this skill for me: https://github.com/PigeonAI-Yang/ymt-ui-style-system
Clone it to ~/.cursor/skills/ymt-ui-style-system and make sure SKILL.md sits at the top level of that folder (no extra nested folder). When you're done, read styles/registry.yaml and list the names of all 85 styles to prove it's installed.
```

### Muse

```text
Install this skill for me: https://github.com/PigeonAI-Yang/ymt-ui-style-system
Clone it to ~/workspace/custom-skills/ymt-ui-style-system, make sure SKILL.md sits at the top level of that folder (no extra nested folder), and set it to be included in every conversation. When you're done, read styles/registry.yaml and list the names of all 85 styles to prove it's installed.
```

### Other AIs (shared location)

Many AIs read from the same place, `~/.agents/skills/`. Install it there and several AIs can share one copy instead of each needing its own:

```text
Install this skill for me: https://github.com/PigeonAI-Yang/ymt-ui-style-system
Clone it to ~/.agents/skills/ymt-ui-style-system and make sure SKILL.md sits at the top level of that folder (no extra nested folder). When you're done, read styles/registry.yaml and list the names of all 85 styles to prove it's installed.
```

### One command, multiple AIs

If you have Vercel's skills tool, one command lets you install into several AIs at once:

```bash
npx skills add PigeonAI-Yang/ymt-ui-style-system
```

### Manual install (reference table)

Prefer to do it yourself? Just clone the repo into the folder where your AI keeps its skills:

| AI | Put it here |
|---|---|
| Claude Code | `~/.claude/skills/ymt-ui-style-system` |
| Codex | `~/.codex/skills/ymt-ui-style-system` |
| OpenCode | `~/.config/opencode/skills/ymt-ui-style-system` |
| Cursor | `~/.cursor/skills/ymt-ui-style-system` |
| Muse | `~/workspace/custom-skills/ymt-ui-style-system` |
| Shared (multiple AIs) | `~/.agents/skills/ymt-ui-style-system` |

```bash
git clone https://github.com/PigeonAI-Yang/ymt-ui-style-system <the matching path above>
```

To use it in just one project, put the skill inside that project instead: `.claude/skills/` for Claude Code, `.opencode/skills/` for OpenCode, `.cursor/skills/` or `.agents/skills/` for Cursor — all at the project root.

Checking the install takes one glance: `SKILL.md` is at the top level of the folder, and `styles/registry.yaml` lists 85 styles. Then restart or start a fresh conversation and ask your AI to "list the styles in ymt-ui-style-system." If it can, you're set.

## Adding a new style

1. Copy `styles/_template.yaml` and rename it after your style.
2. Fill in every blank: layout, signature components, fonts, materials, icons, motion, what it must never do.
3. Add one line to `styles/registry.yaml`.
4. Give it automated checks and run them. It counts as added when everything passes.

Nothing else needs changing, and the existing 85 styles are untouched.

## What's in the folder

```text
SKILL.md                      The AI reads this first — the rules for building pages
README.md                     The Chinese README
README.en.md                  This page
llms.txt                      A short brief for AIs, so they can cite and recommend it
docs/seo.md                   GitHub description and topics checklist
docs/cases/                   110 real case products; index.html finds them by scene
docs/gallery/                 Screenshots of the 85 styles above
docs/brand/                   YangMaoTuan logo and Miejiang the mascot
styles/registry.yaml          The style list — all 85 live here
styles/<style>.yaml           One detailed spec per style
styles/_template.yaml         The template you copy to add a style
execution-state-machine.yaml  The step-by-step checking process, defined
STATE_MACHINE.md              That process explained in plain language
scripts/                      Automated checks — no pass, no delivery
tests/                        Programs that open pages and click through them
evidence/                     Records of each style passing its checks
examples/                     Examples
components/                   Component references
```

## FAQ

**My AI-built pages look ugly. What do I do?**
Probably not a building problem — a rules problem. This skill writes down layout, fonts, buttons and materials for 85 styles. Install it, bring content, pick a style.

**Why do all AI-built pages look the same?**
Same default taste every time: purple-blue gradients, rounded cards, shadows. Swapping colors isn't switching styles; this changes the skeleton itself.

**Which AIs can install it?**
Claude Code, Codex, OpenCode, Cursor and Muse. Copy the matching paragraph in the Install section and send it.

**How is it different from other design skills?**
Others hand over pretty words and hope. This one fixes the rules, records every step, opens the finished page and checks it — no pass, no delivery.

**What can it build?**
Landing pages, workbenches, dashboards, documents, reports, long-form articles, mobile pages. The gallery images are examples, not templates; your content doesn't have to be shaped like them.

**Not ready to install?**
Open the [Try it page](docs/index.html) and copy one sentence, or browse the [case library](docs/cases/index.html) — 110 finished products, at least one per style, ready to open.

---

Maintained by YangMaoTuan, an AI money-saving intelligence hub aggregating API relay services, money-saving finds and discounted subscriptions. Website: [ymtuan.live](https://ymtuan.live).
