# 执行状态机（人类可读摘要）

权威机检定义：`execution-state-machine.yaml`。每种风格的专属输入/输出契约在
`styles/<name>.yaml` 的 `execution.states` 里；新风格照 `styles/_template.yaml` 的
`execution` 段填写。SKILL.md 的 “Execution state machine” 章节是执行入口。

## 为什么要状态机

2026-12-14 审计证明：没有状态机时，执行会跳步简化——同一骨架换色、文字凑图标、
字体只写名不加载、材质渐变冒充、只查数值不查遮名辨识，还能宣称完成。
状态机把每一步变成硬门：**没有输出证据，不得进入下一状态；简化在归属状态
直接判定失败，经 fix_loop 回退重做并重跑下游。**

## 实例规则

- 一次一个风格实例（registry 中的一个 name），不批量、不抽查推断整套。
- 证据落在 `evidence/<style>/` 或在交付报告中逐状态命名；缺一条证据记录 = 该状态没跑。
- 每状态证据记录含：state、style、inputs_used、outputs_produced、verdict(pass/fail)、
  checked_at_widths；fail 必须写回退到哪个状态。

## 状态流

```
intake → brief → reference → layout → components → typography → material
→ icons → motion → render → contrast_audit → signature_check → deliver
任一硬门失败 → fix_loop → 回退归属状态 → 重跑该状态及全部下游
```

| 状态 | 输入 | 输出（证据） | 简化即失败 |
|---|---|---|---|
| intake | 完整内容、唯一风格、定义文件全文 | intake_record（风格/章节清单/字数或哈希/交付面） | 先删内容成样例、多风格批量、没读定义 |
| brief | intake_record、best_for、donts | 六件事简报（含三档与验收办法） | 只有风格名、形容词代替 token |
| reference | original_reference、reference_source（查证来源/日期，新风格必填）、design_tokens（数值必填）、acceptance | 每条原版特征的落点映射、易混邻居区别 | 凭印象画旧版界面、无查证来源、design_tokens 只有氛围词没有数值、特征无落点 |
| layout | signature_layout、table_rules | 1180/768/390 自有版式规格、与共享骨架差异、表格列宽下限/横滚/平板侧栏收起/手机带标签卡片 | 同一 DOM 换色、通用药丸导航、悬浮遮挡、多列表格挤成一字一行 |
| components | signature_components、components | 组件清单与状态、标志性组件真实交互证明 | 标志性组件缺席、死按钮、死清单 |
| typography | display/font/mono/loading/chinese | 字体真加载证据、中文可区分证据 | 只写字体名不加载、中文全回落同一字体 |
| material | material、背景/面/阴影 token | 材质具体做法、截图可辨部位 | 渐变+阴影+模糊冒充纹理/折射/体积 |
| icons | icon_system | 逐位置 SVG 图标清单（本风格语言） | 文字/emoji 图标、一套符号改线宽、小尺寸图标线宽不分档显粗（线宽/字形比超上限） |
| motion | motion.signature 与动效 token | 动效清单、reduced-motion 证据、逐帧采样 motion-samples.json（时长/曲线/过冲/中间位置）、交互状态矩阵、性能长帧、回归基线（全部29种强制） | 同一 fade-in 改名复用、声明transition没真动、声明状态无可测差异 |
| render | 前序全部输出、tokens、donts | 1180/768/390 截图、交互实操日志、类名生效证明、三档目检留痕 visual_inspection | 只看代码、抽查推断、样式块失效、截图只拍不看 |
| contrast_audit | 三档截图、tokens | 脚本对比度报告，failing_groups=0 | 肉眼代替脚本、白字压白卡 |
| signature_check | reference 清单、acceptance、donts | 遮名辨识结论、邻居区分、donts 逐条核查 | 数值过但认不出/撞脸、标志层缺席 |
| fix_loop | 任一 fail 证据 | fix_record（失败状态/根因/改动/重跑状态） | 跳过失败状态、只补下游不修归属状态 |
| deliver | 全部状态 pass 证据 | 交付证据包全清单、未验项明说 | 缺状态宣称完成、暗示未验已验 |

每状态的进入条件、退出/通过条件、失败回退目标与硬门标记，以
`execution-state-machine.yaml` 中对应状态的 `entry` / `exit_pass` / `fail_to` /
`hard_gate` 字段为准。

## 每种风格的输入/输出怎么定义

通用状态流只定骨架；**具体值由每个风格的 `execution.states` 给**。例如：

- 终端 `layout.in` 是“全宽终端窗、命令与输出流而非卡片墙”，`components.out`
  要求命令回显、闪烁光标、ASCII 条形的交互证明；
- 玻璃拟态 `material.in` 是色球垫底+霜面折射，`contrast_audit.out` 要求
  亮色球上白字在实际合成背景上 ≥4.5:1 的脚本报告；
