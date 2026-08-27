# -*- coding: utf-8 -*-
"""tikzprev — 单张 TikZ 图即时预览(被 tikzprev.sh 调用)

从论文 md 提取指定 tikz 代码块,直接 xelatex + pymupdf 独立渲染
(复用 tikz_core,不经过 pandoc),生成浏览器自动刷新预览页。
支持 -w(watch)模式。
"""
import argparse
import os
import re
import sys
import tempfile
import time

from tikz_core import extract_blocks, find_block, render_block


def write_html(workdir, png_name):
    html = os.path.join(workdir, "tikzprev.html")
    with open(html, "w", encoding="utf-8") as f:
        f.write(f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>TikZ 预览</title>
<style>body{{background:#666;margin:0;display:flex;min-height:100vh;}}
img{{max-width:100%;max-height:100vh;margin:auto;background:white;}}</style></head>
<body><img id="pic" alt="tikz preview"></body>
<script>
var n = 0;
function refresh() {{
  n++;
  document.getElementById('pic').src = '{png_name}?t=' + n;
}}
setInterval(refresh, 700);
</script></html>""")
    return html


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("md")
    ap.add_argument("fig_id", nargs="?")
    ap.add_argument("-w", "--watch", action="store_true")
    args = ap.parse_args()

    md_path = os.path.abspath(args.md)
    if not os.path.exists(md_path):
        sys.exit(f"错误: 找不到 {md_path}")
    md_text = open(md_path, encoding="utf-8").read()

    attrs, code = find_block(md_text, args.fig_id)
    fig = re.search(r"#(fig:[^\s\"=}]+)", attrs)
    print(f"预览代码块: {fig.group(1) if fig else '(第一个)'}")

    workdir = os.path.join(tempfile.gettempdir(), "tikzprev")
    os.makedirs(workdir, exist_ok=True)

    png = render_block(attrs, code, workdir, workdir=workdir)
    html = write_html(workdir, os.path.basename(png))
    if not args.watch:
        os.startfile(html)
        print(f"已生成 {png}\n浏览器若未打开,手动打开: {html}")
        return

    # watch 模式:轮询 md 变化
    last = os.path.getmtime(md_path)
    opened = False
    print("watch 模式:修改 md 保存后自动重渲染(Ctrl+C 退出)...")
    while True:
        try:
            m = os.path.getmtime(md_path)
        except OSError:
            time.sleep(1)
            continue
        if m != last:
            last = m
            md_text = open(md_path, encoding="utf-8").read()
            attrs, code = find_block(md_text, args.fig_id)
            try:
                png = render_block(attrs, code, workdir, workdir=workdir)
                print(f"[{time.strftime('%H:%M:%S')}] 已重渲染")
                if not opened:
                    os.startfile(html)
                    opened = True
            except SystemExit as e:
                print(f"[{time.strftime('%H:%M:%S')}] 渲染失败: {e}")
        time.sleep(0.8)


if __name__ == "__main__":
    main()
