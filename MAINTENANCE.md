# GitHub 维护统一更新护栏

规矩：**加风格或发版，不许只改一处。** 下面清单逐项同步，CI 能查的自动查（`scripts/ci_check.py` 第 5 节），查不了的（仓库 About、Release 页面）手动改完在 PR 模板里勾选。漏一项不许合并/发版。

## 加一种新风格时同步

- [ ] `styles/<id>.yaml` 定义 + `styles/registry.yaml` 加一行
- [ ] `tests/styles/<id>.json` + `evidence/<id>/` 证据包，完整检查门过
- [ ] `docs/gallery/<id>.jpg` 单图（真截图裁切）
- [ ] `docs/gallery/overview.jpg` 总览图重拼：全部风格、中文标签可读（拼图前确认字体已加载，不许口口乱码），打开看过
- [ ] `README.md` + `README.en.md`：风格数（徽章/标题/正文/安装提示词/FAQ 全部）、画廊表加格、总览图说明
- [ ] `llms.txt`：风格数 + 名单加新风格
- [ ] `docs/seo.md`：About 描述里的风格数；topics 需要时增删（≤20）
- [ ] 仓库 About 描述手动同步（GitHub 页面改，CI 查不了，PR 里勾选确认）
- [ ] `CHANGELOG.md`「未发布」加一行
- [ ] 门面图 `docs/showcase/` 三张用 `python3 scripts/make_showcase.py` 重生成（不许手拼）：一点点圆角（≤4px）只切卡片底、截图内缩安全边距 ≥12px 不许圆角切字；三场景真尺寸——工作台/网站桌面 1180 横图、App 手机 390 竖图，标注与来源一致；中文标签可读无口口，打开三张图并放大看边缘确认无切字；README 中英文第一屏都引用（CI 查存在+引用+`scripts/check_showcase.py` 护栏）

## 发版时同步

- [ ] `VERSION` 改新版本号
- [ ] `CHANGELOG.md`：「未发布」改成 `## x.y.z - 日期` 并写清亮点
- [ ] `README.md` + `README.en.md`：「vX.Y.Z 更新亮点 / What's new」更新为本版卖点（先讲新版新东西，不讲旧的）
- [ ] 风格数/画廊/overview/llms/About 与本版一致（同上清单）
- [ ] 案例数一致：README 中英文、llms.txt、docs/seo.md、docs/index.html、SKILL.md 写的案例数与 `docs/cases/` 实际成品数一致（当前 60 个，35 种风格每种至少一个），6 个旗舰案例链接在双 README 与体验页保留
- [ ] GitHub Release：tag `vx.y.z` 指向 main 最新，标题+说明中文强钩子，标 Latest
- [ ] topics 复查：新能力（如蒸馏）有没有对应词，没有就换掉最不重要的

## CI 自动查什么（ci_check.py 第 5 节）

1. 风格数一致：registry 数量 = README 中英文、llms.txt、docs/seo.md 里写的数字（历史叙述行除外，须带「最开始/started out」标记）。
2. 画廊引用：每种风格单图存在且被中英文 README 引用，overview 存在且被引用，无多余图片。
3. llms.txt 名单含全部风格 id。
4. 版本一致：VERSION = CHANGELOG 最新版本标题 = README 中英文更新亮点版本号。
5. docs/seo.md About 含当前风格数，topics 非空且 ≤20。
6. 门面图护栏（check_showcase.py 按 showcase.json 清单查）：圆角 ≤4px、截图安全边距 ≥12px、面板不贴画布边、截图不变形、App 必须是手机竖图/工作台网站必须是桌面横图、图片实际尺寸与清单一致。

7. 传播面护栏（check_growth.py）：一键体验页 docs/index.html 齐全自包含含全部风格、README 中英文首屏体验/案例/安装/分享导航、30 秒通用安装话术、分享入口、llms 一键体验段、README 相对链接不断。
8. 表格规则：每种风格定义含 `table_rules`（列宽下限 180/96/72、横滚保宽、平板侧栏收起、手机带标签卡片），checker 对全部风格强制；证据包含三档目检留痕 `deliver.visual_inspection` 与 `table-layout-*` 通过记录。

CI 查不了的：仓库 About 实际文字、Release 是否已发、overview 图里标签是否乱码——靠上面清单 + PR 模板勾选 + 打开图看一眼，不许跳过。
