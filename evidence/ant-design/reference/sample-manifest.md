# Ant Design风格 样本清单 (2026-12-19 搜集)

| 出处 | 日期 | 页面/状态与量测 |
|---|---|---|
| https://claude-design-skills.convoke.software/styles/ant-design-5 | 2026-12-19查证 | 2026-12抓取,官方token转述 |
| https://docs-image-style.ant-design.pages.dev/docs/react/customize-theme/ | 2026-12-19查证 | 2026-12抓取,主题token文档 |
| https://blog.lijovijayan.dev/blog/08-from-less-variables-to-design-tokens-in-ant-design-5/ | 2026-12-19查证 | 2026-12抓取,token算法 |

覆盖:{s['layout']}

量测:桌面 字号 对着token源:页题20px/600/1.4,正文14px/400/1.5715,表头14px/600,辅助12px;图标16px线宽分档1.6(有效1.07px比0.08≤0.09),≥24px档1.8,图标文字比16:14间距10px;间距8/16/24;侧栏208px深#001529,顶栏48px,控件高32px圆角6px,表行高54px,卡圆角8px;内容列自适应 hover#fafafa选中#e6f4ff
手机 字号 手机推定:正文14px/400/1.57,大标题20px/600,边距16px;图标18px线宽1.6(比0.08≤0.09),图标文字比18:14间距8px;顶栏48px,控件高40px,卡片圆角8px
文字密度:桌面首屏约520字(企业表密集),手机约300字,标签≤12字,说明行0-1,图标:文字比中(菜单图标+中文),留白约48%桌面/55%手机
取色:bg#f5f5f5 surface#ffffff ink#1f1f1f muted#595959 accent#0958d9 line#d9d9d9 soft#e6f4ff
图标:Ant图标语言:16px描边线宽分档(≥24px档1.8,≤22px档1.6,≤21px档1.4),方圆端点,形状=仪表盘/表格/表单/设置齿轮;菜单图标16px+14px中文;禁止蚂蚁logo冒充
缺口（标推定，不得当事实）:推定:侧栏深#001529与菜单结构按ProLayout惯例推定(源未给像素);accent小字用colorPrimaryText#0958d9保4.5,签名蓝#1677ff只给大面/圆点;发送三态推定
说明:本批以当前版结构/token文字源互证,未下载截图文件(samples为空),像素量测中无源数值已标推定。

覆盖: 桌面+手机,空态/有字态/生成中态,两个页面;缺口:无可下载真截图,文字多源互证,数值推定已标注。
