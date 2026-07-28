# viz-skills

把「一堆统计结果」或「一份讲稿」变成**单文件、可交互、亮色专业风格**的 HTML 的两个 Agent Skill。

零依赖：内联 CSS + 内联 SVG + 原生 JS，**不用 CDN、不用 npm、不用构建**。产物是一个 `.html`，离线双击就能开，可以直接发给别人。

| Skill | 做什么 | 适用场景 |
|---|---|---|
| [`data-profile-report`](skills/data-profile-report/) | 数据画像 / 分布分析报告（Python 生成） | 分布、占比、排名、覆盖率、分组交叉、缺口、时间趋势 |
| [`scroll-deck`](skills/scroll-deck/) | 滚动式演示 deck（一屏一页的网页 PPT） | 论文分享、技术方案讲解、项目汇报 |

## 效果预览

仓库里两个文件直接用浏览器打开就是 demo，不用装任何东西：

- `skills/data-profile-report/example/example_report.html` — 报告样例：KPI 卡片数字滚动、横条排名、环形占比、覆盖率条、100% 堆叠交叉、可点表头排序的表格、`<details>` 折叠、可跳转目录。
- `skills/scroll-deck/assets/deck_template.html` — deck 骨架（同时也是新建 deck 的起手模板）：12 页示例，顶部阅读进度条、右上角页码角标、方向键/空格翻页、滚动渐显、进视口才绘制的图表、可点开的手风琴、术语 hover 词条、3D 翻转卡。

## 安装

两个 skill 都遵循 `SKILL.md` + YAML frontmatter 的约定，放进 agent 的 skills 目录即可（Claude Code / Kiro 等读 `~/.claude/skills/`）：

```bash
git clone https://github.com/KrystalJin1/html_viz-skills.git
mkdir -p ~/.claude/skills
cp -r html_viz-skills/skills/* ~/.claude/skills/
```

装好后按自然语言触发，不用记命令：

- 「把这份统计结果做成可视化报告」→ 触发 `data-profile-report`
- 「照这个风格做个 XX 的论文分享 / 技术分享 PPT」→ 触发 `scroll-deck`

## 不用 agent 也能直接用

**报告**：`import` 图表库，自己拼装。

```python
import sys
sys.path.insert(0, "skills/data-profile-report/assets")
from report_charts import Report, hbar, donut, cov_bars, table

r = Report("报告标题", "一句话说明回答哪几个问题 + 数据来源")
r.toc([("s1", "1 总览"), ("s2", "2 分布")])

r.section("s1", "1", "总览")
r.kpi_grid([("1,234", "总量", "口径说明"), ("41.6%", "占比", "分子/分母")])
r.note("<b>本节口径：</b>指标定义与边界。", kind="info")
r.end_section()

r.section("s2", "2", "分布", focus=True)
r.html('<div class="chart">' + hbar([("A", 100), ("B", 60)], total=160) + '</div>')
r.end_section()

r.save("报告.html", footer="数据来源 XXX")
```

跑一遍完整样例：`cd skills/data-profile-report/example && python build_example.py`（只用标准库，无第三方依赖）。

**Deck**：复制 `skills/scroll-deck/assets/deck_template.html`，改 `<script>` 顶部那几个数据数组（`PIPE` / `HBARS` / `RANK` / `FUNNEL` / `LINE`）和各页文字，删掉不要的 `<section>`。所有绘制函数都带 `if(!el) return` 守卫，删页面不会报错。

## 设计约定

这套风格是反复迭代收敛下来的，两个 skill 共用同一套硬性约定：

1. **亮色主题**，禁深色。共用色板：

   | 用途 | 色值 |
   |---|---|
   | 背景 / 卡片 | `#f4f6fa` / `#ffffff`（圆角 18px + 柔和阴影） |
   | 主色（蓝） | `#1d4ed8` |
   | 强调（绿） | `#059669` |
   | 警示（橙） | `#d97706` |
   | 点睛（紫，deck 的招牌重点色） | `#7c3aed` |

   换配色只改 `:root` / `THEME_CSS` 里的 CSS 变量即可。

