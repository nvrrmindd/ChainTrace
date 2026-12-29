"""Типичные схемы запутывания следов. Это повод проверить адрес, а не доказательство."""
from collections import defaultdict
from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal

WINDOW = timedelta(hours=1)
MANY = 5
PASS_SHARE = Decimal("0.9")


@dataclass
class Pattern:
    name: str
    address: str
    text: str


def _largest_group(txs, other):
    """Наибольшее число разных адресов-контрагентов внутри часа."""
    best, start = 0, 0
    for end, t in enumerate(txs):
        while t.time - txs[start].time > WINDOW:
            start += 1
        best = max(best, len({other(x) for x in txs[start:end + 1]}))
    return best


def find_patterns(txs, labels):
    incoming, outgoing = defaultdict(list), defaultdict(list)
    for t in txs:
        incoming[t.receiver].append(t)
        outgoing[t.sender].append(t)
    found = []
    for address in sorted(set(incoming) | set(outgoing)):
        if labels.get(address, ("", ""))[1] == "exchange":
            continue                             # у бирж тысячи переводов, это для них норма
        n = _largest_group(outgoing[address], lambda t: t.receiver)
        if n >= MANY:
            found.append(Pattern("Дробление", address, f"Переводы на {n} разных адресов за час"))
        n = _largest_group(incoming[address], lambda t: t.sender)
        if n >= MANY:
            found.append(Pattern("Сбор", address, f"Поступления с {n} разных адресов за час"))
        for t in incoming[address]:
            sent = sum((o.amount for o in outgoing[address] if t.time <= o.time <= t.time + WINDOW), Decimal(0))
            if t.amount * PASS_SHARE <= sent <= t.amount:
                found.append(Pattern("Транзит", address, f"Получил {t.amount} и за час отправил дальше {sent}"))
                break
    return found
