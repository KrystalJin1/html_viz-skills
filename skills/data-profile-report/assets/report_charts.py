#_*_coding:utf-8_*_
"""数据画像报告·内联 SVG 图表与主题(零依赖,自包含单文件 HTML)。
用法:
    from report_charts import Report
    r = Report("标题", "副标题一句话")
    r.toc([("s1","1 总览"), ("s2","2 分布")])
    r.section("s1", "1", "总览")
    r.kpi_grid([("48,569,026","全量对象","来源说明"), ...])
    r.note("口径说明...", kind="info")
    r.html(hbar([("医学",5958),("生物",5380)], total=50104))
    r.end_section()
    r.save("报告.html")
所有图表函数也可单独 import 使用,返回 HTML 字符串。
"""
import html as _html
import math

# ================= 主题 / 交互 =================
THEME_CSS = """
body{margin:0;background:#f4f6fa;color:#172033;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Arial,"Microsoft YaHei",sans-serif;line-height:1.62}
.wrap{max-width:1180px;margin:0 auto;padding:34px 26px 70px}
h1{font-size:29px;margin:0 0 6px}
h2{font-size:21px;margin:0 0 15px}
h3{font-size:15.5px;margin:18px 0 8px;color:#1f3a5f}
.sub{color:#5d687a;margin-bottom:24px;font-size:14px}
.toc{background:#fff;border:1px solid #e5e9f0;border-radius:10px;padding:15px 20px;margin-bottom:22px;font-size:14px;line-height:2.1}
.toc a{color:#1d4ed8;text-decoration:none;margin-right:18px;white-space:nowrap}
.toc a:hover{text-decoration:underline}
.card{background:#fff;border:1px solid #e5e9f0;border-radius:11px;padding:22px 24px;margin-bottom:20px;opacity:0;transform:translateY(14px);transition:opacity .5s ease,transform .5s ease}
.card.in{opacity:1;transform:none}
.card h2 .num{display:inline-block;min-width:27px;height:27px;line-height:27px;text-align:center;background:#1d4ed8;color:#fff;border-radius:6px;font-size:14px;margin-right:11px}
.card.focus{border:2px solid #1d4ed8;box-shadow:0 2px 14px rgba(29,78,216,.08)}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:13px;margin-bottom:8px}
.grid5{display:grid;grid-template-columns:repeat(5,1fr);gap:12px}
.kpi{background:#fff;border:1px solid #e5e9f0;border-radius:10px;padding:17px}
.kpi-val{font-size:25px;font-weight:700;color:#123b6d}
.kpi-lbl{font-size:13px;color:#475467;margin-top:5px}
.kpi-sub{font-size:12px;color:#98a2b3;margin-top:3px}
.note{background:#fff7ed;border:1px solid #fed7aa;border-radius:8px;padding:12px 15px;margin:13px 0;font-size:13.5px}
.note.bad{background:#fef3f2;border-color:#fecaca}
.note.ok{background:#f0fdf4;border-color:#bbf7d0}
.note.info{background:#eff6ff;border-color:#bfdbfe}
table{width:100%;border-collapse:collapse;background:#fff;font-size:13.5px}
th,td{border-bottom:1px solid #edf0f5;padding:8px 11px;text-align:left;vertical-align:top}
th{background:#f8fafc;color:#344054;font-weight:600}
th.sortable{cursor:pointer;user-select:none}
th.sortable:hover{background:#eef2f7}
th.sortable::after{content:" \\2195";color:#cbd5e1;font-size:11px}
.mono{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12px;color:#344054;word-break:break-all}
.chart{margin:10px 0 4px}
.small{font-size:12.5px;color:#667085}
.two{display:grid;grid-template-columns:1fr 1fr;gap:20px}
.donut-wrap{display:flex;align-items:center;gap:18px;flex-wrap:wrap}
.legend{font-size:12.5px}
.legend .lg{margin:3px 0;color:#344054}
.legend .lg span{display:inline-block;width:11px;height:11px;border-radius:2px;margin-right:7px;vertical-align:middle}
details.fold{border:1px solid #e5e9f0;border-radius:8px;margin:12px 0;background:#fbfcfe}
details.fold>summary{cursor:pointer;padding:11px 15px;font-weight:600;color:#1f3a5f;font-size:14.5px;list-style:none;user-select:none}
details.fold>summary::-webkit-details-marker{display:none}
details.fold>summary::before{content:"\\25b8 ";color:#94a3b8}
details.fold[open]>summary::before{content:"\\25be "}
details.fold>summary:hover{background:#f1f5f9}
details.fold .fold-body{padding:4px 15px 15px}
svg rect[data-seg]{transition:opacity .15s}
svg:hover rect[data-seg]{opacity:.85}
@media(max-width:900px){.grid,.grid5{grid-template-columns:repeat(2,1fr)}.two{grid-template-columns:1fr}}
"""