2. **完全自包含单文件**。图片一律 base64 `data:` URI 内嵌；默认不引第三方库（真要更炫的动画，就把轻量纯 JS 库的压缩源码整段粘进 `<script>`，仍保持单文件；绝不引需要构建或绑框架的东西）。
3. **正式书面语，零对话痕迹**。产物里不出现口语化的对话词，生成后用 grep 复查为 0。
4. **不编造数字**。只用核实过的数据，估计值要写明区间和口径。
5. **口径必须写清**。每个关键指标标注分子 / 分母 / 数据来源 / 边界，报告末尾附完整口径表。
6. **可交互但不炫技**：滚动渐显、数字滚动、表头排序、折叠、tooltip，全部用原生 CSS 过渡 + 一小段 JS 实现。

## 图表 / 组件对照表

`data-profile-report`（Python，`report_charts.py`）：

| 数据形态 | 函数 |
|---|---|
| 类目排名（谁多谁少） | `hbar` |
| 占比构成（≤7 类） | `donut` |
| 各分组的比率 / 达标率 | `cov_bars` |
| 分组 × 分级 的完整构成 | `stacked_rows` |
| 分组 × 分级 且要横向比较排序 | `quality_rank_bars` |
| 头部数字概览 | `Report.kpi_grid` |
| 可点表头排序的明细 | `table(..., sortable=True)` |
| 冗长 / 次要明细 | `fold()` |

`scroll-deck`（HTML/JS，模板里都有现成示例）：

| 想表达 | 用什么 |
|---|---|
| 头部数字概览 | `.kpi` / `.big` 卡片 |
| 类目排名 | `hbars(elId, rows, color)` |
| 多列可切换排序的方案对比 | `rankTable(elId, sortKey)` + `.btn` |
| 漏斗 / 逐级筛减 | `drawFunnel(elId, rows)` |
| 分步骤流程（可点看详情） | `.pipe` / `.pstep` + `setPipe(i)` |
| 不带数字的流程箭头 | `.flow` / `.fnode` / `.farr` |
| 举例「保留 vs 丢弃」 | `.qex.keep` / `.qex.drop` |
| 两侧对照 | `.asym` / `.aside` + VS |
| 折线趋势（少量点、自绘） | `lineDecay(svgId, data, cols)` |
| 相关工作 / FAQ 可点开 | `.wk` 手风琴 |
| 术语通俗解释 | `.gl` + `.tip` hover 词条 |
| 正 / 反两面 | `.flip` 3D 翻转卡 |
| 外部图 / 论文原图 | `.figbox` + base64 `<img>` |

## 目录结构

```
skills/
├── data-profile-report/
│   ├── SKILL.md                  # 风格约定、图表选型、生成流程
│   ├── assets/report_charts.py   # 内联 SVG 图表函数 + Report 组装器 + 主题 CSS/JS
│   └── example/
│       ├── build_example.py      # 假数据跑通全部图表的最小样例
│       └── example_report.html   # 上面脚本的产物，可直接打开
└── scroll-deck/
    ├── SKILL.md                  # 风格约定、组件对照表、原图内嵌做法、自检清单
    └── assets/deck_template.html # 12 页骨架模板（也是 demo）
```

## 把外部图 / 论文原图放进单文件

PDF 里的图想保留在单文件里，流程是：PyMuPDF 定位裁切 → PIL 压缩 → base64 注入占位符。

```python
import fitz, base64
from PIL import Image
page = fitz.open("paper.pdf")[8]
page.get_pixmap(matrix=fitz.Matrix(4, 4), clip=fitz.Rect(86, 88, 524, 252)).save("fig.png")
im = Image.open("fig.png").quantize(colors=128, method=Image.FASTOCTREE).convert("P")
im.save("fig_q.png", optimize=True)          # 线条图通常能压到几十 KB
b64 = base64.b64encode(open("fig_q.png", "rb").read()).decode()
html = open("deck.html", encoding="utf-8").read().replace("__FIG_SRC__", "data:image/png;base64," + b64)
open("deck.html", "w", encoding="utf-8").write(html)
```

注意折线图不要用 LANCZOS 放大重采样，反锯齿会引入大量颜色反而让体积变大；量化（quantize）才是有效的。

## License

MIT，见 [LICENSE](LICENSE)。
