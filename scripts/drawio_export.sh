#!/usr/bin/env bash
# drawio_export.sh — 批量把 Mermaid(.mmd) 经 draw.io 无头导出为 PNG + 原生 .drawio 源
# 用法:
#   bash drawio_export.sh <dir>            # 处理 dir 下所有 *.mmd -> *.png + *.drawio
#   bash drawio_export.sh a.mmd b.mmd      # 处理指定文件
# 依赖: draw.io Desktop(shim 在 ~/scoop/shims/ 或 PATH 中的 draw.io)
set -euo pipefail

# 定位 draw.io 可执行:优先 PATH,否则用 scoop shim 绝对路径
if command -v draw.io >/dev/null 2>&1; then
  DRAWIO="draw.io"
elif [ -x "$HOME/scoop/shims/draw.io" ]; then
  DRAWIO="$HOME/scoop/shims/draw.io"
else
  echo "ERROR: 找不到 draw.io (scoop install drawio 或将其加入 PATH)" >&2
  exit 1
fi

# 收集目标 .mmd 文件
files=()
if [ $# -ge 1 ]; then
  for a in "$@"; do
    if [ -d "$a" ]; then
      while IFS= read -r f; do files+=("$f"); done < <(find "$a" -maxdepth 1 -name '*.mmd' -o -name '*.mermaid' | sort)
    elif [ -f "$a" ]; then
      files+=("$a")
    fi
  done
else
  # 默认当前目录
  while IFS= read -r f; do files+=("$f"); done < <(find . -maxdepth 1 -name '*.mmd' -o -name '*.mermaid' | sort)
fi

if [ ${#files[@]} -eq 0 ]; then
  echo "无 .mmd/.mermaid 文件可处理" >&2
  exit 0
fi

for src in "${files[@]}"; do
  dir=$(dirname "$src")
  base=$(basename "$src"); base="${base%.*}"
  png="$dir/$base.png"
  xml="$dir/$base.drawio"
  echo ">> $src -> $png + $xml"
  "$DRAWIO" -x -f png -o "$png" "$src" 2>&1 | sed 's/^/   /'
  "$DRAWIO" -x -f xml -o "$xml" "$src" 2>&1 | sed 's/^/   /'
done
echo "完成: 共处理 ${#files[@]} 个图"
