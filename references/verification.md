# 验证回路与实战坑(verify_docx_pdf.py + 编译踩坑)

## 中文 crossref 配置速查(pandoc-crossref.yaml)

```yaml
figPrefix: "图"
eqnPrefix: "式"
tblPrefix: "表"
secPrefix: "第"
figureTitle: "图"      # ← 不设则图题仍为 "Figure N"
tableTitle: "表"       # ← 不设则表题仍为 "Table N"
chapters: false
```

**不要设置 `figLabels/eqnLabels/tblLabels`**(填中文会报 `Unknown numeration type: MetaInlines`
直接崩溃)。传配置:`-M crossrefYaml=pandoc-crossref.yaml`(pandoc 无 `--crossref-config`;
**键名必须驼峰**,连字符 `crossref-yaml` 静默失效)。本机工具链:pandoc 3.10.1、pandoc-crossref
0.3.25、mermaid-cli 11.16、texlive(xelatex+ctex)。

docx 生成后自动跑 `verify_docx_pdf.py`(Word COM 渲染 PDF → pymupdf 检查):

```bash
python verify_docx_pdf.py paper.docx   # 检查: @fig/@tbl 残留、Undefined、
# Figure/Table 英文残留、图图/表表 双前缀、图题分页。退出码 0=干净
```

- 依赖 `pip install pywin32 pymupdf`(仅 Windows 需要 pywin32)。
- 文本层检查:`re.sub(r"\s+","",pdf文本)` 后数"图N:"图题数量、查
  "@fig/@tbl/Undefined/Figure" 残留(全应为 0)。LaTeX 版额外检查图题编号连续性:
  `re.findall(r"图(\d+):", flat)` 应得到 1..N 连续序列——不连续说明有图未被 crossref
  计数(如非独立成段)或图内残留硬编码编号。
- **ε 文本层检查误报(实测)**:表题里的 Unicode ε 经 latex-header 的 newunicodechar
  映射后,PDF 文本层提取到的是数学斜体字符(U+1D700),不是 U+03B5——`"ε-约束法" in flat`
  返回 False 是映射生效的正常表现(docx 里才是 Unicode ε)。验证时打印上下文确认
  (如"帕累托前沿(𝜀-约束法")即可,别当 bug 修。
- **长文档视觉验证失败降级**:页渲染 PNG 超 vision 上限(报 unknown variant
  image_url)时,降 dpi 不一定能救;可靠降级路径 = pymupdf 文本层检查
  (关键对象命中 + 图题编号连续 + 图题同页,见下文「课程交付文档编译流程」节)。
- docx 引用替换结果快速预览:`pandoc paper.md -t plain -F pandoc-crossref -M crossrefYaml=... | grep -cE "@fig|@tbl|Undefined"`(期望 0)。

## Pitfalls(本机实战踩过,全部有解,编号对应原 SKILL.md)

1. **引用前紧贴汉字不识别**:`如@fig:des` 中 @ 前是汉字 → crossref 不替换,原样输出。
   修法:汉字与 @ 之间加空格(`如 @fig:des`)。批量修复:
   `re.sub(r"([\u4e00-\u9fff])@(fig|tbl):", r"\1 @\2:", src)`。

25. **用 patch 删除整段 fenced 代码块时只匹配了开头围栏,残留正文**:把
   ```` ```mermaid ```` + 第一行内容作为 old_string 替换成图片语法时,代码块剩余几十行
   会变成裸文本跟在图片后面,且收尾 ```` ``` ```` 还在。修法:**old_string 必须覆盖
   从开头围栏到收尾围栏(含)的整段**,一次性替换;或先整段删空再插入图片语法。
   反过来,把图片语法换回代码块同理要整段替换。

2. **双前缀**:正文写"图 @fig:x"→ 渲染成"图 图 3"(crossref 自动加前缀)。正文只写 `@fig:x`,
   不要自带"图/表"字。
3. **图题仍是英文**:只配 figPrefix 不够,必须配 `figureTitle: "图"`、`tableTitle: "表"`。
4. **Windows 下 filter 找不到**:pandoc `-F` 不拆分带参命令(`-F "node xxx"` 无效),
   且不自动追加 .cmd 扩展名——`-F mermaid-filter` 报 `Could not find executable`,
   必须显式 `-F mermaid-filter.cmd`。TikZ 走 tikz2png 先出图后插入,不涉及 filter。
5. **mermaid-filter 不自动建输出目录**:loc=img 前先 `mkdir -p img`。
6. **docx 验证陷阱**:crossref 引用在 docx 里是 Word 域/超链接,python-docx `p.text`
   提取不到;用 `pandoc -t plain -F pandoc-crossref` 看替换结果,或用 Word COM 转 PDF 后查 PDF 文本。