THEME_JS = """
// 滚动渐显
(function(){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{threshold:.08});
document.querySelectorAll('.card').forEach(function(c){io.observe(c)});})();
// KPI 数字滚动
(function(){function run(el){var t=el.getAttribute('data-val');var num=parseFloat(t.replace(/[^0-9.]/g,''));if(!isFinite(num)){el.textContent=t;return;}
var suf=t.replace(/[0-9.,\\s]/g,'');var dec=(t.split('.')[1]||'').replace(/[^0-9]/g,'').length;var st=null,dur=900;
function step(ts){if(!st)st=ts;var p=Math.min((ts-st)/dur,1);var v=num*(0.5-0.5*Math.cos(Math.PI*p));
el.textContent=(dec?v.toFixed(dec):Math.round(v).toLocaleString())+suf;if(p<1)requestAnimationFrame(step);}requestAnimationFrame(step);}
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){run(e.target);io.unobserve(e.target)}})},{threshold:.5});
document.querySelectorAll('.kpi-val[data-val]').forEach(function(el){io.observe(el)});})();
// 表格排序(带 data-sortable 的 table)
(function(){document.querySelectorAll('table[data-sortable]').forEach(function(tb){
var ths=tb.querySelectorAll('thead th');ths.forEach(function(th,ci){th.classList.add('sortable');var dir=1;
th.addEventListener('click',function(){var rows=Array.prototype.slice.call(tb.tBodies[0].rows);
rows.sort(function(a,b){var x=a.cells[ci].getAttribute('data-v')||a.cells[ci].textContent;var y=b.cells[ci].getAttribute('data-v')||b.cells[ci].textContent;
var nx=parseFloat(String(x).replace(/[^0-9.\\-]/g,'')),ny=parseFloat(String(y).replace(/[^0-9.\\-]/g,''));
if(isFinite(nx)&&isFinite(ny))return (nx-ny)*dir;return String(x).localeCompare(String(y),'zh')*dir;});
dir*=-1;rows.forEach(function(r){tb.tBodies[0].appendChild(r)});});});});})();
"""


# ================= 基础工具 =================
def esc(x):
    return _html.escape(str(x))


def fmt(n):
    if n is None:
        return '-'
    if isinstance(n, float):
        return f'{n:.2f}'
    return f'{int(n):,}'


def pct(a, b):
    return f'{a / b * 100:.2f}%' if b else '-'


# ================= 图表函数 =================
def hbar(items, total=None, n=20, color='#3867d6', unit=''):
    """水平条形图。items=[(name,val)]。给 total 则右侧显示占比。"""
    items = list(items)[:n]
    if not items:
        return ''
    mx = max(v for _, v in items) or 1
    rowh, padl, w = 26, 240, 760
    barw = w - padl - 120
    h = rowh * len(items) + 10
    svg = [f'<svg viewBox="0 0 {w} {h}" width="100%" style="max-width:{w}px">']
    for i, (name, val) in enumerate(items):
        y = i * rowh + 6
        bw = max(2, int(barw * val / mx))
        nm = esc(name)[:24]
        svg.append(f'<text x="0" y="{y+14}" font-size="12.5" fill="#344054">{nm}</text>')
        svg.append(f'<rect x="{padl}" y="{y+3}" width="{bw}" height="15" rx="3" fill="{color}"><title>{nm}: {fmt(val)}</title></rect>')
        lab = f'{fmt(val)} · {pct(val, total)}' if total else f'{fmt(val)}{unit}'
        svg.append(f'<text x="{padl+bw+6}" y="{y+15}" font-size="11" fill="#667085">{lab}</text>')
    svg.append('</svg>')
    return '\n'.join(svg)


