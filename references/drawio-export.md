# Draw.io 导出实战笔记(drawio-export)

补充 SKILL.md「Draw.io 绘图支持」章节的会话级细节:命令清单、实测尺寸、无视觉模型时的
验证方法。2026-08-27 在 Windows(MSYS/git-bash)+ draw.io 31.1.8 + drawio-mcp 1.5.0 实测。

## 1. 安装 / 注册(一次性)

```bash
# draw.io Desktop(无头导出需要, scoop 安装)
scoop install drawio
# 验证: draw.io --version -> draw.io 31.1.8, shim 在 ~/scoop/shims/draw.io

# drawio-mcp(MCP 交互编辑, 注册进 ~/.config/mcp/mcp.json)
#   { "mcpServers": { "drawio": { "command": "npx", "args": ["-y","@drawio/mcp"] } } }
# 验证: npx -y @drawio/mcp --help -> 输出 drawio-mcp 1.5.0 帮助
```

## 2. 线路 A 无头导出(核心命令)

draw.io 31.x 的 `-x` 导出**原生吃 Mermaid 输入**(.mmd/.mermaid),无需 mermaid-cli、
无需浏览器。一次调用可指定输出格式 png/svg/pdf/xml(`.drawio` 即 xml)。

```bash
export PATH="$HOME/scoop/shims:$PATH"   # 让 draw.io 在 PATH
draw.io -x -f png  -o out.png  src.mmd
draw.io -x -f xml  -o out.drawio src.mmd   # 原生可编辑源(务必保留)
draw.io -x -f svg  -o out.svg src.mmd
```

批量脚本已固化在 `scripts/drawio_export.sh`(处理目录或指定文件, 产出 png+drawio)。
调用:`bash scripts/drawio_export.sh docs/diagrams`。

**坑**:MSYS 下若 `draw.io` 不在 PATH, 写绝对路径 `C:/Users/chang/scoop/shims/draw.io`
(不要用 `/c/Users/...` 的 MSYS 路径给原生程序)。脚本内部已 fallback 到该 shim。

## 3. 实测导出尺寸(CKM 食刻享文档, 供排版避免图题分页)

| 图类型 | mermaid 语法 | 输出尺寸(px) | 建议 width |
|---|---|---|---|
| 功能模块图 | `graph TD` 顶层+5子节点 | 1780×266 | 85% |
| 数据流图 | `flowchart TD` | 1299×317 | 85% |
| CDM | `erDiagram`(5 实体) | 410×887 | 70% |
| PDM | `erDiagram`(5 表+字段) | 920×1274 | 70%(可能图题分页→降到 60%) |

ER 图天然纵向堆叠, 字段越多越高; 图题分页时优先降 width, 不要降字体(用户偏好 22px,2026-08-29 起)。

## 4. 无视觉模型时的导出完整性验证(关键技巧)

本环境视觉模型返回 403(region unavailable), 无法人眼核对 PNG。改用程序化验证:

```bash
# (a) PNG 尺寸
python -c "from PIL import Image; print(Image.open('x.png').size)"
# (b) 节点文字是否全部进入 .drawio 源(mermaid 节点标签会被写入 mxGraphModel 的 value)
for s in "用户端" "管理端" "TB_ORDER_DETAIL" "FK" "PK"; do
  grep -q "$s" x.drawio && echo "OK $s" || echo "MISS $s"
done
```
两个条件同时满足 = 导出内容完整。此法在本次 4 张图全部通过。

## 5. 与 pandoc-crossref 接法

线路 A 的 PNG 用标准图片语法嵌入, 图题自动编号、可 `@fig:xxx` 引用:

```markdown
![功能模块图](diagrams/func.png){#fig:func width=85%}
```

编译走 `md2paper.sh`(纯 pandoc + crossref, 无 filter)。

**课程作业场景**:用户要求"稍后替换为 PowerDesigner 图片"时, 在 mermaid 图位插入
draw.io 预览 PNG + 显式说明"正式提交替换为 PowerDesigner 导出图", 并保留 .mmd 源与
.drawio 源供后续改图。不要删掉 mermaid 代码块(留作源)。

## 6. 选型

- 最少 AI 痕迹、字体与正文一致 → TikZ(tikz2png)
- 快、代码生成、能交互改 → draw.io 无头导出(线路 A) 或 draw.io MCP(线路 B)
- mermaid-cli(mmdc)仅用于需要 SVG/PDF 且不要 draw.io 的场景
