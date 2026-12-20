# iOS风格 样本清单 (2026-12-19 搜集)

| 出处 | 日期 | 页面/状态与量测 |
|---|---|---|
| https://github.com/apupsis/saglitzdesign-mcp/blob/HEAD/knowledge/design-languages/apple-hig-liquid-glass.md | 2026-12-19查证 | 2026-07-08更新,HIG数值整理 |
| https://saglitz.com/design/apple-hig-liquid-glass | 2026-12-19查证 | 2026-12抓取,玻璃层规则 |
| https://skillmd.com/skills/jpoindexter/ios26-hig-patterns | 2026-12-19查证 | 2026-12抓取,底栏行为 |

覆盖:{s['layout']}

量测:桌面 字号 对着HIG量测:大标题34px/700/1.2,正文17px/400/1.3,次文15px,脚注13px,底栏标签11px;图标25px线宽分档2.0(有效1.67px比0.08≤0.09),≤22px档1.8,图标文字比25:11间距4px;间距8/16/21/34;手机列390px,分组卡圆角16px内缩16px行高52px,底栏胶囊高64px内缩21px,开关51x31px;hover无(触控)选中#e9e9ee
手机 字号 同桌面档(原生移动):正文17px/400/1.3,大标题34px/700,边距16px;图标25px线宽1.8(比0.08≤0.09),图标文字比25:11间距4px;底栏胶囊高64px内缩21px,触控≥44px
文字密度:首屏约160字(列表标签为主),标签≤14字,说明行0-1(分组脚注),图标:文字比高(彩色图标块+1词),留白约62%
取色:bg#f2f2f7 surface#ffffff ink#000000 muted#59595e accent#0060d6 line#d9d9de soft#e9e9ee
图标:iOS图标语言:SF Symbols式填充/描边混用,线宽随字重分档(≥24px档2.0,≤22px档1.8,≤21px档1.6),圆端,形状=齿轮/铃铛/月亮专注/放大镜;列表图标为彩色圆角块白字形;禁止Apple logo冒充
缺口（标推定，不得当事实）:推定:蓝#007aff白字对比不足4.5,案例accent加深至#0060d6并注明;玻璃折射以backdrop-filter+高光边近似推定;桌面档为手机壳居中推定
说明:本批以当前版结构/token文字源互证,未下载截图文件(samples为空),像素量测中无源数值已标推定。

覆盖: 桌面+手机,空态/有字态/生成中态,两个页面;缺口:无可下载真截图,文字多源互证,数值推定已标注。
