# ymt-ui-style-system

**内容随便给，风格随便换。**

Give an AI your content and a style. It builds the page in that style — layout, components, typography, material, icons and motion included.

落地页、工作台、数据看板、文档、报告、长文、移动端页面、活动封面都可以。这不是某一种页面的模板，而是一套给 AI 用的 UI 风格渲染层：你的内容是什么结构，页面就长成什么结构，风格决定它怎么排、用什么组件、什么字体、什么材质、怎么动。

现有 25 种风格，可无限扩展：加一种新风格，只需加一个风格定义文件和一行注册表。

## 25 种风格长什么样

下面每一张都是真实案例截图，图下是风格名和 id。选中哪张，就用哪个 id。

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
| ![手绘涂鸦风](docs/gallery/hand-drawn.jpg)<br>**手绘涂鸦风** `hand-drawn`<br>个人品牌、newsletter、封面 |  |  |

一张图看全 25 种：

![25 种风格总览](docs/gallery/overview.jpg)

## 怎么用

三步：选风格 → 给内容 → 把下面任意一句发给你的 AI。

```text
用 ymt-ui-style-system 的 linear-dark 风格，把这份工作台需求做成页面：<你的内容>
```

```text
用 ymt-ui-style-system 的 stripe 风格，把这份产品介绍做成落地页：<你的内容>
```

```text
用 ymt-ui-style-system 的 notion 风格，把这份文档整理成页面：<你的内容>
```

```text
用 ymt-ui-style-system 的 retro-newspaper 风格，把这篇文章做成长文页：<你的内容>
```

不知道选哪种，就只给内容，让 AI 按用途推荐；没指定时默认 macOS 风格。

## 风格不是换色

每种风格有自己的一整套标志性层，遮住名字也认得出来：

- **版式结构**：同一份内容，在报纸风是刊头加分栏，在终端风是命令流，在侘寂风是单栏慢读，在装饰艺术风是对称轴构图。结构本身就变，不是同一骨架换颜色。
- **标志性组件**：Linear 的命令面板、Notion 的斜杠插入块、Material 的悬浮按钮加涟漪、终端可打的命令、像素游戏菜单、手绘便利贴……而且真的能点、能用，没有摆设按钮。
- **字体真加载**：每种风格的展示字体、正文字体和中文对应字体都实际加载，不写个名字就完事。
- **材质真做**：玻璃要有光斑可折射，拟物要有皮革金属纹理，黏土要有体积高光，新拟态是同色凸凹双阴影。渐变加阴影糊弄不过去。
- **图标成体系**：每种风格有自己的 SVG 图标语言，不用文字和 emoji 冒充图标。
- **动效各不同**：涟漪、故障、打字、弹簧形变、硬切、慢淡入……不是一种淡入改 25 个名字。

## 质量门：过不了就不交付

这个 skill 内置执行状态机和前端测试，AI 不能凭感觉说「做完了」：

- 每种风格逐个执行，从理解内容、定版式、做组件，到渲染、对比度审计、遮名辨认检查，每一步都要留证据，缺一步不算完成。
- 桌面、平板、手机三档宽度，深色浅色都真打开检查：不遮挡、不截断、不横向溢出，手机触控目标够大。
- 文字对比度用脚本算，低于 4.5:1 的一组都不许留。
- 交互真点一遍：按钮、清单、复制、宽度切换，点不动就是没做完。
- 检查脚本退出码不是 0，就不许交付。

## 加一种新风格

1. 复制 `styles/_template.yaml`，改名为你的风格。
2. 把每个字段填满：版式、标志性组件、字体与加载方式、材质、图标、动效、设计令牌、禁忌项、验收标准，以及状态机每一步的输入输出。
3. 在 `styles/registry.yaml` 加一行。
4. 给它写一份测试配置，跑一遍状态机和前端测试，过门才算加好。

不用改 `SKILL.md`，也不用动已有的风格文件。

## 目录结构

```text
SKILL.md                      skill 主说明，AI 先读这个
README.md                     本页
docs/gallery/                 25 种风格案例图和总览图
styles/registry.yaml          风格注册表，25 种风格都在这里
styles/<style>.yaml           每种风格的完整定义
styles/_template.yaml         新风格模板
execution-state-machine.yaml  执行状态机定义
STATE_MACHINE.md              状态机说明
scripts/                      检查脚本，不过门不交付
tests/                        前端自动化测试
evidence/                     每种风格的交付证据记录
examples/                     示例
components/                   组件参考
```

## 案例只是例子

上面画廊里的案例只是演示，不是模板。你的内容不用长成案例的样子——换成落地页、工作台、看板或任何结构，风格照样套得上。
