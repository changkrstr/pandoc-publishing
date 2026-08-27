#!/usr/bin/env bash
# tikzprev — 单张 TikZ 图即时预览(可移植版)
# 用法:
#   tikzprev.sh <md文件> [fig-id] [-w]
#     fig-id: 预览指定 #fig:id 的代码块(默认第一个 tikz 块)
#     -w: watch 模式,md 保存后自动重渲染(浏览器页自动刷新)
# 示例:
#   tikzprev.sh A题论文.md fig:des
#   tikzprev.sh A题论文.md fig:des -w
# 依赖: texlive(xelatex + ctex), python + pymupdf(tikz_core.py 同目录)
# 注意: 脚本与其 Python 实现(tikzprev.py + tikz_core.py)放在同一目录,
#       不要单独拷走其中一个。

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="$SCRIPT_DIR/tikzprev.py"
[ -f "$PY" ] || { echo "错误: 找不到 $PY(需与 tikzprev.sh 同目录)"; exit 1; }
exec python "$(cygpath -w "$PY")" "$@"
