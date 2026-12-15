## 这次改了什么

<!-- 一句话说清：改了哪个风格/哪份文件，改成什么样 -->

## 为什么改

<!-- 出了什么问题，或者想解决什么。关联的 Issue 写 #编号 -->

## 怎么验的

- [ ] 本地跑了 `python3 scripts/ci_check.py`，通过
- [ ] 改了某个风格：本地带截图跑了完整检查门
      `python3 scripts/check_state_machine.py --style <风格> --evidence evidence/<风格>/evidence.json`，退出码 0
- [ ] 改了案例页面：跑了前端测试 `node tests/run.mjs --style <风格>`，全过
- [ ] 三种宽度（电脑 1180 / 平板 768 / 手机 390）都打开看过，没截断、没遮挡
- [ ] 没验到的写在这里，不许藏着：

## 统一更新（加风格/发版必填，见 MAINTENANCE.md）

- [ ] README 中英文：风格数、画廊、更新亮点已同步
- [ ] 画廊单图 + overview 总览图已更新（中文标签可读、无口口）
- [ ] 门面图三张已重生成并放大看过边缘：一点点圆角（≤4px）不切字、App 是手机竖图、工作台/网站是桌面横图（check_showcase.py 过）
- [ ] llms.txt、docs/seo.md（About 描述/topics）已同步，仓库 About 已手动改
- [ ] VERSION / CHANGELOG / Release 版本一致

## 更新日志

- [ ] 已在 `CHANGELOG.md` 的「未发布」下面加了一行

<!-- 检查不过不能合并。CI 红了先修，不要绕过。 -->
