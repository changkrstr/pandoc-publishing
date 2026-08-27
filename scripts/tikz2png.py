# -*- coding: utf-8 -*-
"""tikz2png — md 内嵌 TikZ 代码块 → 先出图后插入(与 mermaid 直渲同工作流)

用法: tikz2png.py <md文件> [fig-id] [--keep] [--regen]
  - 提取 md 中所有 ```{.tikz ...} 代码块
  - 导出源文件 tikz_src/fig_<id>.tex(完整 standalone,可手动编辑)
  - 编译 PNG 到 figs/fig_<id>.png(dpi 默认 300)
  - 把代码块替换为标准图片语法(独立成段):
      ![caption](figs/fig_<id>.png){#fig:id width=80%}
  - fig-id: 只处理指定 #fig:id
  - --keep: 只渲染不替换 md(预览将生成的图片语法)
  - --regen: 不解析代码块,重编译 tikz_src/ 下全部源文件(改图后刷新 PNG)

工作流:
  1. md 里写 ```{.tikz #fig:x caption="..." width=80%} ... ``` 代码块
  2. tikz2png.sh paper.md              # 出图 + md 代码块变为图片语法
  3. 改图:编辑 tikz_src/fig_x.tex → tikz2png.sh paper.md fig:x --regen
  4. 编译文档:md2paper.sh paper.md     # 无需任何 filter
"""
import argparse
import os
import re
import subprocess
import sys

from tikz_core import extract_blocks, parse_attrs, render_block

BLOCK_RE = re.compile(r"```\{\.tikz([^}]*)\}\r?\n(.*?)\r?\n```", re.S)
DPI_RE = re.compile(r"^% tikz2png dpi=(\d+)", re.M)


def img_line(attrs, png_rel):
    """由代码块属性构造图片语法行(独立成段)"""
    a = parse_attrs(attrs)
    line = f'![{a["caption"]}]({png_rel})'
    brace = ""
    if a["id"]:
        brace += "#" + a["id"]
    if a["width"]:
        brace += ("" if not brace else " ") + f"width={a['width']}"
    if brace:
        line += "{" + brace + "}"
    return line


def regen_sources(md_path, fig_id=None):
    """重编译 tikz_src/ 下源文件(--regen 模式),不改 md"""
    md_dir = os.path.dirname(os.path.abspath(md_path))
    src_dir = os.path.join(md_dir, "tikz_src")
    figs_dir = os.path.join(md_dir, "figs")
    if not os.path.isdir(src_dir):
        sys.exit(f"错误: 没有 {src_dir}(先跑 tikz2png.sh <md> 生成源文件)")
    srcs = sorted(f for f in os.listdir(src_dir) if f.startswith("fig_") and f.endswith(".tex"))
    if fig_id:
        want = f"fig_{fig_id.replace('fig:', '')}.tex"
        srcs = [s for s in srcs if s == want]
        if not srcs:
            sys.exit(f"错误: 找不到 {want}")
    os.makedirs(figs_dir, exist_ok=True)
    for s in srcs:
        tex = os.path.join(src_dir, s)
        dpi = 300
        m = DPI_RE.search(open(tex, encoding="utf-8").read())
        if m:
            dpi = int(m.group(1))
        base = s[:-4]
        png = os.path.join(figs_dir, base + ".png")
        r = subprocess.run(["xelatex", "-interaction=nonstopmode",
                            "-output-directory=" + src_dir, tex],
                           cwd=src_dir, capture_output=True, text=True)
        pdf = os.path.join(src_dir, base + ".pdf")
        if r.returncode != 0 or not os.path.exists(pdf):
            err = "\n".join(l for l in r.stdout.splitlines()
                            if l.startswith("!"))[:800]
            print(f"✗ {s}: 编译失败\n{err or r.stdout[-500:]}")
            continue
        script = ("import sys, pymupdf\n"
                  f"d = pymupdf.open(r'{pdf}')\n"
                  f"d[0].get_pixmap(dpi={dpi}).save(r'{png}')\n")
        r2 = subprocess.run([sys.executable, "-c", script], cwd=src_dir,
                            capture_output=True, text=True)
        ok = r2.returncode == 0 and os.path.exists(png)
        for ext in (".pdf", ".aux", ".log", ".out"):
            p = os.path.join(src_dir, base + ext)
            if os.path.exists(p):
                os.remove(p)
        print(("✓ " if ok else "✗ ") + s + f" → figs/{base}.png (dpi={dpi})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("md")
    ap.add_argument("fig_id", nargs="?")
    ap.add_argument("--keep", action="store_true", help="只渲染不替换 md")
    ap.add_argument("--regen", action="store_true", help="重编译 tikz_src/ 源文件")
    args = ap.parse_args()

    md_path = os.path.abspath(args.md)
    if not os.path.exists(md_path):
        sys.exit(f"错误: 找不到 {md_path}")
    md_dir = os.path.dirname(md_path)
    src_dir = os.path.join(md_dir, "tikz_src")
    figs_dir = os.path.join(md_dir, "figs")
    os.makedirs(src_dir, exist_ok=True)
    os.makedirs(figs_dir, exist_ok=True)

    if args.regen:
        regen_sources(md_path, args.fig_id)
        return

    md_text = open(md_path, encoding="utf-8").read()
    blocks = extract_blocks(md_text)
    if not blocks:
        print("md 中没有 .tikz 代码块(无需处理)")
        return

    warnings = []
    replaced = []

    def sub_fn(m):
        attrs = m.group(1).strip()
        a = parse_attrs(attrs)
        if args.fig_id and a["id"] != args.fig_id:
            return m.group(0)
        # 导出源文件 + 渲染
        base = ("fig_" + a["id"].replace("fig:", "")) if a["id"] else "fig_untitled"
        tex_src = os.path.join(src_dir, base + ".tex")
        try:
            png = render_block(attrs, m.group(2), figs_dir, workdir=src_dir)
        except SystemExit as e:
            warnings.append(f"#{a['id'] or '(无id)'}: {e}")
            return m.group(0)
        # 源文件补 dpi 注释(render_block 生成的 tex 无此注释)
        with open(tex_src, encoding="utf-8") as f:
            tex_content = f.read()
        if "% tikz2png dpi=" not in tex_content:
            tex_content = f"% tikz2png dpi={a['dpi']}\n" + tex_content
            with open(tex_src, "w", encoding="utf-8") as f:
                f.write(tex_content)
        line = img_line(attrs, os.path.relpath(png, md_dir).replace("\\", "/"))
        replaced.append(f"#{a['id']} → {os.path.relpath(png, md_dir).replace(os.sep, '/')}")
        return line

    new_md = BLOCK_RE.sub(sub_fn, md_text)

    for w in warnings:
        print("⚠", w)
    for r_ in replaced:
        print("✓", r_)

    if args.keep:
        print("\n(--keep 未写回)替换后的段落预览:")
        for m in BLOCK_RE.finditer(md_text):
            attrs = m.group(1).strip()
            if not args.fig_id or parse_attrs(attrs)["id"] == args.fig_id:
                print("  " + img_line(attrs, "figs/fig_" + (
                    parse_attrs(attrs)["id"].replace("fig:", "") or "untitled") + ".png"))
        return

    if new_md != md_text:
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(new_md)
        print(f"\n已写回 {md_path}。以后改图:编辑 tikz_src/*.tex 后跑 --regen")


if __name__ == "__main__":
    main()
