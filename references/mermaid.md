# Mermaid 流程图:生产路径与样式

## 生产路径 = mmdc 直渲(不要用 mermaid-filter)

`mermaid-filter` 在 pandoc 3.x 下注入的是裸 Image 节点,而 pandoc-crossref 只注册带
caption 的 Figure 节点 → 报 `Undefined cross-reference: fig:xxx`。故生产一律 mmdc 直渲:

```bash
mmdc -i mmd/flow.mmd -o img/flow.png -s 5 -b white -p "C:/Users/<user>/.puppeteer.json"
# markdown 用标准图片语法(独立成段),crossref 正常编号:
#   ![流程标题](img/flow.png){#fig:flow width=80%}
```

.mmd 源文件可版本管理、可改可重渲。Windows 下 mermaid-cli 缺 Chromium,用 Edge 代替:
`templates/puppeteer.json`(`{"executablePath": "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe", "args": ["--no-sandbox", "--disable-gpu"]}`),使用时命名为 `.puppeteer.json` 放工作目录。

## 分辨率与路径坑

- **`-w/--width` 无效**:mmdc 11.x 中 `-w 3000` 不放大内容自适应图(PNG 尺寸由 mermaid
  内容决定)。提高清晰度用 **`-s/--scale` 超采样**——`-s 5` 输出 5 倍分辨率,嵌入 Word
  显示尺寸不变但文字锐利。流程图 `-s 5`,横向宽图 `-s 3`。
- **`-p` 路径坑**:`-p ~/.puppeteer.json` 的 MSYS 路径被拒绝(`Configuration file ...
  doesn't exist`),必须写 Windows 路径 `-p "C:/Users/<user>/.puppeteer.json"`。
- filter 调用必须显式 `-F mermaid-filter.cmd`(pandoc 不自动追加 .cmd),且 loc=img 前
  先 `mkdir -p img`。TikZ 走 tikz2png 先出图后插入,不涉及 filter。

## 图题分页(关键坑)

流程图嵌入 Word 后若图过高,图片落页底、图题被推到下一页。根因是图片高度超过页面剩余
空间,不是样式问题。解决靠**布局,不是尺寸**:

- `graph TD` 单链 = 超高图(10 节点约 6570px@5x,ratio≈0.2),必然分页;
- `graph LR` 单链 = 超扁图(ratio≈9~11,mmdc 视口钳在 784px 宽,`-w` 无效),嵌入后文字小;
- **正解:`graph LR` 外层 + 每个 subgraph 内 `direction TB`**——子图横向排开、子图内节点
  纵向,整体接近方形(ratio≈1.0~1.6),嵌入 width=80% 后图+图题能同页。跨 subgraph 的连线
  不会把链拉直(与 `graph TD` 外层不同,TD 外层跨子图连线会拉直成单链)。

```markdown
graph LR
    subgraph s1["用户侧"]
        direction TB
        A["登录"] --> B["浏览"] --> C{"判断?"}
    end
    subgraph s2["后厨侧"]
        direction TB
        D["备餐"] --> E["出餐"] --> F{"待取餐"}
    end
    subgraph s3["取餐侧"]
        direction TB
        G["取餐"] --> H["确认"] --> I["完成"]
    end
    C --> D
    F --> G
```

- ER 图同理:实体太多纵向堆叠(3475×5860),嵌入宽度降到 70% 可同页;仍分页就减小 width 或拆子图。
- **字体与宽度取舍(用户偏好)**:字体保持 22px 不降(2026-08-29 由 16px 调大,16px 在整页
  宽图里显示偏小);图题分页时**优先降 width**(方形流程图 90%→80%,ER 图 70%→60%),
  最后才考虑拆图/改布局。

## 样式自定义(去 AI 模板感)

默认主题(高饱和蓝绿/圆角/阴影)模板感重。用 `%%{init}%%` + `classDef` 定制成浅色底、
细灰边、无霓虹色的专业风格。可复用模板见 `templates/mermaid-style.md`。

**用户偏好(明确)**:mermaid 图字体偏大(fontSize **22px**,不要 14px;16px 曾偏小,
2026-08-29 调大);md 里声明的嵌入宽度
尽量宽:方形流程图(ratio≈1.3)用 **width=90%**、架构图 **85%**;ER 图等比例 <0.7 的高图
保持 **70%**(再宽会图题分页)。黑白高对比优先:本机实际项目用 `primaryBorderColor:"#000000"`、
`lineColor:"#000000"`、`primaryTextColor:"#000000"`、`primaryColor:"#ffffff"`(纯黑白,
灰阶仅 classDef 区分),subgraph 标题也走黑白。注意:字体 22px 会让图更高,若图题分页优先减
宽度,不要降字体。

**坑**:`classDef` 必须写在 `graph` 声明之后,写在 init 块后、graph 前会报
`No diagram type detected matching given configuration for text` 渲染失败。
配色语义:norm 白底灰边(普通)、accent 淡蓝(核心任务/推荐)、decision 米黄(菱形判断)、
warn 淡橙(瓶颈/排队)、concl 淡绿(结论)。

**坑2**:`classDef` 仅 flowchart/graph 支持,`erDiagram` 不认会报
`Lexical error ... Unrecognized text`。ER 图(CDM/PDM)只能靠 init 的 `themeVariables` 调
外观(黑白高对比已够用),不要往 erDiagram 里写 classDef;要区分实体颜色时改用 `erDiagram`
的 `entity { }` 内 `style` 或放弃上色。

**坑3(2026-08-29)**:`linkStyle N stroke-width:0` 只隐藏线条,箭头 marker 仍残留——
节点上会出现"凭空悬空箭头"。用隐藏边做排版(如让叶子节点下沉一行)时,必须同时写
`linkStyle N stroke-width:0,marker-end:none`。验证:`marker-end:none` 以 CSS 覆盖 path 的
`marker-end="url(#...)"`,对 flowchart 生效。排版替代思路:若想"节点 A 有真实连线到父、
位置却在下一行",给 A 同时连父节点(可见)和上一行节点(隐藏边),rank 由最长路径决定。

**坑4(2026-08-29)**:从旧文档复制 mmd 源(如早期 er-diagram.mmd)继续用时,`fontSize`
可能残留 **14px** 而非当前偏好的 22px,渲染出来明显偏小且不易察觉。复制后先 grep
`fontSize` 统一检查。

## Draw.io(用户显式点名才用)

详见 `references/drawio-export.md`。仅当用户显式说"用 draw.io / drawio-mcp / 交互编辑"
才启用,否则默认 mermaid+mmdc。draw.io 31.x 的 `-x` 导出原生支持 Mermaid 输入,可一次产出
png/xml/svg,比 mmdc 更省事且同时产可编辑 `.drawio` 源。