def cov_bars(items, n=20):
    """覆盖率横条。items=[{name,total,hit,cov}]，hit=命中数(兼容旧字段名 has_bos)。绿≥60/橙≥30/红<30。"""
    items = list(items)[:n]
    if not items:
        return ''
    rowh, padl, w = 30, 230, 760
    barw = w - padl - 150
    h = rowh * len(items) + 10
    svg = [f'<svg viewBox="0 0 {w} {h}" width="100%" style="max-width:{w}px">']
    for i, it in enumerate(items):
        y = i * rowh + 6
        c = it.get('cov', 0) or 0
        bw = max(2, int(barw * c / 100))
        nm = esc(it['name'])[:22]
        svg.append(f'<text x="0" y="{y+16}" font-size="12.5" fill="#344054">{nm}</text>')
        svg.append(f'<rect x="{padl}" y="{y+5}" width="{barw}" height="14" rx="3" fill="#eef2f7"/>')
        col = '#16a34a' if c >= 60 else ('#d97706' if c >= 30 else '#dc2626')
        svg.append(f'<rect x="{padl}" y="{y+5}" width="{bw}" height="14" rx="3" fill="{col}"><title>{nm}: {c:.1f}%</title></rect>')
        lab = f'{c:.1f}%  ({fmt(it.get("hit", it.get("has_bos")))}/{fmt(it.get("total"))})'
        svg.append(f'<text x="{padl+barw+6}" y="{y+16}" font-size="11" fill="#667085">{lab}</text>')
    svg.append('</svg>')
    return '\n'.join(svg)


def donut(parts, size=180, colors=None):
    """环形图。parts=[(name,val)]。≤7 类效果最佳。"""
    tot = sum(v for _, v in parts) or 1
    colors = colors or ['#3867d6', '#16a34a', '#d97706', '#dc2626', '#7c3aed', '#0891b2', '#94a3b8']
    cx = cy = size / 2
    r = size / 2 - 6
    inner = r * 0.58
    ang = -math.pi / 2
    seg, leg = [], []
    for i, (name, val) in enumerate(parts):
        frac = val / tot
        a2 = ang + frac * 2 * math.pi
        large = 1 if frac > 0.5 else 0
        x1, y1 = cx + r * math.cos(ang), cy + r * math.sin(ang)
        x2, y2 = cx + r * math.cos(a2), cy + r * math.sin(a2)
        col = colors[i % len(colors)]
        seg.append(f'<path d="M {cx} {cy} L {x1:.2f} {y1:.2f} A {r} {r} 0 {large} 1 {x2:.2f} {y2:.2f} Z" fill="{col}"><title>{esc(name)}: {pct(val,tot)}</title></path>')
        leg.append(f'<div class="lg"><span style="background:{col}"></span>{esc(name)} · {pct(val, tot)}</div>')
        ang = a2
    svg = (f'<svg viewBox="0 0 {size} {size}" width="{size}" height="{size}">' + ''.join(seg) +
           f'<circle cx="{cx}" cy="{cy}" r="{inner}" fill="#fff"/></svg>')
    return f'<div class="donut-wrap"><div>{svg}</div><div class="legend">' + ''.join(leg) + '</div></div>'


