"""HTML-отчёт со схемой движения денег."""
from collections import defaultdict
from html import escape

COLORS = {"scam": "#b3261e", "mixer": "#8a5a00", "exchange": "#1f5fa8"}


def _title(address, labels):
    return labels[address][0] if address in labels else (address if len(address) <= 14 else f"{address[:6]}…{address[-4:]}")


def _graph(txs, flow, source, labels):
    used = [t for t in txs if t.id in flow]
    level = {source: 0}
    for t in used:                               # переводы уже идут по времени
        if t.sender in level:
            level.setdefault(t.receiver, level[t.sender] + 1)
    columns = defaultdict(list)
    for address, n in level.items():
        columns[n].append(address)
    height = 60 + 56 * max(len(c) for c in columns.values())
    place = {}
    for n, column in columns.items():
        gap = height / (len(column) + 1)
        for i, address in enumerate(column):
            place[address] = (90 + n * 210, gap * (i + 1))
    width = 180 + 210 * max(columns)
    lines = "".join(
        f"<line x1='{place[t.sender][0] + 68}' y1='{place[t.sender][1]:.0f}' x2='{place[t.receiver][0] - 72}' y2='{place[t.receiver][1]:.0f}' marker-end='url(#a)'/>"
        for t in used if t.sender in place and t.receiver in place and level[t.receiver] > level[t.sender])
    boxes = ""
    for address, (x, y) in place.items():
        color = COLORS.get(labels.get(address, ("", ""))[1], "#4a5a6a")
        boxes += (f"<rect x='{x - 68}' y='{y - 17:.0f}' width='136' height='34' rx='4' fill='#fff' stroke='{color}' stroke-width='2'/>"
                  f"<text x='{x}' y='{y + 5:.0f}' text-anchor='middle' fill='{color}'>{escape(_title(address, labels))}</text>")
    return (f"<svg width='{width}' height='{height}' viewBox='0 0 {width} {height}' font-family='system-ui,sans-serif' font-size='13'>"
            "<defs><marker id='a' markerWidth='8' markerHeight='8' refX='6' refY='3' orient='auto'><path d='M0,0L6,3L0,6z' fill='#8895a3'/></marker></defs>"
            f"<g stroke='#8895a3'>{lines}</g>{boxes}</svg>")


def render(txs, source, settled, flow, patterns, labels):
    sent = sum(t.amount for t in txs if t.sender == source)
    money = "".join(
        f"<tr><td>{escape(_title(a, labels))}</td><td>{escape(labels.get(a, ('', 'нет метки'))[1])}</td><td>{v:.2f}</td><td>{v / sent * 100:.1f}%</td></tr>"
        for a, v in sorted(settled.items(), key=lambda x: -x[1]) if v / sent >= 0.001)
    schemes = "".join(f"<tr><td>{p.name}</td><td>{escape(_title(p.address, labels))}</td><td>{escape(p.text)}</td></tr>" for p in patterns)
    return f"""<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ChainTrace: отчёт</title><style>body{{font:15px/1.5 system-ui,sans-serif;max-width:1100px;margin:32px auto;padding:0 16px;color:#1b2430}}
.wrap{{overflow-x:auto}}table{{border-collapse:collapse;width:100%}}th,td{{text-align:left;padding:8px 10px;border-bottom:1px solid #dde2e8}}</style>
<h1>Движение средств с адреса {escape(_title(source, labels))}</h1><p>Отправлено всего: {sent:.2f}</p>
<div class="wrap">{_graph(txs, flow, source, labels)}</div>
<h2>Где осели деньги</h2><div class="wrap"><table><tr><th>Адрес</th><th>Тип</th><th>Сумма</th><th>Доля</th></tr>{money}</table></div>
<h2>Подозрительные схемы</h2><div class="wrap"><table><tr><th>Схема</th><th>Адрес</th><th>Подробности</th></tr>{schemes}</table></div></html>"""
