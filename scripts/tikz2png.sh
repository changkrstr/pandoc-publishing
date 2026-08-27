#!/usr/bin/env bash
# tikz2png — md 内嵌 TikZ 代码块 → PNG + 替换为图片语法(先出图后插入)
# 用法:
#   tikz2png.sh <md文件> [fig-id] [--keep] [--regen]
#     fig-id: 只处理指定 #fig:id(默认全部)
#     --keep: 只渲染不替换 md
#     --regen: 重编译 tikz_src/ 下已导出源文件(改图后刷新 PNG)
# 示例:
#   tikz2png.sh A题论文.md            # 全部代码块出图+替换 md
#   tikz2png.sh A题论文.md fig:des    # 只处理一张
#   tikz2png.sh A题论文.md --regen    # 改完 tikz_src/ 后刷新全部 PNG
# 依赖: texlive(xelatex + ctex), python + pymupdf
# 之后编译文档: md2paper.sh(无需 filter)
# 注意: 脚本与其 Python 实现(tikz2png.py + tikz_core.py)放在同一目录,
#       不要单独拷走其中一个。

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="$SCRIPT_DIR/tikz2png.py"
[ -f "$PY" ] || { echo "错误: 找不到 $PY(需与 tikz2png.sh 同目录)"; exit 1; }
exec python "$(cygpath -w "$PY")" "$@"
