<p align="center">
  <strong>中文</strong> | <a href="README.en.md">English</a>
</p>

<p align="center">
  <img src="docs/brand/lockup-horizontal.png" width="320" alt="羊毛团">
</p>

<p align="center">
  <img src="docs/brand/miejiang.png" width="120" alt="咩酱，羊毛团吉祥物">
</p>

<p align="center">
  本技能由羊毛团维护 · <a href="https://ymtuan.live">ymtuan.live</a> · AI省钱情报站
</p>

<p align="center">
  <a href="https://ymtuan.live"><img src="https://img.shields.io/badge/%E5%AE%98%E7%BD%91-ymtuan.live-f5c518?style=flat-square" alt="官网 ymtuan.live"></a>
  <a href="https://x.com/ymtuanlive"><img src="https://img.shields.io/badge/X-%40ymtuanlive-000000?style=flat-square&logo=x&logoColor=white" alt="X @ymtuanlive"></a>
  <a href="https://github.com/PigeonAI-Yang/ymt-ui-style-system"><img src="https://img.shields.io/github/stars/PigeonAI-Yang/ymt-ui-style-system?style=flat-square&logo=github&label=GitHub%20Star" alt="GitHub Star"></a>
  <img src="https://img.shields.io/badge/%E9%A3%8E%E6%A0%BC-85%20%E7%A7%8D%E7%8E%B0%E6%88%90-2563eb?style=flat-square" alt="85 种风格">
  <img src="https://img.shields.io/badge/%E6%A3%80%E6%9F%A5-%E5%81%9A%E5%AE%8C%E7%9C%9F%E6%A3%80%E6%9F%A5%EF%BC%8C%E4%B8%8D%E8%BF%87%E5%85%B3%E4%B8%8D%E8%AE%B8%E4%BA%A4-16a34a?style=flat-square" alt="做完真检查，不过关不许交">
</p>

# ymt-ui-style-system

<p align="center"><strong><a href="docs/index.html">▶ 一键体验（不用装）</a> · <a href="#真实案例库110-个完整成品点开就能用">真实案例库（110 个）</a> · <a href="#30-秒安装复制一句话发给你的-ai">30 秒安装</a> · <a href="#85-种风格长什么样">85 种风格</a> · <a href="#分享">分享</a></strong></p>

**给 AI 一份内容，选一种风格，它就把页面做成那个样子。**

你大概遇到过：让 AI 做个工作台，它交回来蓝紫渐变、圆角卡片、一层阴影。你说再高级一点，它把紫色调深了一点。换个落地页，还是这张脸。不是它不会写页面，是没人告诉它好看到底长什么样，于是它每次都用同一套默认审美，你每次都得从头教：版式怎么排、字体用什么、按钮长什么样、手机上怎么办。教完这回，下回忘光。

这个技能就是把这件事一次教好。里面有 85 种现成的风格，macOS、Linear、Notion、报纸、终端、飞书、小红书都有。装上之后你只说两件事：内容是什么，要哪种风格。剩下的它自己按规矩做，做完自己检查。v1.6.0 把 85 种风格全按各自的排版语法重排（110 个案例不再共用同一骨架，ChatGPT 不再有数据卡、WorkBuddy 回到任务队列），每种风格都有一个能打开的成品，选风格之前先看成品，不用对着名字猜。

![同一个产品，6 种完全不同的样子](docs/showcase/same-product-6-styles.jpg)

上面是同一份内容做的 6 个版本。变的不是颜色，是骨架：排版、字体、按钮、质感全不一样。工作台、官网、看板、报告、手机页面都能套，内容随便换。

![工作台、网站、App，一个技能全包](docs/showcase/three-scenes.jpg)

看到别人家界面做得好，也不用光截图存着。把名字、网址或截图发给 AI，它会去查那个产品现在的界面，把字号、间距、图标粗细这些数值量出来，写成规矩存进风格库。以后一句话就能用。这个叫蒸馏，GPT、Claude、Cursor、飞书那几种就是这么来的。

![蒸馏前后对比](docs/showcase/distill-before-after.jpg)

> 一句话说清：ymt-ui-style-system 是羊毛团维护的 AI UI 风格技能（agent skill）。给内容、选风格，AI 按那种风格把页面做出来，现成 85 种，做完自动检查，不过关不许交。Claude Code、Codex、OpenCode、Cursor、Muse 都能装。

