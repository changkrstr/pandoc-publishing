# TikZ 先出图后插入(tikz2png)

## 指定样式(用户偏好,必遵守)

直角矩形(禁 rounded corners)、黑白灰阶(禁彩色)、高对比(黑字白底)、紧凑(inner sep 4pt,
node distance 6mm, \small 字号)。灰阶语义:box 白底 0.8pt 细框(普通)、core 黑!6 灰底
1.1pt 粗框(核心)、warn 黑!8(警告/瓶颈)、concl 黑!12(结论)、dec 白底菱形(判断)。
线条 draw=black!70, 0.7pt。这种风格与论文手工绘制图一致;间距"舒适均匀"反而像 AI 生成。
样式模板单一来源:`scripts/tikz_core.py`(tikz2png/tikzprev 共用),与
`templates/tikz-flowchart.tex` 同源。详见 `templates/tikz-style.md`。

坑:standalone 页面尺寸自动适应内容;`-{Stealth}` 箭头需要 `arrows.meta` 库;中文必须
`ctex` + xelatex 编译(不能 pdflatex)。

## 写作与出图

md 里写 TikZ 代码块 → `tikz2png` 一次编译出 PNG 并把代码块替换为标准图片语法 → 之后编译
文档**不需要任何 filter**。

````markdown
```{.tikz #fig:flow caption="调度流程" width=80% dpi=300}
\node[box] (A) {呼叫到达};
\node[dec, right=of A] (B) {有空闲车？};
\draw[arrow] (A) -- (B);
```
````

属性:`#fig:id` 必填(crossref 前缀)、`caption` 必填(否则无图题)、`width` 透传给图片语法、
`dpi` 默认 300。

```bash
tikz2png.sh paper.md            # 全部代码块 → tikz_src/fig_<id>.tex + figs/fig_<id>.png,
                                # md 中代码块替换为: ![调度流程](figs/fig_flow.png){#fig:flow width=80%}
tikz2png.sh paper.md fig:flow   # 只处理一张
tikz2png.sh paper.md --keep     # 只渲染不替换 md(预览图片语法)
tikz2png.sh paper.md --regen    # 改完 tikz_src/*.tex 后重编译全部 PNG(不改 md)
```

之后编译:`md2paper.sh paper.md`(纯 pandoc + crossref,无 filter)。

机制:代码块 → 导出独立源文件 `tikz_src/fig_<id>.tex`(完整 standalone;黑白直角样式由
tikz_core.py 提供,单一来源)→ xelatex 编译 → pymupdf 转 PNG → md 中代码块替换为图片语法
(独立成段,crossref 正常编号)。编译失败保留代码块并报警,不中断。

改图工作流(与 mermaid 的 mmd/ 源文件模式对齐):
1. 编辑 `tikz_src/fig_x.tex` → `tikz2png.sh paper.md --regen`(或 `fig:x --regen`)刷新 PNG,md 不用动;
2. 预览:`tikzprev.sh paper.md fig:x -w`(从 md 代码块提取渲染;源文件模式直接看 figs/fig_x.png);
3. 快速调试:改代码 → `tikzprev.sh paper.md fig:x` → pymupdf 裁剪放大看 PNG。

单图即时预览:`tikzprev.sh <md> [fig-id] [-w]` 从 md 提取指定 `#fig:id` 的 tikz 代码块,经
tikz_core 独立编译(xelatex+pymupdf,不经过 pandoc),浏览器打开自动刷新预览页(每秒重载 PNG);
`-w` watch 模式,md 保存后自动重渲染。预览文件在 %TEMP%/tikzprev/,不污染论文目录。

## 折线穿节点坑(实测)

`\draw (E) |- (G)` 的折线中间拐点不避让节点——TikZ 只在路径终点自动截断到边界,若拐点
(垂直/水平段)落在目标节点范围内,线条会直接从节点内部穿过(视觉上"线穿节点")。修法:
显式用边界锚点收尾,如 `(E.north) |- (G.south)`(折线在节点范围外拐弯、从底部进入)、
`(H.north) -| (G.south)`;或重新布局保证拐点在节点范围外。

**截断落点(可预测,实测)**:连线到节点时按**路径方向**截断到边界**第一个交点**,不是锚点
本身——斜线 `(E.east) -- (G.south)` 实际落在 G 左下角(斜线先碰到左边界),垂直线才落在
G.south 正中心。利用:①不同方向线写同一锚点不会重叠(斜线落左角、垂直线落中心,天然错开);
②设计汇入线时心算路径方向与矩形四条边的最近交点即可预知落点。

**斜线连接可行**:不同排节点用 `--` 斜线直连,只要直线不穿过节点区域就是干净的(用户实测
接受 `(D) -- (E)`、`(E.east) -- (G.south)` 斜线方案),不必强求全部折线;`--` 两端自动用
border anchor(边界最近点),不会从中心穿出。

## 流程调试方法(实测有效)

1. **心算坐标关系**:节点用 positioning 定位后,估算各节点 x/y 范围(汉字 ~10pt/字、\small 下
   ~9pt),检查连线拐点是否落在节点范围内——贴边/穿节点大多能直接算出来。
2. **路径显式化**:`--` 直连、`-|`/`|-` 折线、`(A.x |- B.y)` 精确交点。怀疑某条线有问题时,
   用 `(A.east) -- (A.east |- B.north) -- (B.north)` 手工拆成两段,拐点完全可控。
3. **二分注释**:一次注释一半 \draw,渲染后看哪半有问题。
4. **放大检查**:standalone 编译出 PDF 后 pymupdf 高倍放大裁剪看细节(300-500dpi)。
5. **编译日志**:Overfull/Underfull 提示、`!` 开头的错误行是硬错误;`Extra }` 通常是旧 .aux
   与 tex 不匹配,删 .aux 重编。
6. **多线汇入同一锚点会重叠**:几条线进同一节点时用不同边界锚点错开(如 G.south /
   G.south west / G.south east),或把源节点移到目标正下方直接垂直连(`below=of` 后
   `(E.north) -- (G.south)` 最干净)。
7. **线贴节点底边**:折线水平段与目标同高时,若源节点位于另一节点正下方,水平段会贴着该节点
   底边——把源节点移走(如 below=of 目标)彻底解决。

## 表格溢出与列宽(实测)

- pandoc 按 pipe table 分隔线 `---` 的长度比例分配 LaTeX 列宽——等长分隔线 = 等宽列(长内容
  列会挤)。修法:分隔线按需加长,如 `|:------|:------------------|` 让第二列更宽。
- p 列只在空格处断行:无空格长 token(如 `S1+S2+S3+S4+S5+S6`)会溢出重叠。修法:内容加
  断行空格(`S1 + S2 + S3 + S4 + S5 + S6`)。
- 列数太多(10 列)怎么调都挤时**转置表格**:指标为行、方案为列,列数骤减后每列宽裕;方案列名
  可缩写为"方案一~五",表下紧跟一行 `**注：**方案一为…;方案二为…` 说明含义。
- 页底 figure 溢出:浮动图放页面底部时图题可能被挤出页面(caption 消失)。修法:latex-header.tex
  加 `\usepackage{float}` + `\floatplacement{figure}{H}` 强制就地。
- 引用前缀坑(再次强调):`@fig:x` 前手写"图/表"→ crossref 自动加前缀变成"图 图 9";汉字紧贴
  `@fig:x`(无空格)→ crossref 不识别,整条引用原样残留。两种都要避免。
