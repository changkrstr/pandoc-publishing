# Mermaid 样式模板(去 AI 模板感,黑白高对比,16px)

直接复用以下 `%%{init}%%` + `classDef` 块。注意:**`classDef` 必须写在 `graph` 声明之后**,
写在 init 块后、graph 前会报 `No diagram type detected ...` 渲染失败。
`erDiagram` 不认 `classDef`,ER 图只能靠 init 的 `themeVariables` 调外观。

```markdown
%%{init: {
  "theme": "base",
  "themeVariables": {
    "fontFamily": "Microsoft YaHei", "fontSize": "16px",
    "primaryColor": "#ffffff", "primaryBorderColor": "#000000",
    "primaryTextColor": "#000000", "lineColor": "#000000",
    "edgeLabelBackground": "#ffffff", "clusterBkg": "#ffffff"
  },
  "flowchart": {"curve": "linear", "nodeSpacing": 36, "rankSpacing": 48}
}}%%
graph LR
    A["普通节点"] --> B{"决策节点"}
    classDef norm fill:#ffffff,stroke:#9a9a9a,stroke-width:1.2px,color:#333333
    classDef accent fill:#eef3fa,stroke:#5a7fa6,stroke-width:1.2px,color:#1f3b57
    classDef decision fill:#fdf6e3,stroke:#b59a5a,stroke-width:1.2px,color:#5c4a1e
    classDef warn fill:#fdf0e6,stroke:#b57a4a,stroke-width:1.2px,color:#5c3a24
    classDef concl fill:#eef6ee,stroke:#7aa37a,stroke-width:1.2px,color:#2c4a2c
    class A norm
    class B decision
```

配色语义:norm 白底灰边(普通)、accent 淡蓝(核心任务/推荐)、decision 米黄(菱形判断)、
warn 淡橙(瓶颈/排队)、concl 淡绿(结论)。用户偏好字体 16px 不降;本机用纯黑白
(`primaryBorderColor/lineColor/primaryTextColor/primaryColor` 全 `#000000`/`#ffffff`,
灰阶仅 classDef 区分),subgraph 标题也走黑白。

分辨率:`mmdc -s 5`(不是 `-w`);`-p` 必须 Windows 路径。嵌入宽度:方形流程图 90%、架构图
85%、ER 图 70%。图题分页时优先降 width,不降字体。布局:`graph LR` 外层 + subgraph 内
`direction TB` 接近方形避免分页。详见 `references/mermaid.md`。
