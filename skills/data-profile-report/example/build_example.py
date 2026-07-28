#_*_coding:utf-8_*_
"""最小可运行样例:演示 data-profile-report skill 的全部图表与组件。
用一份与业务无关的通用假数据(各地区销售/达标画像),展示每种图表适用的数据形态。
运行: python3 build_example.py  ->  example_report.html
把假数据换成你的真实统计结果、按需增删 section 即可。
"""
import sys
import os

# 让本样例能找到 assets 下的 report_charts
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'assets'))
from report_charts import (Report, hbar, cov_bars, donut, stacked_rows,
                           quality_rank_bars, table, fold, fmt, pct)

# ==== 通用假数据(替换成你的真实统计结果) ====
# 1) 类目排名:各品类销量
category = [("电子产品", 5958), ("家居", 5380), ("服饰", 4134),
            ("食品", 3509), ("图书", 2886), ("运动", 2857)]
TOTAL = sum(v for _, v in category)

# 2) 占比构成(≤7 类):渠道来源
channel = [("直营", 23183), ("分销", 11990), ("电商", 6219),
           ("批发", 4527), ("其它", 2105)]

# 3) 各分组比率:各区域目标达成率
region_rate = [{"name": "华东", "total": 100000, "hit": 88000, "cov": 88.0},
               {"name": "华北", "total": 120000, "hit": 100000, "cov": 83.3},
               {"name": "华南", "total": 300000, "hit": 120000, "cov": 40.0},
               {"name": "西部", "total": 500000, "hit": 90000, "cov": 18.0}]

# 4) 分组 × 分级 交叉:各区域客户满意度分级(1差~5好)
satisfaction = [
    ("华东", 4134, {"5": 1600, "4": 1585, "3": 560, "2": 284, "1": 105}),
    ("华南", 3508, {"5": 300, "4": 633, "3": 890, "2": 999, "1": 686}),
    ("华北", 5951, {"5": 2100, "4": 2003, "3": 934, "2": 546, "1": 368}),
]
sat_avg = 60  # 全体"满意(4+5)"占比,用作参考虚线

# ==== 组装报告 ====
r = Report("数据画像 · 样例报告",
           "本样例演示各类画像图表：类目排名 / 占比构成 / 分组比率 / 分组交叉 / KPI / 可排序表 / 折叠区。"
           "数据来源：通用示例数据（占位）。")

r.toc([("s1", "1 总览"), ("s2", "2 分布与构成"),
       ("s3", "3 分组比率"), ("s4", "4 分组交叉")])

# S1 总览 KPI(数字滚动)
r.section("s1", "1", "总览")
r.kpi_grid([
    (fmt(TOTAL), "样本总量", "口径：统计区间内全部记录"),
    ("62.4%", "整体达成率", "达标数 / 目标数"),
    (fmt(1284), "待改进项", "低于阈值的分组"),
    ("5", "覆盖区域", "纳入统计的分组数"),
], cols=4)
r.note("<b>本节口径：</b>每个关键指标都应标注分子/分母/数据来源；估计值要写明误差范围。", kind="info")
r.end_section()

# S2 分布(hbar) + 构成(donut)
r.section("s2", "2", "分布与构成", focus=True)
r.h3("2.1 类目排名（hbar：谁多谁少）")
r.html('<div class="chart">' + hbar(category, TOTAL, n=20) + '</div>')
r.h3("2.2 渠道占比构成（donut：份额）")
r.html(donut(channel))
r.end_section()

# S3 分组比率(cov_bars)
r.section("s3", "3", "各分组比率")
r.h3("3.1 各区域目标达成率（cov_bars：达标率进度条）")
r.html('<div class="chart">' + cov_bars(region_rate) + '</div>')
r.note("进度条按比率高低着色（绿高 / 橙中 / 红低）；阈值可按具体语义调整解读。", kind="")
r.end_section()

# S4 分组交叉:堆叠 vs 排序两种画法
r.section("s4", "4", "分组交叉（两种画法对比）")
seg = ["1", "2", "3", "4", "5"]
segnm = {"1": "很不满意", "2": "不满意", "3": "一般", "4": "满意", "5": "很满意"}
segcol = {"1": "#dc2626", "2": "#f59e0b", "3": "#cbd5e1", "4": "#60a5fa", "5": "#1e3a8a"}

r.h3("4.1 完整构成（stacked_rows：看每行内部各分级占比）")
r.html('<div class="chart">' + stacked_rows(
    satisfaction, seg, segnm, segcol, {"4", "5"}, "该组 满意(4+5) 占比") + '</div>')

r.h3("4.2 按满意度排序（quality_rank_bars：要比较排序时更易读）")
r.html('<div class="chart">' + quality_rank_bars(
    satisfaction, {"4", "5"}, seg, segnm, segcol,
    metric_label="满意(4+5) 占比", avg_line=sat_avg) + '</div>')
r.note("同一份交叉数据两种画法：4.1 看每行完整构成，4.2 按“满意占比”排序、带均值虚线，"
       "一眼看出哪组最好/最差。要横向比较排序时优先用后者。", kind="info")

# 可排序明细表(点表头排序;数值列传 (显示值, 排序值) 元组)
r.h3("附：可排序明细表（点表头切换升降序）")
rows = [[name, (fmt(v), v), (pct(v, TOTAL), v / TOTAL)] for name, v in category]
r.html(table(["品类", "销量", "占比"], rows, sortable=True))

# 折叠区(收纳次要/冗长明细)
r.html(fold("点击展开：次要明细",
            table(["项", "值"], [["示例A", "123"], ["示例B", "456"]])))
r.end_section()

size = r.save("example_report.html",
              footer="样例报告 · 由 data-profile-report skill 生成 · 完全自包含单文件")
print(f"[OK] example_report.html ({size:,} bytes)")
