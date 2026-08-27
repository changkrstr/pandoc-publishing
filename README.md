# pandoc-publishing

> 一个**可移植的 Pandoc 工具包 + Hermes skill**:从 Markdown 源一键生成带交叉引用
> （图 / 表 / 公式 / 章节自动编号）的中文 **docx / PDF** 论文与报告。
> 内置 Mermaid / TikZ / Draw.io 三条出图通道，以及 `docx → PDF` 的自动化验证脚本。

中文数模论文、课程 / 实训交付报告、技术文档、批量重生成的理想搭档。

---

## 特性

- **一键编译**：`md2paper.sh paper.md` 同时产出 docx + PDF；`--check` 自检整套工具链。
- **中文交叉引用**：`pandoc-crossref` 配置已汉化（图 / 表 / 式 / 第），无需手抄。
- **三条出图通道，按需选用**：
  - **Mermaid**（`mmdc` 直渲，**默认**）—— 写 `.mmd` 源，落盘 PNG，标准图片语法嵌入。
  - **TikZ**（黑白直角、紧凑，**去 AI 味**）—— `tikz2png` 先出图后插入，不依赖任何 pandoc filter。
  - **Draw.io**（无头导出 / MCP 交互）—— 仅当用户显式点名才启用。
- **验证回路**：`verify_docx_pdf.py` 自动排查 `@fig` 残留、英文 `Figure/Table`、双前缀、图题分页、编号连续性（退出码 0 = 干净）。
- **完全可移植**：脚本与模板只在 skill 目录维护一份，拷走目录即可整体迁移，不污染本机。

---

## 环境要求

| 组件 | 用途 | 必需 |
|---|---|---|
| Pandoc ≥ 3.x + `pandoc-crossref` | 核心编译与交叉引用 | 是 |
| TeX Live（`xelatex` + `ctex`） | 仅出 **PDF** 时需要 | 出 PDF 时 |
| Node + `@mermaid-js/mermaid-cli`（`mmdc`） | 渲染 Mermaid 图 | 用 Mermaid 时 |
| draw.io Desktop（`scoop install drawio`）/ `drawio-mcp` | 仅用 **Draw.io** 通道 | 用 Draw.io 时 |
| Python `pymupdf` | 验证、TikZ 转 PNG | 是 |
| Python `pywin32` | 仅 Windows，`verify_docx_pdf.py` 用 Word COM 转 PDF | Windows 验证时 |

> Windows + MSYS/git-bash 用户注意：`md2paper.sh` 内部已用 `cygpath -w` 处理路径；
> 手动调用 `mmdc -p` 时必须传 **Windows 路径**（如 `C:/Users/<user>/.puppeteer.json`），
> MSYS 路径会被拒绝。

---

## 快速开始

```bash
# 1) 在本 skill 目录下运行（脚本与其 .py 实现须同目录）
bash scripts/md2paper.sh paper.md           # 同时出 docx + PDF
bash scripts/md2paper.sh paper.md docx      # 只要 docx
bash scripts/md2paper.sh paper.md pdf       # 只要 PDF（texlive xelatex + ctex）
bash scripts/md2paper.sh --check            # 自检工具链

# 2) 出图（默认 Mermaid）
mmdc -i mmd/flow.mmd -o img/flow.png -s 5 -b white -p "C:/Users/<user>/.puppeteer.json"
#    markdown 里用标准图片语法（独立成段，crossref 自动编号）：
#    ![流程标题](img/flow.png){#fig:flow width=80%}

# 3) 验证（docx 生成后）
python scripts/verify_docx_pdf.py paper.docx   # 退出码 0 = 干净
```

### 手动等价命令（不经过脚本时）

```bash
# docx
pandoc paper.md -o paper.docx -F pandoc-crossref \
  -M crossrefYaml=templates/pandoc-crossref.yaml --reference-doc=templates/reference-doc.docx

# PDF：先生成 .tex，再 xelatex 跑两遍（只跑一遍交叉引用会告警）
pandoc paper.md -s -t latex -o paper.tex -F pandoc-crossref \
  -M crossrefYaml=templates/pandoc-crossref.yaml -H templates/latex-header.tex \
  --number-sections -V documentclass=ctexart -V geometry:margin=2.5cm -V fontsize=12pt
xelatex -interaction=nonstopmode paper.tex
xelatex -interaction=nonstopmode paper.tex
```

---

## 目录结构