7. **公式兼容性**:`\xrightarrow` 等命令在 Word OMML 渲染差,改用
   `\min\, F_1=\frac{...}{...}\qquad (1)` 前缀写法;公式手动编号更稳(crossref 的 eq
   引用在 docx 下可能失效);`\tag{中文}` 直接报错,禁用。
8. **docx 被占用**:Word 进程残留导致 `rm: Device or resource busy`;用 python
   `subprocess.run(['taskkill','/F','/IM','WINWORD.EXE'])` 杀(git-bash 的 `//F` 会被转义);
   或编译到新文件名后 os.replace。taskkill 输出是 GBK,capture_output 后别按 utf-8 解码。
9. **Word inline 图与图题分页**:keepNext/PageBreakBefore 对 inline 图片段落均不可靠
   (实测无效),图题可能跑到下一页;latex 输出无此问题。可接受或等 LaTeX。
10. **pandoc 3.x 表格题注**:pandoc-crossref 的表编号需要真正的 Table caption
    (表格上一行 `: 标题`),普通加粗段落冒充无效。
11. **mmdc -w 无效,用 -s 超采样**:`-w 3000` 不放大内容自适应图;清晰度靠 `-s 5`。
12. **matplotlib 图内标题不要写"图 N"编号**:图内 `set_title("图5 …")` 与文档自动编号
    冲突(该图在文档里实际编号可能是图 7 → 同页出现两个编号,docx 和 LaTeX 都会踩)。
    图内标题只留描述性文字,编号一律交给文档图题(crossref/LaTeX caption)。
13. **LaTeX 正文特殊字符缺失**:①-④、ε、✓✗ 等在 lmroman 西文字体缺失(编译通过但
    字符空白)。替换:①-④ → (1)-(4)、正文 ε → `$\varepsilon$`、✓/✗ → 是/否。
    中文字体(ctex)不会兜底这些字符,别指望。
14. **程序化改 md 的转义层污染(反斜杠内容)**:LaTeX 数学(如 `$\varepsilon$`)经 bash
    heredoc → python 字符串转义(`\a`=\x07、`\v`=\x0b,`\e` 保留)→ JSON 层时,反斜杠会被
    折叠或变成控制字符,md 里混入 0x0b 等坏字符。症状:docx 编译后 python-docx 报
    `XMLSyntaxError: invalid character in attribute value`。修法:替换时用 `chr(92)`
    构造反斜杠,或 patch 工具精确替换,别写裸 `'\e'`/`'\a'`/`'\v'` 字面量;终检脚本扫描
    `ord(c) < 0x20` 控制字符。注意 repr 双重转义陷阱:print 列表元素时显示的 `'\\\\'`
    可能只是**单个**反斜杠的 repr,用字符级打印判断真实数量。
15. **表题(caption)不能放 math;Unicode 字符用 latex-header 映射**:表题里写
    `$\varepsilon$` 会在 docx 的 tblCaption 属性中原样显示 LaTeX 源码,写 Unicode ε 则
    LaTeX 缺字。正解:表题写 Unicode ε,编译时 `-H latex-header.tex`
    (`\newunicodechar{ε}{\(\varepsilon\)}`)让 xelatex 映射为数学模式——docx 显示
    Unicode、pdf 渲染数学符号,两全。
16. **修改 latex-header/图表结构后报 `Extra }, or forgotten \endgroup`**:旧 .aux 与
    新 tex 不匹配(症状:第二遍 xelatex 读 aux 时崩、产物损坏、MuPDF 报 non-page
    object)。修法:删掉 .aux 再编译两遍;md2paper.sh 不自动清 aux,改动 header 后手动
    `rm *.aux`。

## 课程交付文档编译流程(YAML 引号 / 视觉降级)

YAML metadata 标题里的中文引号会让 pandoc 崩:`title: "食刻享"校园...`(标题含中文引号/
书名号,未加引号包裹)→ `Error parsing YAML metadata ... YAML parse exception`。
修法:YAML 值里直接去掉引号写纯文本(`title: 食刻享校园...`)最省事;或整体用引号包裹
`title: '"食刻享"校园...'`。写 md 前先想好标题不带引号。

长文档视觉验证失败降级:页渲染 PNG 常超 vision 后端图片上限,报
`Failed to deserialize the JSON body ... unknown variant image_url`;降 dpi(100→70)
不一定能救。可靠降级路径 = pymupdf 文本层检查(替代视觉模型):
```python
import pymupdf, re
doc = pymupdf.open('_preview.pdf')
flat = re.sub(r'\s+', '', ''.join(doc[i].get_text() for i in range(len(doc))))
checks = ['关键对象1', 'SP_GET_DISH_LIST', 'idx_order_create_time', '图1:数据库E-R图']
missing = [c for c in checks if c not in flat]
print('缺失项:', missing if missing else '无,全部通过')
print(re.findall(r'图(\d+):', flat))   # 图题编号连续性
```
这套文本检查覆盖:关键对象缺失、图题编号、图题分页,不依赖视觉模型。