## 真实案例库：110 个完整成品，点开就能用

风格图看看就好，案例是真做出来的东西：按钮能点，表格能筛，表单会校验，手机上打开也不乱。以前只有 6 个，挑风格还得靠想象；现在 110 个，85 种风格每种至少有一个代表案例。你要做的页面，多半能在里面找到同场景的，打开照着改就行。

先看这 6 个旗舰，工作台、官网、App、看板、报告、落地页各一个：

![真实案例库总览](docs/cases/overview.jpg)

| 案例 | 风格 | 打开成品 |
|---|---|---|
| 工作台：内容队列、⌘K 命令框、清单 | `linear-dark` | [workbench-linear.html](docs/cases/workbench-linear.html) |
| 官网：毛玻璃、价格卡、对比表 | `glass` | [website-glass.html](docs/cases/website-glass.html) |
| 手机 App：对话、福利卡、底部五标签 | `muse` | [app-muse.html](docs/cases/app-muse.html) |
| 数据看板：大数字、图表切换、明细导出 | `stripe` | [dashboard-stripe.html](docs/cases/dashboard-stripe.html) |
| 文档报告：目录树、数据库表、斜杠菜单 | `notion` | [report-notion.html](docs/cases/report-notion.html) |
| 活动落地页：超大字、倒计时、报名表单 | `brutalist` | [landing-brutalist.html](docs/cases/landing-brutalist.html) |

### 按场景找案例

| 你要做的 | 先打开这个 | 同场景的都在案例库 |
|---|---|---|
| 工作台、后台 | [工作台（linear-dark）](docs/cases/workbench-linear.html) | [案例库里找工作台/后台](docs/cases/index.html) |
| 官网、产品首页 | [官网（glass）](docs/cases/website-glass.html) | [案例库里找官网](docs/cases/index.html) |
| 手机 App、聊天 | [手机 App（muse）](docs/cases/app-muse.html) | [案例库里找 App/聊天](docs/cases/index.html) |
| 数据看板 | [数据看板（stripe）](docs/cases/dashboard-stripe.html) | [案例库里找看板](docs/cases/index.html) |
| 文档、报告、协作 | [文档报告（notion）](docs/cases/report-notion.html) | [案例库里找文档/协作](docs/cases/index.html) |
| 落地页、活动页 | [活动落地页（brutalist）](docs/cases/landing-brutalist.html) | [案例库里找落地页](docs/cases/index.html) |
| 电商、信息流、搜索、编辑器 | [店铺（material）](docs/cases/shop-material.html) · [信息流（xiaohongshu）](docs/cases/feed-xiaohongshu.html) · [搜索（perplexity）](docs/cases/search-perplexity.html) · [编辑器（cursor）](docs/cases/editor-cursor.html) | [全部 110 个都在这里](docs/cases/index.html) |

全部 110 个在[案例库索引](docs/cases/index.html)，按场景找。找到对路的，照着案例改最省事：把案例链接和你的内容一起发给 AI，说「照这个案例的样子，把我的内容做成页面」，版式和零件都有现成的参照，它不用从零猜。想直接试，打开[一键体验页](docs/index.html)选个风格，复制一句话发给你的 AI。

## 30 秒安装：复制一句话，发给你的 AI

不用自己找文件夹。把下面这段复制给 Claude Code、Codex、OpenCode、Cursor、Muse 任意一个，它自己下载、自己放好，装完把 85 种风格列给你看，列得出来就是装好了。

```text
帮我安装这个技能：https://github.com/PigeonAI-Yang/ymt-ui-style-system
按你这个 AI 放技能的位置克隆好（Claude Code 放 ~/.claude/skills/ymt-ui-style-system，Codex 放 ~/.codex/skills/ymt-ui-style-system，OpenCode 放 ~/.config/opencode/skills/ymt-ui-style-system，Cursor 放 ~/.cursor/skills/ymt-ui-style-system，Muse 放 ~/workspace/custom-skills/ymt-ui-style-system，其他通用放 ~/.agents/skills/ymt-ui-style-system），确认 SKILL.md 就在这个文件夹的顶层（不要多套一层文件夹）。装完读一下 styles/registry.yaml，把 85 种风格的名字列给我，证明装好了。
```

