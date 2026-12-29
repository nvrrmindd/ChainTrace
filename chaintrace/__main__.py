import argparse
from pathlib import Path

from .data import load_labels, load_transactions
from .patterns import find_patterns
from .report import render
from .trace import find_path, follow_money


def main():
    p = argparse.ArgumentParser(prog="chaintrace", description="Показывает, куда ушли деньги с адреса")
    p.add_argument("transactions", help="CSV: time,tx,from,to,amount")
    p.add_argument("--labels", help="CSV: address,name,type")
    p.add_argument("--source", required=True, help="адрес, с которого начинаем")
    p.add_argument("--html", default="report.html")
    a = p.parse_args()
    txs = load_transactions(a.transactions)
    labels = load_labels(a.labels) if a.labels else {}
    if not any(t.sender == a.source for t in txs):
        p.error("с этого адреса нет исходящих переводов")
    settled, flow = follow_money(txs, a.source)
    patterns = find_patterns(txs, labels)
    Path(a.html).write_text(render(txs, a.source, settled, flow, patterns, labels), encoding="utf-8")
    sent = sum(t.amount for t in txs if t.sender == a.source)
    print(f"Переводов: {len(txs)}, отправлено с адреса: {sent}")
    for address, value in sorted(settled.items(), key=lambda x: -x[1])[:10]:
        name = labels.get(address, (address,))[0]
        steps = len(find_path(txs, a.source, address))
        print(f"  {name}: {value:.2f} ({value / sent * 100:.1f}%), шагов: {steps}")
    for x in patterns:
        print(f"  [{x.name}] {x.address}: {x.text}")


if __name__ == "__main__":
    main()