课程交付文档(需求设计/数据库设计)更新流程:① 建 `docs/<文档名>/`,放 `mmd/`(mermaid 源)+
`img/`(mmdc 产物)+ `<文档名>.md`;② mermaid 渲染 `mmdc -i mmd/x.mmd -o img/x.png -s 5 -b white
-p "C:/Users/<user>/.puppeteer.json"`(-p 必须 Windows 路径);③ 编译 `pandoc <文档名>.md -o
<文档名>.docx -F pandoc-crossref -M crossrefYaml=... --reference-doc=...`;④ 产物 docx 复制到
docs/ 根替换旧版,md/mmd/img 留在子目录;⑤ 验证图题中文编号、无 @fig 残留、图题同页、文本层
关键对象全命中;⑥ 用户可能要求"先别提交",等确认后再 commit。流程图布局:graph LR 外层 +
subgraph 内 direction TB(方形,避免图题分页);ER 图实体多时嵌入宽度 70%。

17. **页码位置由 latex-header.tex 控制**:ctexart 默认页眉左=章节标题、右=页码;要
    页脚居中页码,header 里加 `\usepackage{fancyhdr}` + `\pagestyle{fancy}` +
    `\fancyfoot[C]{\thepage}` + `\fancyhead[R]{}`. latex-header.tex 三部分:
    ① newunicodechar 的 ε→数学模式映射;② float + \floatplacement{figure}{H};
    ③ fancyhdr 页码页脚居中。首页无页眉属正常。改 header 后删 .aux 重编(见 16)。
18. **YAML metadata 标题里的中文引号会让 pandoc 崩**:`title: "食刻享"校园...`(未加
    引号包裹)→ `YAML parse exception`。修法:值里直接去掉引号写纯文本,或整体用引号
    包裹 `title: '"食刻享"校园...'`。
19. **Word 锁文件 `~$xxx.docx`**:覆盖 docx 前 ls 同目录,出现 `~$` 开头的 162 字节
    文件说明该文档正被 Word 打开,覆盖会被锁或用户保存时把新版覆盖回旧内容。先提醒
    用户关闭 Word 再生成。
20. **docx 内容无损重生成**:旧 docx → `pandoc in.docx -t markdown --extract-media=media -o out.md`
    → 重编译。无损验证:`pandoc in.md -t plain` 与 `pandoc out.docx -t plain` 各自
    `re.sub(r'\s+','')` 后逐字符对比,首个差异落在表格分隔线位置即可判为正常渲染差异
    (pipe table → Word 真表格)。补充:① 覆盖 docx 前 `ls` 同目录,若出现 `~$` 开头 162 字节
    锁文件说明文档正被 Word 打开,先提醒用户关闭再生成;② 验证词必须取自源文档
    (`grep <词> <md源>` 确认存在),凭空想的词会误报"缺失";③ 提取出的 md 源留在子目录,
    后续改内容直接改 md 重编译;④ 无图片文档 `--extract-media` 只产生空 media 目录,删掉即可。
21. **newunicodechar 必须写 `\(...\)`,不能写 `\\(...\\)`**(2026-08-19 可移植化时发现,
    旧 latex-header.tex 一直写错):`\\(` 是**换行命令**,`\\(` 在映射值里产生断行而非
    数学模式,PDF 中 ε 渲染成空白(文本层提取不到任何 ε 变体)。正确写法
    `\newunicodechar{ε}{\(\varepsilon\)}`(`\(`/`\)` 才是数学模式开关)。docx 不受影响
    (直接显示 Unicode ε),所以只查 docx 会漏掉这个 PDF 侧 bug。
22. **pandoc 3.x LaTeX 输出默认禁用章节编号**:生成的 tex 里
    `\setcounter{secnumdepth}{-\maxdimen} % remove section numbering` → `@sec:` 引用
    渲染成"第"无编号。修法:编译命令必须加 `--number-sections`(md2paper.sh 已含)。
23. **tikz2png 自动建目录**:工具自建 `figs/`(PNG 输出)与 `tikz_src/`(导出的
    standalone 源文件),新目录无需预建。
24. **Windows python 收 MSYS 路径的坑**:本环境 MSYS 路径转换对原生程序**禁用**,
    `python ~/path/to/script.py` 的 `~` 展开后变成 `/c/Users/...`,Windows python
    会解析成 `C:\c\Users\...`(斜杠路径被当作当前盘根下目录)。给原生程序传路径一律
    `cygpath -w` 或写 `C:/Users/...` 风格。