- 像素风 `typography.in` 是 Press Start 2P+VT323 真加载且中文局限明说，
  `icons.out` 要求像素块拼的 SVG 清单。

检查器规则：某状态输出若不引用本风格契约的具体值、或与其它风格输出文本雷同
（版式/组件/字体/材质/图标/动效任一），按同一骨架换色判定失败。交付缺三档
截图、对比度报告、遮名结论任一，视为未完成。

## 检查脚本（强制交付门）

状态机不是只靠自觉的规则：交付前必须运行检查脚本且退出码为 0，否则不得交付、
不得宣称完成。

```bash
# 入口：为本次唯一风格生成证据包模板
python3 scripts/check_state_machine.py --init <style> --out evidence/<style>/evidence.json
# 逐状态填真实证据（三档截图存为文件、对比度报告、遮名结论、fix记录、未验项）
# 交付门：
python3 scripts/check_state_machine.py --style <style> --evidence evidence/<style>/evidence.json
echo $?   # 必须为 0
```

脚本校验：14 状态齐全且顺序正确、每状态 verdict=pass、inputs/outputs 非空且
引用本风格 `execution` 契约具体值（占位/模板/复制空话判定失败）、证据文件存在
且非空、render 三档 1180/768/390 截图齐全、交互日志存在、对比度
`failing_groups=0` 且 `min_ratio>=4.5`、遮名与邻居结论、donts 逐条核查、
fix_records 结构完整、未验项明说。任一不合格退出码非 0，并列出失败状态与
应经 fix_loop 回退的归属状态；修完重跑归属状态及全部下游，再重新运行脚本。

证据包为 JSON，格式见脚本 `--help` 与文件头注释；路径相对证据文件所在目录解析。
脚本无第三方依赖（证据 JSON 用标准库；风格契约优先 PyYAML，无则文本回退提取）。

诚实边界：脚本是 skill 工作流内的硬门，靠 agent 实际运行并在交付报告中引用其
PASS 输出来强制；它不是系统层拦截器，agent 若根本不运行它，系统不会自动拦下
工具调用。因此“交付报告没有检查脚本 PASS 行”本身即视为未完成。


## 前端测试用例（强制，测试去跑而不是人去看）

手动打开看会漏（对比度、截断、死控件都漏过）。每个风格交付前必须跑前端
测试套件，测试全过才许交付：

```bash
cd tests && npm install   # 首次；playwright-core + 系统 Chromium，不下载浏览器
node run.mjs --style <style>   # 退出码 0 = 全部用例通过
```

用例覆盖必须验清单并映射状态：三档 1180/768/390 × 深浅截图无溢出/截断/
遮挡、手机自动切档、触控宽高双维均 ≥44px（只验高度会放过 36x44，render）；12 章完整（intake）；标志性
元素（signature_check/components/layout）；SVG 图标（icons）；字体真加载
（typography）；材质 backdrop-filter（material）；清单/搜索/无结果/窗口
按钮/复制到剪贴板（components）；悬停+键盘聚焦、弹簧/选中蓝底动画过程逐帧采样（真实切换章节+rAF采样transform，多个中间位置含过冲/回落、单调趋近、终态对齐，原始采样存 spring-samples.json；动画过程可自动化，不得列为可豁免未验项，不得用终态冒充过程，motion）；脚本对比度
审计 ≥4.5:1（contrast_audit）；表格护栏 table-layout-1180/768/390（竖字单排判失败、文本列<72px失败、数据行高>96px失败、输入框/按钮遮挡失败、手机带标签卡片且第一行数据可见）+table-icons-cross-tier（表格图标跨档消失失败）+mobile-top-bottom-bar（手机侧边栏变顶部栏+底部栏）+floating-bubble-overflow-390（悬浮气泡长文字不超出气泡，29种强制），全部29种强制。每风格专属选择器在 `tests/styles/<style>.json`，
通用用例复用；没有配置的风格测不了，也就过不了门。

失败用例指出回退的归属状态，经 fix_loop 修页面后重跑；不许改测试迁就
页面，测试本身写错才改并在报告说明。检查脚本要求证据包
`deliver.test_results` 指向 failed=0 的 `test-results.json`；
`unchecked_items` 每项必须有用户豁免记录
`deliver.waivers[{item,waived_by,reason}]`，且只有可豁免项（真机
Safari/iOS/Android 渲染、无真实等价的字体子集、权限禁止的剪贴板读回）
可豁免。动画过程、触控宽度等可自动化的必须验项不得列豁免。必须验的由 agent 跑测试验，不让用户帮验。