def stacked_rows(rows, seg_order, seg_names, seg_colors, hi_keys, hi_label):
    """100% 堆叠横条(分组×分级交叉表)。rows=[(name, total, {segkey:cnt})];
    hi_keys=需在右侧汇总标注的分级键集合;hi_label=右侧数字含义。"""
    if not rows:
        return ''
    rowh, padl, w = 27, 168, 820
    barw = w - padl - 92
    h = rowh * len(rows) + 8
    svg = [f'<svg viewBox="0 0 {w} {h}" width="100%" style="max-width:{w}px">']
    for i, (name, tot, dist) in enumerate(rows):
        y = i * rowh + 5
        nm = esc(name)[:12]
        svg.append(f'<text x="0" y="{y+16}" font-size="12" fill="#344054">{nm}</text>')
        x = padl
        tot = tot or 1
        for k in seg_order:
            v = dist.get(k, 0)
            if v <= 0:
                continue
            segw = barw * v / tot
            svg.append(f'<rect data-seg x="{x:.1f}" y="{y+4}" width="{segw:.1f}" height="16" fill="{seg_colors[k]}"><title>{esc(name)} · {esc(seg_names[k])}: {fmt(v)} ({v/tot*100:.1f}%)</title></rect>')
            x += segw
        hi = sum(dist.get(k, 0) for k in hi_keys)
        svg.append(f'<text x="{padl+barw+6}" y="{y+16}" font-size="11" fill="#475467">{hi/tot*100:.0f}%</text>')
    svg.append('</svg>')
    legend = '<div class="legend" style="display:flex;gap:14px;flex-wrap:wrap;margin:2px 0 4px">' + ''.join(
        f'<span class="lg" style="margin:0"><span style="background:{seg_colors[k]}"></span>{esc(seg_names[k])}</span>'
        for k in seg_order) + f'<span class="small" style="margin-left:auto">右侧数字 = {esc(hi_label)}</span></div>'
    return legend + '\n'.join(svg)


def table(headers, rows, sortable=False):
    """普通表。sortable=True 时表头可点击排序;单元格可用 (值, data_v) 元组指定排序键。"""
    attr = ' data-sortable' if sortable else ''
    s = [f'<table{attr}><thead><tr>' + ''.join(f'<th>{esc(h)}</th>' for h in headers) + '</tr></thead><tbody>']
    for r in rows:
        cells = []
        for c in r:
            if isinstance(c, tuple):
                cells.append(f'<td data-v="{esc(c[1])}">{c[0]}</td>')
            else:
                cells.append(f'<td>{c}</td>')
        s.append('<tr>' + ''.join(cells) + '</tr>')
    s.append('</tbody></table>')
    return '\n'.join(s)


def fold(summary_text, inner_html):
    """折叠区。"""
    return f'<details class="fold"><summary>{esc(summary_text)}</summary><div class="fold-body">{inner_html}</div></details>'


def quality_rank_bars(rows, hi_keys, seg_order, seg_names, seg_colors,
                      metric_label='占比', avg_line=None, ascending=False):
    """排序条形图(分组×分级交叉表的清晰版):按某个"汇总占比"排序,每行=组名 + 一条比例条
    (条内按选中的分级分段着色) + 右侧大号百分比。比 100% 堆叠横条更易读排序。
    rows=[(name, total, {seg:cnt})]; hi_keys=计入汇总占比的分级键集合(条长=这些分级之和/total);
    seg_order/seg_names/seg_colors=分级的顺序/名称/颜色;
    avg_line=整体均值参考虚线(0-100),None 则不画; ascending=True 时占比小的在上(用于"找最差")。"""
    calc = [(name, tot or 1, dist, sum(dist.get(k, 0) for k in hi_keys) / (tot or 1) * 100)
            for name, tot, dist in rows]
    calc.sort(key=lambda x: x[3], reverse=not ascending)
    if not calc:
        return ''
    rowh, padl, w = 30, 150, 820
    barw = w - padl - 70
    h = rowh * len(calc) + 14
    svg = [f'<svg viewBox="0 0 {w} {h}" width="100%" style="max-width:{w}px">']
    if avg_line is not None:
        ax = padl + barw * avg_line / 100
        svg.append(f'<line x1="{ax:.1f}" y1="2" x2="{ax:.1f}" y2="{rowh*len(calc)+4}" stroke="#94a3b8" stroke-width="1" stroke-dasharray="4 3"/>')
        svg.append(f'<text x="{ax:.1f}" y="{rowh*len(calc)+13}" font-size="10.5" fill="#64748b" text-anchor="middle">整体均值 {avg_line:.0f}%</text>')
    for i, (name, tot, dist, hi) in enumerate(calc):
        y = i * rowh + 5
        nm = esc(name)[:11]
        svg.append(f'<text x="0" y="{y+17}" font-size="12.5" fill="#344054">{nm}</text>')
        svg.append(f'<rect x="{padl}" y="{y+4}" width="{barw}" height="17" rx="3" fill="#f1f5f9"/>')
        # 条内只画计入占比的分级段,按 seg_order 顺序着色;条长即可比排序量
        x = padl
        for k in seg_order:
            if k not in hi_keys:
                continue
            v = dist.get(k, 0)
            if v <= 0:
                continue
            sw = barw * v / tot
            svg.append(f'<rect data-seg x="{x:.1f}" y="{y+4}" width="{sw:.1f}" height="17" fill="{seg_colors[k]}"><title>{esc(name)} · {esc(seg_names[k])}: {fmt(v)} ({v/tot*100:.1f}%)</title></rect>')
            x += sw
        svg.append(f'<text x="{padl+barw+8}" y="{y+17}" font-size="12.5" font-weight="700" fill="#1e3a8a">{hi:.0f}%</text>')
    svg.append('</svg>')
    legend = '<div class="legend" style="display:flex;gap:14px;flex-wrap:wrap;margin:2px 0 6px">' + ''.join(
        f'<span class="lg" style="margin:0"><span style="background:{seg_colors[k]}"></span>{esc(seg_names[k])}</span>'
        for k in seg_order if k in hi_keys) + f'<span class="small" style="margin-left:auto">条长 = {esc(metric_label)}（已按此排序）</span></div>'
    return legend + '\n'.join(svg)


