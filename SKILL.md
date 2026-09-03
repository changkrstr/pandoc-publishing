---
name: pandoc-publishing
description: "Pandoc: md→docx/PDF, crossref + TikZ/mermaid。Use when: pandoc 编译"
version: 3.1.0
metadata:
  hermes:
    tags: [pandoc, pandoc-crossref, mermaid, tikz, docx, pdf, 中文文档]
    category: productivity
---

# Pandoc 中文文档出版(可移植工具包)

从 markdown 源生成 docx/PDF 论文或报告,要求图表/公式自动编号与交叉引用,支持 TikZ、mermaid。
典型场景:数模论文(配合 `math-modeling-cn`)、课程/实训交付报告、技术文档、批量重生成。

## 工作流

建立./docs/{Title}作为工作目录 -> 撰写Title_raw.md -> 单独分离mmd/tikz渲染出图 -> 撰写Title.md，加入交叉引用 -> 编译导出docx,pdf

工作目录结构示例
```
./docs/项目需求文档/
├── 项目需求文档_raw.md         #原始文档，纯文本，使用代码块嵌入mermaid/tikz/svg
├── 项目需求文档.md             #分离mmd/tikz/svg后的文档，使用图片链接引入img/中的成图
├── mmd(或tikz,svg)/            #存放分离mmd/tikz/svg
└── img/                        #渲染出的图片
```

## 出图优先级(务必遵守)

- **默认 = mermaid + mmdc 直渲**(写 `.mmd` → `mmdc` 渲染 → 标准图片语法嵌入)。**所有图默认走这条**,除非用户点名别的。
- **仅当用户显式说"用 draw.io / drawio-mcp / 交互编辑"** → 才走 Draw.io(见 `references/drawio-export.md`)。
- **仅当用户显式说"用 TikZ / 手绘风格 / 黑白直角 / 去 AI 味"** → 才走 TikZ(`references/tikz.md`)。
- 不要自作主张切到 drawio/TikZ:即使用 mermaid 渲染一般,也先保持 mermaid。三者可共存于同一文档,但新增图一律 mermaid。

## 工具包结构

```
pandoc-publishing/
├── SKILL.md                       # 本文档(精简导航)
├── scripts/                       # 直接在本目录运行,如 bash scripts/md2paper.sh paper.md
│   ├── md2paper.sh                # 一键编译入口(md → docx/pdf, 含 --check 自检)
│   ├── tikz_core.py               # TikZ 渲染共享模块(样式单一来源)
│   ├── tikz2png.sh|py             # 代码块 → tikz_src/ + figs/ + 替换 md 为图片语法
│   ├── tikzprev.sh|py             # 单图即时预览(浏览器自动刷新, -w watch)
│   ├── verify_docx_pdf.py         # docx→PDF 渲染 + 引用/图题分页检查(退出码 0=干净)
│   └── drawio_export.sh           # draw.io 无头批量导出 png+xml
├── templates/
│   ├── pandoc-crossref.yaml       # 中文交叉引用配置(勿设 figLabels)
│   ├── latex-header.tex           # xelatex 侧: ε 映射 / 图浮动 / 页脚页码
│   ├── tikz-flowchart.tex         # standalone 流程图模板(手动编译路径)
│   ├── reference-doc.docx         # Word 全局样式模板(用户定制版)
│   ├── puppeteer.json             # mermaid-cli 复用 Edge 的配置
│   ├── mermaid-style.md           # ★ mermaid init+classDef 样式模板(直接复用)
│   └── tikz-style.md              # ★ TikZ 直角黑白灰阶样式规范(直接复用)
└── references/                    # 详细笔记与坑(按需查阅)
    ├── mermaid.md                 # mermaid 生产路径 / 分辨率 / 图题分页 / 样式坑 / drawio 选型
    ├── tikz.md                    # tikz2png 工作流 / 折线穿节点 / 调试方法 / 表格列宽
    ├── verification.md            # verify_docx_pdf.py + 全套 Pitfalls(25 条) + 编译降级
    └── drawio-export.md           # draw.io 安装/无头导出/实测尺寸/验证
```

