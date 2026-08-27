# TikZ 样式规范(直角 / 黑白灰阶 / 高对比 / 紧凑,去 AI 味)

单一来源在 `scripts/tikz_core.py`(tikz2png/tikzprev 共用),与 `templates/tikz-flowchart.tex`
同源。本文件是可手动粘贴的样式参考,用于直接改 `tikz_src/*.tex` 或 `tikz-flowchart.tex`。

用户偏好(必遵守):直角矩形(禁 rounded corners)、黑白灰阶(禁彩色)、高对比(黑字白底)、
紧凑。间距"舒适均匀"反而像 AI 生成。

- 紧凑设置:`inner sep=4pt`,`node distance=6mm`,字号 `\small`
- 箭头:`\draw[->]` 或定义 `arrow/.style={->,draw=black!70,thick}`,需 `-{Stealth}` 时加
  `arrows.meta` 库
- 线条:`draw=black!70, line width=0.7pt`

灰阶语义(节点样式):

| 样式名 | 含义 | 画法 |
|---|---|---|
| `box` | 普通 | 白底,0.8pt 细黑框 |
| `core` | 核心任务 | 黑!6 灰底,1.1pt 粗黑框 |
| `warn` | 警告/瓶颈 | 黑!8 灰底 |
| `concl` | 结论 | 黑!12 灰底 |
| `dec` | 判断(菱形) | 白底,`diamond`/`aspect` 菱形 |

示例(在 `tikzpicture` 环境内):

```latex
\tikzset{
  box/.style={rectangle, draw=black!80, line width=0.8pt, inner sep=4pt,
              font=\small, minimum height=8mm},
  core/.style={rectangle, draw=black, line width=1.1pt, fill=black!6,
               inner sep=4pt, font=\small, minimum height=8mm},
  warn/.style={rectangle, draw=black, fill=black!8, inner sep=4pt, font=\small},
  concl/.style={rectangle, draw=black, fill=black!12, inner sep=4pt, font=\small},
  dec/.style={diamond, draw=black!80, line width=0.8pt, inner sep=3pt,
              aspect=2, font=\small},
  arrow/.style={->, draw=black!70, line width=0.7pt}
}
\node[box] (A) {呼叫到达};
\node[dec, right=6mm of A] (B) {有空闲车？};
\draw[arrow] (A) -- (B);
```

锚点截断要点(实测):连线按**路径方向**截断到边界第一个交点,非锚点本身。斜线 `(E.east) --
(G.south)` 落在 G 左下角,垂直线落 G.south 中心;`--` 两端自动用 border anchor 不会从中心
穿出。折线拐点不避让节点(`(E) |- (G)` 拐点可能穿节点),显式用 `(E.north) |- (G.south)` 收尾。

中文必须 `ctex` + xelatex 编译(不能 pdflatex)。详见 `references/tikz.md`。