```
pandoc-publishing/
├── SKILL.md                       # Hermes skill 入口（精简导航，详情见 references/）
├── README.md                      # 本文件
├── scripts/
│   ├── md2paper.sh                # 一键编译入口（md → docx/pdf，含 --check 自检）
│   ├── tikz_core.py               # TikZ 渲染共享模块（样式单一来源）
│   ├── tikz2png.sh|py             # 代码块 → tikz_src/ + figs/ + 替换 md 为图片语法
│   ├── tikzprev.sh|py             # 单图即时预览（浏览器自动刷新，-w watch）
│   ├── verify_docx_pdf.py         # docx→PDF 渲染 + 引用 / 图题分页检查
│   └── drawio_export.sh           # draw.io 无头批量导出 png + xml
├── templates/
│   ├── pandoc-crossref.yaml       # 中文交叉引用配置（勿设 figLabels）
│   ├── latex-header.tex           # xelatex 侧：ε 映射 / 图浮动 / 页脚页码
│   ├── tikz-flowchart.tex         # standalone 流程图模板（手动编译路径）
│   ├── reference-doc.docx         # Word 全局样式模板（用户定制版）
│   ├── puppeteer.json             # mermaid-cli 复用 Edge 的配置（用时命名 .puppeteer.json）
│   ├── mermaid-style.md           # ★ Mermaid init + classDef 样式模板（直接复用）
│   └── tikz-style.md              # ★ TikZ 直角黑白灰阶样式规范（直接复用）
└── references/                    # 详细笔记与踩坑（按需查阅）
    ├── mermaid.md                 # Mermaid 生产路径 / 分辨率 / 图题分页 / 样式坑 / drawio 选型
    ├── tikz.md                    # tikz2png 工作流 / 折线穿节点 / 调试方法 / 表格列宽
    ├── verification.md            # verify_docx_pdf.py + 全套 25 条 Pitfalls + 编译降级
    └── drawio-export.md           # draw.io 安装 / 无头导出 / 实测尺寸 / 验证
```

---

## 用法详解

### 出图优先级（务必遵守）

- **默认 = Mermaid + `mmdc` 直渲**：所有图默认走这条，除非用户点名别的。
- **仅当用户显式说「用 draw.io / drawio-mcp / 交互编辑」** → 才走 Draw.io（见 `references/drawio-export.md`）。
- **仅当用户显式说「用 TikZ / 手绘风格 / 黑白直角 / 去 AI 味」** → 才走 TikZ（`references/tikz.md`）。
- 三者可共存于同一文档，但**新增图一律 Mermaid**，不要自作主张切换。

### 交叉引用语法速查

| 对象 | 定义 | 引用 |
|---|---|---|
| 图 | `![图题](figs/x.png){#fig:name width=80%}`（独立成段） | `@fig:name` |
| 表 | 表格上方一行 `: 表题 {#tbl:name}` | `@tbl:name` |
| 公式 | `$$...$$` 后跟 `{#eq:name}` | `@eq:name` |
| 章节 | `# 标题 {#sec:name}` | `@sec:name` |

- 中文配置须设 `figPrefix/figureTitle/tblPrefix/tableTitle/eqnPrefix` 全套（只设 `figPrefix` 不够，图题仍 `Figure N`）。
- **千万不要设 `figLabels/eqnLabels/tblLabels`** —— 填中文会直接崩溃。
- `@` 前须空白 / 标点：`如@fig:x`（紧贴汉字）不识别，须 `如 @fig:x`；正文不要自带「图 / 表」字（否则「图 图 3」双前缀）。
- ⚠️ **`crossrefYaml` 键名必须驼峰**，连字符 `crossref-yaml` 会静默失效（图题变英文）。

### 报告内容要点（用户偏好）

实训 / 课程交付报告不能只有图与占位表，需实质性文字分析：需求分析写业务背景与功能说明（非仅贴功能模块图）、建模部分配实体 / 关系文字说明、SQL 段配业务含义注释。文字要具体、可落地。

### 作为 Hermes skill 使用

将整个 `pandoc-publishing/` 目录放入 Hermes 的 skills 目录（如
`~/AppData/Local/hermes/skills/productivity/pandoc-publishing` 或
`~/.config/hermes/skills/...`），Hermes 会自动加载 `SKILL.md`。
该工具包也可脱离 Hermes 单独使用——直接 `bash scripts/md2paper.sh` 即可。

---

## 可移植性与资产查找顺序

核心资产只在 skill 目录维护一份（**单一来源**原则）。脚本查找资产顺序：

```
$MD2PAPER_TOOLKIT → 脚本同目录 → ../templates → ../scripts → ~/repos/writing-toolkit（历史回退）
```

工具包本身不做任何部署动作；想全局可用就把 `scripts/` 整体拷到自己的 bin（脚本与其 Python 实现必须同目录）。

---

## 许可

MIT —— 详见 [LICENSE](LICENSE)。
