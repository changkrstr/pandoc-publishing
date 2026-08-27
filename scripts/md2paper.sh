#!/usr/bin/env bash
# md2paper — markdown 论文一键编译 Word / PDF(可移植版)
#
# 用法:
#   md2paper.sh paper.md           # 同时生成 paper.docx 与 paper.pdf
#   md2paper.sh paper.md docx      # 仅 Word
#   md2paper.sh paper.md pdf       # 仅 PDF(保留 paper.tex 中间文件)
#   md2paper.sh --check            # 自检工具链与资产
#
# 依赖:
#   pandoc + pandoc-crossref(编译工具)
#   texlive(xelatex + ctex,PDF 输出)
#   python + pymupdf(tikz2png/tikz_core 转 PNG)
#
# 资产查找顺序(工具只随 skill 目录存一份,不部署到本机):
#   $MD2PAPER_TOOLKIT → 脚本同目录 → ../templates → ../scripts
#   → ~/repos/writing-toolkit(历史回退)
#   想全局用:把整个 scripts/ 目录拷到自己的 bin(脚本与其 Python 实现须同目录)
#
# 特性:
#   - 图表/公式交叉引用(pandoc-crossref,中文编号;metadata 键必须 crossrefYaml 驼峰)
#   - reference-doc 全局样式(缺失回退 pandoc 默认)
#   - 表题 Unicode ε 经 latex-header.tex 映射为数学模式
#   - PDF 用 xelatex 编译两遍(解决交叉引用 Label(s) may have changed)
#   - TikZ/mermaid 图一律"先出图后插入":tikz2png.sh / mmdc 渲染 PNG,
#     md 里用 ![图题](figs/x.png){#fig:x width=80%} 引用,无需任何 filter
#
# Windows 注意:传给 Windows 程序(pandoc.exe/xelatex.exe)的路径必须
# 用 cygpath -w 转成 Windows 风格,MSYS 路径(/c/...)会被拒绝。

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

find_asset() {
  local name="$1" d
  for d in "${MD2PAPER_TOOLKIT:-}" "$SCRIPT_DIR" \
           "$SCRIPT_DIR/../templates" "$SCRIPT_DIR/../scripts" \
           "$HOME/repos/writing-toolkit" "$HOME/repos/writing-toolkit/templates"; do
    [ -n "$d" ] && [ -f "$d/$name" ] && { echo "$d/$name"; return 0; }
  done
  return 1
}

CROSSREF_YAML="$(find_asset pandoc-crossref.yaml)" || { echo "错误: 找不到 pandoc-crossref.yaml"; exit 1; }
HEADER="$(find_asset latex-header.tex)" || HEADER=""
REFDOC="$(find_asset reference-doc.docx)" || REFDOC=""

if [ "${1:-}" = "--check" ]; then
  echo "== 资产 =="
  echo "  pandoc-crossref.yaml:  $CROSSREF_YAML"
  echo "  latex-header.tex:      ${HEADER:-未找到(仅影响 PDF 的 ε 映射/页码)}"
  echo "  reference-doc.docx:    ${REFDOC:-未找到(用 pandoc 默认样式)}"
  if find_asset tikz_core.py >/dev/null; then
    echo "  tikz 工具(tikz2png/tikzprev): OK"
  else
    echo "  tikz 工具(tikz2png/tikzprev): 缺失(与 md2paper.sh 同目录或 ../scripts)"
  fi
  echo "== 工具 =="
  for t in pandoc pandoc-crossref xelatex python; do
    if command -v "$t" >/dev/null 2>&1; then echo "  $t: OK ($(command -v "$t"))"; else echo "  $t: 缺失"; fi
  done
  if python -c "import pymupdf" >/dev/null 2>&1; then echo "  pymupdf: OK"; else echo "  pymupdf: 缺失(pip install pymupdf)"; fi
  exit 0
fi

MD="${1:?用法: md2paper.sh paper.md [docx|pdf|all] 或 --check}"
FMT="${2:-all}"
[ -f "$MD" ] || { echo "错误: 找不到 $MD"; exit 1; }

YAML_WIN="$(cygpath -w "$CROSSREF_YAML")"

# 在 md 所在目录运行(图片相对路径)
cd "$(dirname "$MD")"
BASE="$(basename "$MD" .md)"
MDNAME="$(basename "$MD")"

command -v pandoc >/dev/null || { echo "错误: 未安装 pandoc"; exit 1; }
command -v pandoc-crossref >/dev/null || { echo "错误: 未安装 pandoc-crossref"; exit 1; }

if [[ "$FMT" == "all" || "$FMT" == "docx" ]]; then
  REFDOC_WIN=""
  [ -n "$REFDOC" ] && REFDOC_WIN="$(cygpath -w "$REFDOC")"
  echo "[1/2] 编译 $BASE.docx ..."
  pandoc "$MDNAME" -o "$BASE.docx" \
    -F pandoc-crossref -M "crossrefYaml=$YAML_WIN" \
    ${REFDOC_WIN:+--reference-doc="$REFDOC_WIN"}
  echo "      完成: $BASE.docx"
fi

if [[ "$FMT" == "all" || "$FMT" == "pdf" ]]; then
  command -v xelatex >/dev/null || { echo "错误: 未安装 xelatex(texlive)"; exit 1; }
  [ -n "$HEADER" ] || { echo "错误: 找不到 latex-header.tex"; exit 1; }
  HEADER_WIN="$(cygpath -w "$HEADER")"
  echo "[2/2] 编译 $BASE.pdf(xelatex ×2)..."
  pandoc "$MDNAME" -s -t latex -o "$BASE.tex" \
    -F pandoc-crossref -M "crossrefYaml=$YAML_WIN" -H "$HEADER_WIN" \
    --number-sections \
    -V documentclass=ctexart -V geometry:margin=2.5cm -V fontsize=12pt
  xelatex -interaction=nonstopmode "$BASE.tex" >/dev/null 2>&1 || true
  xelatex -interaction=nonstopmode "$BASE.tex" >/dev/null
  echo "      完成: $BASE.pdf(中间文件 $BASE.tex 已保留)"
fi

echo "全部完成。"