还不想装就先去[一键体验页](docs/index.html)看看。想一条命令装到几个 AI 上，用 `npx skills add PigeonAI-Yang/ymt-ui-style-system`。每个 AI 单独的安装话术在下面「安装」一节。

## 分享

身边有人天天跟 AI 说「再好看一点」、改十遍还是那张脸的，把这个发给他：[发到 X](https://x.com/intent/post?text=AI%20%E5%81%9A%E7%9A%84%E9%A1%B5%E9%9D%A2%E4%B8%BA%E4%BB%80%E4%B9%88%E5%85%A8%E9%95%BF%E4%B8%80%E4%B8%AA%E6%A0%B7%EF%BC%9F85%20%E7%A7%8D%E7%8E%B0%E6%88%90%E9%A3%8E%E6%A0%BC%E9%80%89%E4%B8%80%E7%A7%8D%EF%BC%8CAI%20%E6%8C%89%E8%A7%84%E7%9F%A9%E5%81%9A%EF%BC%8C%E5%81%9A%E5%AE%8C%E8%87%AA%E5%8A%A8%E6%A3%80%E6%9F%A5%E4%B8%8D%E8%BF%87%E5%85%B3%E4%B8%8D%E8%AE%B8%E4%BA%A4%E3%80%82&url=https%3A%2F%2Fgithub.com%2FPigeonAI-Yang%2Fymt-ui-style-system)，或者直接甩仓库链接。觉得好用点个 Star，Star 多了，别人搜得到，AI 也更容易把它推荐给需要的人。

## v1.6.0 更新了什么

风格从 35 种变成了 85 种，案例从 60 个变成了 110 个。以前有些风格只有一张图，看着不错，真做成你的页面是什么样，心里没底；现在 85 种风格每种都有能打开、能点的成品，工作台、电商、编辑器、信息流这些场景也都有了。还原度还加了数值层：字号、间距、图标粗细对着样本量，检查时逐项断言，不光看着像。110 个案例由生成器统一产出，改了规矩整批重生成，不会新旧混在一起。

## 85 种风格长什么样

每张图都是真做出来的页面。看中哪张，记住图下的英文名，用的时候告诉 AI 就行。

|  |  |  |
|---|---|---|
| ![macOS 风格](docs/gallery/macos.jpg)<br>**macOS 风格** `macos`<br>报告、方案、分享给别人看 | ![Linear 暗色](docs/gallery/linear-dark.jpg)<br>**Linear 暗色** `linear-dark`<br>工作台、后台、每天盯着看 | ![Notion 文档风](docs/gallery/notion.jpg)<br>**Notion 文档风** `notion`<br>文档、内容多、表格多 |
| ![Stripe 商务风](docs/gallery/stripe.jpg)<br>**Stripe 商务风** `stripe`<br>仪表盘、数据报表、给别人看 | ![Windows Fluent 风](docs/gallery/fluent.jpg)<br>**Windows Fluent 风** `fluent`<br>Windows 用户、工作台 | ![Material 风](docs/gallery/material.jpg)<br>**Material 风** `material`<br>多人共用工具、上手快 |
| ![终端黑客风](docs/gallery/terminal.jpg)<br>**终端黑客风** `terminal`<br>代码、AI、实测类工具 | ![粗野主义风](docs/gallery/brutalist.jpg)<br>**粗野主义风** `brutalist`<br>封面、活动页、视觉冲击 | ![玻璃拟态风](docs/gallery/glass.jpg)<br>**玻璃拟态风** `glass`<br>首页、登录页、封面 |
| ![新拟态风](docs/gallery/neumorphism.jpg)<br>**新拟态风** `neumorphism`<br>轻量工具、柔和界面 | ![赛博朋克风](docs/gallery/cyberpunk.jpg)<br>**赛博朋克风** `cyberpunk`<br>游戏、AI 生成类、封面 | ![苹果液态玻璃风](docs/gallery/liquid-glass.jpg)<br>**苹果液态玻璃风** `liquid-glass`<br>封面、首页、卡片 |
| ![复古报纸风](docs/gallery/retro-newspaper.jpg)<br>**复古报纸风** `retro-newspaper`<br>长文、日报、内容站 | ![包豪斯风](docs/gallery/bauhaus.jpg)<br>**包豪斯风** `bauhaus`<br>封面、品牌页、艺术 | ![瑞士国际主义风](docs/gallery/swiss.jpg)<br>**瑞士国际主义风** `swiss`<br>报告、海报、网格排版 |
| ![孟菲斯风](docs/gallery/memphis.jpg)<br>**孟菲斯风** `memphis`<br>活动页、年轻化产品、封面 | ![Y2K 千禧风](docs/gallery/y2k.jpg)<br>**Y2K 千禧风** `y2k`<br>封面、社交产品、潮流 | ![蒸汽波风](docs/gallery/vaporwave.jpg)<br>**蒸汽波风** `vaporwave`<br>音乐、艺术、AI 生成类 |
| ![黏土拟态风](docs/gallery/claymorphism.jpg)<br>**黏土拟态风** `claymorphism`<br>轻量工具、生活类、可爱界面 | ![拟物化风](docs/gallery/skeuomorphism.jpg)<br>**拟物化风** `skeuomorphism`<br>怀旧、工具类、复古 | ![扁平化风](docs/gallery/flat-design.jpg)<br>**扁平化风** `flat-design`<br>后台、工具、耐看 |
| ![装饰艺术风](docs/gallery/art-deco.jpg)<br>**装饰艺术风** `art-deco`<br>品牌、高端产品、封面 | ![侘寂风](docs/gallery/wabi-sabi.jpg)<br>**侘寂风** `wabi-sabi`<br>内容、品牌、生活方式 | ![像素风](docs/gallery/pixel-art.jpg)<br>**像素风** `pixel-art`<br>游戏、极客产品、封面 |
| ![手绘涂鸦风](docs/gallery/hand-drawn.jpg)<br>**手绘涂鸦风** `hand-drawn`<br>个人品牌、newsletter、封面 | ![GPT风格](docs/gallery/chatgpt.jpg)<br>**GPT风格** `chatgpt`<br>AI产品、对话界面、工具 | ![Claude风格](docs/gallery/claude.jpg)<br>**Claude风格** `claude`<br>长文、AI产品、阅读 |
| ![Gemini风格](docs/gallery/gemini.jpg)<br>**Gemini风格** `gemini`<br>AI产品、封面、生成类工具 | ![Muse风格](docs/gallery/muse.jpg)<br>**Muse风格** `muse`<br>AI产品、个人助手、对话界面 | ![WorkBuddy风格](docs/gallery/workbuddy.jpg)<br>**WorkBuddy风格** `workbuddy`<br>AI办公、任务工作台、对话界面 |
| ![Perplexity风格](docs/gallery/perplexity.jpg)<br>**Perplexity风格** `perplexity`<br>AI搜索、研究问答、带来源的报告 | ![Grok风格](docs/gallery/grok.jpg)<br>**Grok风格** `grok`<br>AI对话、实时问答、语音与生成工具 | ![Cursor风格](docs/gallery/cursor.jpg)<br>**Cursor风格** `cursor`<br>AI编辑器、代码与Agent工作台、diff审查 |
| ![飞书风格](docs/gallery/feishu.jpg)<br>**飞书风格** `feishu`<br>协作办公、文档与多维表格、团队复盘 | ![小红书风格](docs/gallery/xiaohongshu.jpg)<br>**小红书风格** `xiaohongshu`<br>图文社区、笔记详情、种草分享 |  |

| ![DeepSeek风格](docs/gallery/deepseek.jpg)<br>**DeepSeek风格** `deepseek`<br>推理问答、长文解析、代码推导 | ![Kimi风格](docs/gallery/kimi.jpg)<br>**Kimi风格** `kimi`<br>长文档问答、深度研究、文件处理 | ![豆包风格](docs/gallery/doubao.jpg)<br>**豆包风格** `doubao`<br>日常问答、语音通话、AI创作 |
| ![通义千问风格](docs/gallery/qwen.jpg)<br>**通义千问风格** `qwen`<br>带来源问答、生活办事、思考研究 | ![Copilot风格](docs/gallery/copilot.jpg)<br>**Copilot风格** `copilot`<br>办公问答、文件总结、学习辅导 | ![Windsurf风格](docs/gallery/windsurf.jpg)<br>**Windsurf风格** `windsurf`<br>多文件改代码、终端命令审查、代码问答 |
| ![Trae风格](docs/gallery/trae.jpg)<br>**Trae风格** `trae`<br>从零建项目、中文编程问答、代码补全 | ![Lovable风格](docs/gallery/lovable.jpg)<br>**Lovable风格** `lovable`<br>一句话建站、原型发布、非技术创业 | ![v0风格](docs/gallery/v0.jpg)<br>**v0风格** `v0`<br>生成UI组件、Next.js应用、设计稿转代码 |
| ![Hugging Face风格](docs/gallery/huggingface.jpg)<br>**Hugging Face风格** `huggingface`<br>模型榜单、数据集目录、Spaces演示 | ![Midjourney风格](docs/gallery/midjourney.jpg)<br>**Midjourney风格** `midjourney`<br>AI生图画廊、提示词创作台、图片资产整理 | ![Runway风格](docs/gallery/runway.jpg)<br>**Runway风格** `runway`<br>AI视频生成台、影视分镜工作台、素材与会话管理 |
| ![Suno风格](docs/gallery/suno.jpg)<br>**Suno风格** `suno`<br>AI音乐创作台、歌曲列表与播放器、歌词风格编辑 | ![微信风格](docs/gallery/wechat.jpg)<br>**微信风格** `wechat`<br>聊天与会话列表、服务号通知卡、发现页分组列表 | ![抖音风格](docs/gallery/douyin.jpg)<br>**抖音风格** `douyin`<br>全屏短视频流、直播与评论面板、创作者数据页 |
| ![B站风格](docs/gallery/bilibili.jpg)<br>**B站风格** `bilibili`<br>视频卡网格与分区、弹幕播放页、UP主主页与动态 | ![知乎风格](docs/gallery/zhihu.jpg)<br>**知乎风格** `zhihu`<br>问答与长文阅读、热榜与话题、专栏文章页 | ![微博风格](docs/gallery/weibo.jpg)<br>**微博风格** `weibo`<br>信息流与热搜榜、超话社区页、舆情热点看板 |
| ![Instagram风格](docs/gallery/instagram.jpg)<br>**Instagram风格** `instagram`<br>图文信息流、Stories与Reels、个人主页网格 | ![X风格](docs/gallery/x.jpg)<br>**X风格** `x`<br>实时时间线、热点趋势栏、短帖与回复串 | ![YouTube风格](docs/gallery/youtube.jpg)<br>**YouTube风格** `youtube`<br>视频库、课程频道、内容发现 |
| ![Spotify风格](docs/gallery/spotify.jpg)<br>**Spotify风格** `spotify`<br>音乐播放器、播客库、媒体收藏 | ![Discord风格](docs/gallery/discord.jpg)<br>**Discord风格** `discord`<br>社区聊天、游戏社群、频道讨论 | ![Telegram风格](docs/gallery/telegram.jpg)<br>**Telegram风格** `telegram`<br>即时通讯、频道订阅、轻量聊天 |
| ![Reddit风格](docs/gallery/reddit.jpg)<br>**Reddit风格** `reddit`<br>社区论坛、帖子流、讨论串 | ![Pinterest风格](docs/gallery/pinterest.jpg)<br>**Pinterest风格** `pinterest`<br>灵感图墙、收藏画板、视觉发现 | ![钉钉风格](docs/gallery/dingtalk.jpg)<br>**钉钉风格** `dingtalk`<br>企业协作、审批考勤、工作通知 |
| ![企业微信风格](docs/gallery/wecom.jpg)<br>**企业微信风格** `wecom`<br>企业通讯、客户联系、办公消息 | ![Slack风格](docs/gallery/slack.jpg)<br>**Slack风格** `slack`<br>团队频道、话题串、工作沟通 | ![Figma风格](docs/gallery/figma.jpg)<br>**Figma风格** `figma`<br>设计编辑器、画布工具、组件库 |
| ![Canva风格](docs/gallery/canva.jpg)<br>**Canva风格** `canva`<br>海报设计、模板编辑器、社媒配图 | ![GitHub风格](docs/gallery/github.jpg)<br>**GitHub风格** `github`<br>代码仓库、开源项目页、Issue/PR列表 | ![Vercel风格](docs/gallery/vercel.jpg)<br>**Vercel风格** `vercel`<br>部署控制台、开发者落地页、项目列表 |
| ![Supabase风格](docs/gallery/supabase.jpg)<br>**Supabase风格** `supabase`<br>数据库控制台、表格编辑器、SQL工作台 | ![Airtable风格](docs/gallery/airtable.jpg)<br>**Airtable风格** `airtable`<br>多维表格、项目数据库、内容排期表 | ![Trello风格](docs/gallery/trello.jpg)<br>**Trello风格** `trello`<br>看板、任务流转、项目阶段管理 |
| ![淘宝风格](docs/gallery/taobao.jpg)<br>**淘宝风格** `taobao`<br>电商首页、商品信息流、促销活动页 | ![京东风格](docs/gallery/jd.jpg)<br>**京东风格** `jd`<br>电商首页、秒杀活动、3C商品列表 | ![拼多多风格](docs/gallery/pinduoduo.jpg)<br>**拼多多风格** `pinduoduo`<br>低价商品流、补贴活动页、拼单页面 |
| ![Amazon风格](docs/gallery/amazon.jpg)<br>**Amazon风格** `amazon`<br>电商商城、商品搜索结果、品类货架 | ![Shopify风格](docs/gallery/shopify.jpg)<br>**Shopify风格** `shopify`<br>商家后台、订单管理、商品列表 | ![Netflix风格](docs/gallery/netflix.jpg)<br>**Netflix风格** `netflix`<br>影音首页、内容货架、排行榜 |
| ![iOS风格](docs/gallery/ios.jpg)<br>**iOS风格** `ios`<br>手机App、设置列表、原生感界面 | ![Ant Design风格](docs/gallery/ant-design.jpg)<br>**Ant Design风格** `ant-design`<br>企业后台、数据表格、表单系统 | ![Carbon风格](docs/gallery/carbon.jpg)<br>**Carbon风格** `carbon`<br>企业数据产品、工业后台、数据表 |
| ![Atlassian风格](docs/gallery/atlassian.jpg)<br>**Atlassian风格** `atlassian`<br>项目看板、工单系统、协作工具 | ![Polaris风格](docs/gallery/polaris.jpg)<br>**Polaris风格** `polaris`<br>组件库陈列、商家应用、资源列表 | ![Raycast风格](docs/gallery/raycast.jpg)<br>**Raycast风格** `raycast`<br>启动器、命令面板、扩展商店 |
| ![Arc风格](docs/gallery/arc.jpg)<br>**Arc风格** `arc`<br>浏览器外壳、工作空间、标签管理 | ![Obsidian风格](docs/gallery/obsidian.jpg)<br>**Obsidian风格** `obsidian`<br>知识库、双链笔记、图谱视图 |  |

一张图看全 85 种：

![85 种风格总览](docs/gallery/overview.jpg)

## 看到好设计，蒸馏成你的

做法不复杂：给 AI 一个名字、网址或截图。它先去查这个产品现在的界面长什么样，再把字号、图标大小、间距、圆角一条条量出来，写成规矩，做一个完整案例，检查通过了才入库。不是抄 logo，是把那种感觉变成以后能复用的规矩。

现在库里 GPT、Claude、Gemini、Muse、WorkBuddy、Perplexity、Grok、Cursor、飞书、小红书这 10 种，都是这样蒸馏出来的。你看中别的产品，同样一句话就行。

## 和别的技能不一样的地方

多数设计技能是给 AI 一堆好听的词，再塞几张参考图，让它自由发挥。发挥成什么样看运气：这回好看，下回换个内容就翻车，字看不清、按钮点不了、手机上乱成一团，也没人查。AI 说做完了，就是做完了。

这个技能一开始也这样。最开始那批案例，AI 偷懒偷得很明显：几种风格共用一个骨架，只换颜色就敢交；图标拿文字凑；字体只写了名字，根本没加载；检查全靠嘴说「都看过了」。打回去改，下一轮照样偷懒。

后来规矩定死了，它才糊弄不过去：

- **每种风格的规矩写成具体的**：怎么排版、用什么字体、按钮什么样、什么不能做，全写明，不留「高级感」这种词让它猜。
- **做的时候一步一步来**：看内容、定排版、做零件、上字体、做质感、画图标、加动画，每步留记录。少一步不算做完，偷懒简化在记录里看得出来。
- **做完真检查**：程序把页面打开，电脑、平板、手机三种宽度，浅色深色，都点一遍。字够不够清楚，程序算；按钮能不能点，真点；清单能不能勾，真勾。有一项不过，回去重做。

说白了，创意它随便发挥，质量不由它说了算。

## 换风格不是换颜色

同一份内容，报纸风是报头加分栏，终端风是一行行命令，侘寂风是大留白慢慢读。骨架先变，然后才是别的：

- **零件是那家的样子**：Linear 有快捷键弹出的命令框，Notion 有斜杠插入，Material 有右下角圆按钮的水波纹。而且都能真点，没有摆着看的假按钮。
- **字体和质感是真的**：该用什么字体就真加载什么字体，中文也算。玻璃要有光透过来的感觉，黏土要鼓起来，拉个渐变不算。
- **图标自己画，动画各有各的**：不拿文字和表情符号凑图标。水波纹、故障闪烁、打字机、弹簧回弹，该是哪种是哪种，时长和曲线还会逐帧采样，假装在动的过不了。

遮住名字还能认出是哪种风格，才算做到。

## 怎么用

选好风格，把内容发过去，说一句话：

```text
用 ymt-ui-style-system 的 linear-dark 风格，把这份工作台需求做成页面：<你的内容>
```

```text
用 ymt-ui-style-system 的 stripe 风格，把这份产品介绍做成落地页：<你的内容>
```

```text
用 ymt-ui-style-system 的 notion 风格，把这份文档整理成页面：<你的内容>
```

不知道选哪种就让 AI 按内容推荐。不说的话，默认 macOS 风格。

## 安装

找到你用的 AI，复制对应那段发给它就行。它自己下载、自己放好、自己检查。

### Claude Code

```text
帮我安装这个技能：https://github.com/PigeonAI-Yang/ymt-ui-style-system
把它克隆到 ~/.claude/skills/ymt-ui-style-system，确认 SKILL.md 就在这个文件夹的顶层（不要多套一层文件夹）。装完读一下 styles/registry.yaml，把 85 种风格的名字列给我，证明装好了。
```

### Codex

```text
帮我安装这个技能：https://github.com/PigeonAI-Yang/ymt-ui-style-system
把它克隆到 ~/.codex/skills/ymt-ui-style-system，确认 SKILL.md 就在这个文件夹的顶层（不要多套一层文件夹）。装完读一下 styles/registry.yaml，把 85 种风格的名字列给我，证明装好了。
```

### OpenCode

```text
帮我安装这个技能：https://github.com/PigeonAI-Yang/ymt-ui-style-system
把它克隆到 ~/.config/opencode/skills/ymt-ui-style-system，确认 SKILL.md 就在这个文件夹的顶层（不要多套一层文件夹）。装完读一下 styles/registry.yaml，把 85 种风格的名字列给我，证明装好了。
```

### Cursor

```text
帮我安装这个技能：https://github.com/PigeonAI-Yang/ymt-ui-style-system
把它克隆到 ~/.cursor/skills/ymt-ui-style-system，确认 SKILL.md 就在这个文件夹的顶层（不要多套一层文件夹）。装完读一下 styles/registry.yaml，把 85 种风格的名字列给我，证明装好了。
```

### Muse

```text
帮我安装这个技能：https://github.com/PigeonAI-Yang/ymt-ui-style-system
把它克隆到 ~/workspace/custom-skills/ymt-ui-style-system，确认 SKILL.md 就在这个文件夹的顶层（不要多套一层文件夹），并把它设为每次对话都带上。装完读一下 styles/registry.yaml，把 85 种风格的名字列给我，证明装好了。
```

### 其他 AI（通用）

很多 AI 都读同一个位置 `~/.agents/skills/`，装到这里，几个 AI 能共用一份，不用每个装一遍：

```text
帮我安装这个技能：https://github.com/PigeonAI-Yang/ymt-ui-style-system
把它克隆到 ~/.agents/skills/ymt-ui-style-system，确认 SKILL.md 就在这个文件夹的顶层（不要多套一层文件夹）。装完读一下 styles/registry.yaml，把 85 种风格的名字列给我，证明装好了。
```

### 一条命令装到多个 AI

装了 Vercel 的 skills 工具的话，一条命令能选装到好几个 AI：

```bash
npx skills add PigeonAI-Yang/ymt-ui-style-system
```

### 手动装（对照表）

想自己动手也行，就是把仓库克隆到你那个 AI 放技能的文件夹：

| AI | 放到这里 |
|---|---|
| Claude Code | `~/.claude/skills/ymt-ui-style-system` |
| Codex | `~/.codex/skills/ymt-ui-style-system` |
| OpenCode | `~/.config/opencode/skills/ymt-ui-style-system` |
| Cursor | `~/.cursor/skills/ymt-ui-style-system` |
| Muse | `~/workspace/custom-skills/ymt-ui-style-system` |
| 通用（多个 AI 共用） | `~/.agents/skills/ymt-ui-style-system` |

```bash
git clone https://github.com/PigeonAI-Yang/ymt-ui-style-system <上面对应的路径>
```

只想给某个项目用，就把技能放进项目里：Claude Code 放 `.claude/skills/`，OpenCode 放 `.opencode/skills/`，Cursor 放 `.cursor/skills/` 或 `.agents/skills/`，都放在项目根目录下。

装好没有，看一眼就知道：那个文件夹顶层有 `SKILL.md`，`styles/registry.yaml` 里能数出 85 种风格。然后重启或新开一个对话，跟 AI 说“列一下 ymt-ui-style-system 有哪些风格”，它能列出来，就是装好了。

## 想加一种新风格

1. 复制 `styles/_template.yaml`，改成你的风格名。
2. 把模板里的空填满：排版、标志性零件、字体、质感、图标、动画、什么不能做。
3. 在 `styles/registry.yaml` 里加一行。
4. 给它配上自动检查，跑一遍，全过才算加好。

不用改别的文件，现有的 85 种不受影响。想加多少加多少。

## 文件夹里都是什么

```text
SKILL.md                      AI 先读这个，里面写了做页面的规矩
README.md                     本页
llms.txt                      给 AI 看的简明说明，方便被引用推荐
docs/index.html               一键体验页：选风格复制一句话、案例入口、分享
docs/seo.md                   GitHub 描述和 topics 清单
docs/cases/                   110 个真实案例成品，索引 index.html 按场景找
docs/gallery/                 上面 85 种风格的截图
docs/brand/                   羊毛团 logo 和吉祥物咩酱
styles/registry.yaml          风格名单，85 种都在这里
styles/<style>.yaml           每种风格的详细说明，一种一个文件
styles/_template.yaml         加新风格时复制的模板
execution-state-machine.yaml  一步一步检查的流程定义
STATE_MACHINE.md              上面那个流程的人话说明
scripts/                      自动检查程序，不过关不许交付
tests/                        自动打开页面点来点去检查的程序
evidence/                     每种风格检查通过的记录
examples/                     示例
components/                   零件参考
```

## 常见问题

**AI 做的页面太丑，怎么办？**
多半不是它不会写，是你没给它规矩。这个技能把 85 种风格的排版、字体、按钮、质感都写成了明确规矩，装上之后你只管给内容、选风格。

**为什么 AI 做的页面全长一个样？**
它每次都用同一套默认审美：蓝紫渐变、圆角卡片、阴影。换颜色不算换风格，这里换的是骨架本身。

**哪些 AI 能装？**
Claude Code、Codex、OpenCode、Cursor、Muse 都能。复制上面「安装」里对应的一段话发给它就行。

**和一般设计技能有什么区别？**
一般的是给几个好听的词让 AI 自由发挥，结果看运气。这个是规矩写死、一步步留记录、做完真打开页面检查，不过关不许交。

**能做哪些页面？**
落地页、工作台、数据看板、文档、报告、长文、手机页面都行。画廊里的图只是例子，不是模板，你的内容不用长成那样。

**vibe coding 做的页面太丑，有现成的 UI 技能吗？**
有，就是这个。vibe coding 最常见的坑是功能能跑、页面没法看。装上之后 AI 按 85 种现成风格的规矩做，做完还在电脑、平板、手机三种宽度上自动检查，表格挤成一字一行、按钮点不了这类问题会被当场拦下。

**不想装，能先看看吗？**
能。[一键体验页](docs/index.html)选风格复制一句话；[案例库](docs/cases/index.html)里 110 个成品点开就能用，每种风格至少一个。

---

羊毛团维护。羊毛团是 AI 省钱情报站，聚合中转站、分享薅羊毛经验、比价优惠订阅，官网 [ymtuan.live](https://ymtuan.live)。