站立豁免（Yang，2026-12-14）：Yang 原话“OK OK，以后这种都是豁免掉了哈”
“这两项我豁免，macOS 过门”。同类可豁免项——真机 Safari/iOS/Android
渲染（含云端验不了的真机毛玻璃/容器查询）、自动化过程采样之外的
动画逐帧截图——已站立豁免（动画过程能自动采样的，如 macOS 弹簧，
采样属必须验、不豁免）：以后自动记入
`deliver.waivers[{item,waived_by:"Yang",reason,date}]` 并引用本条，
不再逐个问 Yang。站立豁免只覆盖这一类可豁免项；前端测试能跑的必须验
清单（三档×深浅、对比度、交互、剪贴板写入、悬停/聚焦、字体真加载、
SVG 图标、标志性元素、无截断/遮挡/溢出、完整内容）不豁免，未验或
失败必须过不了门、经 fix_loop 回退。

## 新风格强制项（2026-12-15 升级，老25种 grandfather）

扩展任何新风格（尤其品牌风，如 WorkBuddy）只靠本技能也要到同一颗粒度：
1. **先查最新界面**：reference 状态必须有 `reference_source`（出处+查证日期），凭记忆画旧版 = reference 失败。
2. **设计数值分档必填**：`design_tokens: {desktop, mobile}` 两套数值，禁止桌面缩放手机；写清字号/字重/行高、图标尺寸与比例、间距、圆角边框、线宽/填充、颜色层级、hover/selected，对话类另写输入框高/圆角、发送钮视觉直径+命中区+箭头。mobile 硬区间：正文15–16px、大标题≤28px、行高≥1.6、边距14–20px、输入框高48–72px、图标钮视觉≤40px命中≥44px。
3. **数值真生效**：`numericChecks` 必须含 send-diameter/composer-height/mobile-body-font/arrow-icon 四类并在390实测；检查脚本校验 design_tokens 分档完整性+mobile数值区间+numericChecks种类与通过记录。
老 25 种在检查脚本 GRANDFATHERED 名单内，不追溯、不破坏 CI；名单外新风格一律强制。

图标线宽随尺寸自适应分档（2026-12-15 Muse右上角电话/礼物教训：28px盒内字形仅18px+线宽2.2有效2.57px、线宽/字形比0.14，小尺寸显粗）：自适应不只是缩放尺寸——渲染尺寸越小，线宽档位越细，且字形要占满网格（约19-20/24单位），禁止小字形配粗线、禁止靠缩放凑小图标。量测与定义必须写清每档：渲染px→24网格线宽→有效线宽（线宽/网格×渲染）→线宽/字形比及上限（Muse样本比0.07-0.086，上限0.09；分档≥24px:1.5、≤22px:1.35、预览≤21px:1.3）。`numericChecks` 必须含 `icon-stroke-ratio` 断言（实测渲染宽/字形bbox/有效线宽/比例上限，muse起新风格强制，老风格grandfather），checker校验 measurement/icon_system 写明线宽分档+比例上限。

蒸馏严肃查证+样本搜集（2026-12-15）：蒸馏前全网搜集真界面样本（官网产品图/应用商店/官方发布帖/媒体实拍/用户晒图/更新日志/截图库），清单 sample-manifest.md 每张出处+日期+版本判断、旧版剔除理由；数量门槛桌面+手机、空/有字/生成中、两个不同页面，凑不齐标缺口请用户截图或推定降级且不许开始；图标量线宽+尺寸+图标文字比例、禁缩放凑小图标显粗，案例与样本并排比图标粗细，测试断言线宽区间；checker 强制清单/数量/出处（muse 起，老风格 grandfather）。

文字克制（2026-12-17 杨批评，全部29种强制）：原版靠图标/交互/习惯传意，不写字解释功能；每种定义含 `text_restraint`（按原版性格分档：极疏/克制/中密/密·正文，首屏字数预算桌面1180/手机390、标签/按钮/卡片描述上限、说明段上限、图标代替文字、留白下限），蒸馏量测 `reference_evidence.measurement` 必含原版文字密度（首屏可见字数/标签长度/说明行数/图标:文字比/留白占比，muse起checker强制）；`text-restraint-1180/390` 按本风格预算量案例首屏（字数/长说明块/超长标签/元解释/留白），checker 强制字段关键词+新测试id。过渡规则写明：2026-12-17前旧 test-results 缺新id只打印 WARNING（未量测，不假装通过），此后新跑缺id直接失败，逐风格重跑 tests 即纳入。docs/cases 六案另有 `scripts/check_text_restraint.py`（分场景字数预算+元解释黑名单）接入 ci_check。

表格规则+目检留痕（2026-12-16，全部29种强制，无grandfather）：每种风格定义含 `table_rules`（标题列≥180/文本列≥96/短字段≥72、横滚保列宽不许压列、平板侧栏收成图标栏、手机带字段标签卡片只藏thead不藏第一行）；checker 校验 table_rules 数值与关键词、test-results 含 table-layout-1180/768/390 与 table-icons-cross-tier 通过记录、`deliver.visual_inspection` 三档逐张打开看过（verdict+notes）。测试全绿不能代替人眼，截图只拍不看=render失败。