**可移植性**:全部脚本模板只在 skill 目录存一份,不部署、不污染用户机器;拷走 skill 目录即可迁移。
脚本与其 Python 实现须同目录。**单一来源**:核心资产只维护 skill 内一份,勿改历史回退目录。
资产查找顺序:`$MD2PAPER_TOOLKIT` → 脚本同目录 → `../templates` → `../scripts` → `~/repos/writing-toolkit`(历史回退)。

## 基础命令

```bash
md2paper.sh paper.md docx          # docx(交叉引用渲染为静态文本编号)
md2paper.sh paper.md pdf           # PDF(texlive xelatex + ctex, 先 .tex 再 xelatex 两遍)
md2paper.sh paper.md               # 两者都要
md2paper.sh --check                # 自检工具链

# 手动等价(不经过脚本):
pandoc paper.md -o paper.docx -F pandoc-crossref -M crossrefYaml=pandoc-crossref.yaml --reference-doc=reference-doc.docx
pandoc paper.md -s -t latex -o paper.tex -F pandoc-crossref -M crossrefYaml=pandoc-crossref.yaml \
  -H latex-header.tex --number-sections -V documentclass=ctexart -V geometry:margin=2.5cm -V fontsize=12pt
xelatex -interaction=nonstopmode paper.tex   # 第二遍解析交叉引用
```

> ⚠️ **crossrefYaml 键名**:metadata 键必须驼峰 `crossrefYaml`,连字符 `crossref-yaml` 会**静默失效**——图题仍是英文 "Figure N"。详细配置与语法速查见 `references/verification.md`(Pitfalls #3 图题仍是英文、#21 ε 映射)。

## pandoc-crossref 语法速查

| 对象 | 定义 | 引用 |
|---|---|---|
| 图 | `![图题](figs/x.png){#fig:name width=80%}`(独立成段) | `@fig:name` |
| 表 | 表格上方一行 `: 表题 {#tbl:name}` | `@tbl:name` |
| 公式 | `$$...$$` 后跟 `{#eq:name}` | `@eq:name` |
| 章节 | `# 标题 {#sec:name}` | `@sec:name` |

- 中文配置须设 `figPrefix/figureTitle/tblPrefix/tableTitle/eqnPrefix` 全套(**只设 figPrefix 不够**,图题仍 "Figure N")。经 `-M crossrefYaml=...` 传入(pandoc 无 `--crossref-config`)。
- **千万不要设 `figLabels/eqnLabels/tblLabels`**——填中文报 `Unknown numeration type` 直接崩。
- `@` 前须空白/标点:`如@fig:x`(紧贴汉字)不识别,须 `如 @fig:x`;正文不要自带"图/表"字(否则"图 图 3"双前缀)。
- 图片必须独立成段才被 pandoc 3.x 注册为 Figure 节点(可编号);裸 Image 节点 crossref 不注册。

## 报告内容要点(用户偏好)

实训/课程交付报告不能只有图与占位表,需实质性文字分析:需求分析写业务背景与功能说明(非仅贴功能模块图)、建模部分配实体/关系文字说明、SQL 段配业务含义注释。用户反感 AI 模板味的稀疏内容,文字要具体可落地。

## Word 样式模板

docx 全局样式由 `--reference-doc` 控制,工具包已存 `templates/reference-doc.docx`(用户改过),md2paper.sh 自动使用,缺失回退 pandoc 默认。自定义:编译 docx → Word 改**样式定义**(非直接格式化)→ 覆盖 `reference-doc.docx`。pandoc 只取 styles.xml 与主题,正文内容忽略。

## 验证(必做)

```bash
python verify_docx_pdf.py paper.docx   # 退出码 0=干净(无 @fig/@tbl 残留、无英文 Figure/Table、无双前缀、图题同页)
```
依赖 `pip install pywin32 pymupdf`(仅 Windows 需 pywin32)。长文档视觉验证失败自动降级为 pymupdf 文本层检查。

## 详细文档导航

- 出图/渲染/分页/样式细节 → `references/mermaid.md`(mermaid)、`references/tikz.md`(TikZ)、`references/drawio-export.md`(drawio)
- 样式模板直接复用 → `templates/mermaid-style.md`、`templates/tikz-style.md`
- 编译踩坑全集(25 条 Pitfalls)、验证细节、YAML 引号、视觉降级、docx 无损重生成 → `references/verification.md`
- 完整中文 crossref 配置与语法速查 → `references/verification.md`(顶部「中文 crossref 配置速查」+ Pitfalls #3/#21)
