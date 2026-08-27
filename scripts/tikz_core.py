# -*- coding: utf-8 -*-
"""tikz_core — TikZ 渲染共享模块(先出图后插入工作流)

被 tikzprev.py(单图预览)与 tikz2png.py(批量出图+替换 md)共用。
职责:
  - STANDALONE_TEMPLATE:standalone 文档模板(黑白直角紧凑样式,单一来源)
  - extract_blocks / find_block:从 md 提取 ```{.tikz ...} 代码块
  - render_block:代码块 → xelatex 编译 → pymupdf 转 PNG

样式要改只改 STANDALONE_TEMPLATE 一处。
"""
import os
import re
import subprocess
import sys

# ---------------------------------------------------------------- 模板

STANDALONE_TEMPLATE = r"""\documentclass[border=8pt]{standalone}
\usepackage{ctex}
\usepackage{tikz}
\usetikzlibrary{shapes.geometric, arrows.meta, positioning}
\setCJKmainfont{Microsoft YaHei}
\tikzset{
  box/.style={rectangle, draw=black, line width=0.8pt, fill=white,
              text=black, align=center, inner sep=4pt, font=\small},
  core/.style={rectangle, draw=black, line width=1.1pt, fill=black!6,
               text=black, align=center, inner sep=4pt, font=\small},
  warn/.style={rectangle, draw=black, line width=0.8pt, fill=black!8,
               text=black, align=center, inner sep=4pt, font=\small},
  concl/.style={rectangle, draw=black, line width=1.1pt, fill=black!12,
                text=black, align=center, inner sep=4pt, font=\small},
  dec/.style={diamond, draw=black, line width=0.8pt, fill=white,
              text=black, align=center, inner sep=1pt, font=\small, aspect=1.8},
  arrow/.style={-{Stealth[length=2.2mm]}, draw=black!70, line width=0.7pt}
}
\begin{document}
\begin{tikzpicture}[node distance=6mm and 8mm]
%s
\end{tikzpicture}
\end{document}
"""


# ---------------------------------------------------------------- 提取

def extract_blocks(md_text):
    """提取所有 ```{.tikz ...} 代码块,返回 [(attrs, code)],兼容 LF/CRLF"""
    blocks = []
    for m in re.finditer(r"```\{\.tikz([^}]*)\}\r?\n(.*?)\r?\n```", md_text, re.S):
        blocks.append((m.group(1).strip(), m.group(2)))
    return blocks


def find_block(md_text, fig_id):
    """按 #fig:id 找代码块;未指定时返回第一个。找不到则报错退出"""
    blocks = extract_blocks(md_text)
    if not blocks:
        sys.exit("错误: 未找到任何 .tikz 代码块")
    if fig_id:
        for attrs, code in blocks:
            if f"#{fig_id}" in attrs:
                return attrs, code
        sys.exit(f"错误: 未找到 #{fig_id} 代码块(现有: " +
                 ", ".join(re.findall(r"#(fig:[^\s\"=}]+)", " ".join(b[0] for b in blocks))) + ")")
    return blocks[0]


def parse_attrs(attrs):
    """解析代码块属性,返回 dict:id/caption/width/dpi"""
    out = {}
    m = re.search(r"#(fig:[\w-]+)", attrs)
    out["id"] = m.group(1) if m else ""
    m = re.search(r'caption="([^"]*)"', attrs)
    out["caption"] = m.group(1) if m else ""
    m = re.search(r"width=([\d.]+%?)", attrs)
    out["width"] = m.group(1) if m else ""
    m = re.search(r"dpi=(\d+)", attrs)
    out["dpi"] = int(m.group(1)) if m else 300
    return out


# ---------------------------------------------------------------- 渲染

def render_block(attrs, code, out_dir, workdir=None):
    """渲染单个 TikZ 代码块,返回 PNG 绝对路径。

    attrs: 代码块属性字符串; code: 代码块内容
    out_dir: PNG 输出目录(相对/绝对); workdir: xelatex 工作目录(默认 out_dir)
    """
    a = parse_attrs(attrs)
    base = ("fig_" + a["id"].replace("fig:", "")) if a["id"] else "fig_untitled"
    os.makedirs(out_dir, exist_ok=True)
    workdir = workdir or out_dir

    tex = os.path.join(workdir, base + ".tex")
    png = os.path.join(out_dir, base + ".png")

    with open(tex, "w", encoding="utf-8") as f:
        f.write(STANDALONE_TEMPLATE % code)

    r = subprocess.run(["xelatex", "-interaction=nonstopmode",
                        "-output-directory=" + workdir, tex],
                       cwd=workdir, capture_output=True, text=True)
    pdf = os.path.join(workdir, base + ".pdf")
    if r.returncode != 0 or not os.path.exists(pdf):
        # 提取错误行(LaTeX 报错以 ! 开头)
        err = "\n".join(l for l in r.stdout.splitlines()
                        if l.startswith("!") or "Error" in l)[:1200]
        sys.exit(f"xelatex 编译失败 ({base}.tex):\n{err or r.stdout[-800:]}")

    script = ("import sys, pymupdf\n"
              f"d = pymupdf.open(r'{pdf}')\n"
              f"d[0].get_pixmap(dpi={a['dpi']}).save(r'{png}')\n")
    r2 = subprocess.run([sys.executable, "-c", script], cwd=workdir,
                        capture_output=True, text=True)
    if r2.returncode != 0 or not os.path.exists(png):
        sys.exit(f"PNG 转换失败: {r2.stderr[-500:]}")

    # 清理中间文件(保留 .tex 源)
    for ext in (".pdf", ".aux", ".log", ".synctex.gz", ".out"):
        p = os.path.join(workdir, base + ext)
        if os.path.exists(p):
            os.remove(p)
    return png