# ================= Report 组装器 =================
class Report:
    def __init__(self, title, subtitle=''):
        self.title = title
        self.subtitle = subtitle
        self.P = []
        self.P.append(f'''<!doctype html><html lang="zh"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><style>{THEME_CSS}</style></head><body><div class="wrap">''')
        self.P.append(f'<h1>{esc(title)}</h1>')
        if subtitle:
            self.P.append(f'<div class="sub">{subtitle}</div>')

    def toc(self, items):
        """items=[(anchor, label)]。"""
        links = ''.join(f'<a href="#{esc(a)}">{esc(l)}</a>' for a, l in items)
        self.P.append(f'<div class="toc"><b>目录：</b>{links}</div>')

    def section(self, anchor, num, title, focus=False):
        cls = 'card focus' if focus else 'card'
        self.P.append(f'<section class="{cls}" id="{esc(anchor)}"><h2><span class="num">{esc(num)}</span>{esc(title)}</h2>')

    def end_section(self):
        self.P.append('</section>')

    def h3(self, text):
        self.P.append(f'<h3>{esc(text)}</h3>')

    def html(self, raw):
        self.P.append(raw)

    def note(self, text, kind=''):
        cls = f'note {kind}'.strip()
        self.P.append(f'<div class="{cls}">{text}</div>')

    def small(self, text):
        self.P.append(f'<div class="small">{text}</div>')

    def kpi_grid(self, cards, cols=4, animate=True):
        """cards=[(val, label, sub)]。animate=True 时数字滚动。"""
        gcls = 'grid5' if cols == 5 else 'grid'
        self.P.append(f'<div class="{gcls}">')
        for v, l, s in cards:
            dv = f' data-val="{esc(v)}"' if animate else ''
            self.P.append(f'<div class="kpi"><div class="kpi-val"{dv}>{esc(v)}</div>'
                          f'<div class="kpi-lbl">{esc(l)}</div><div class="kpi-sub">{esc(s)}</div></div>')
        self.P.append('</div>')

    def save(self, path, footer=''):
        if footer:
            self.P.append(f'<p class="small" style="text-align:center;color:#98a2b3;margin-top:26px">{footer}</p>')
        self.P.append(f'</div><script>{THEME_JS}</script></body></html>')
        from pathlib import Path
        Path(path).write_text('\n'.join(self.P), encoding='utf-8')
        import os
        return os.path.getsize(path)
