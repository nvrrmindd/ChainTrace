"""Куда ушли деньги с заданного адреса."""
from collections import defaultdict, deque
from decimal import Decimal

ZERO = Decimal(0)


def follow_money(txs, source):
    """Пропорциональный метод (haircut).

    Идём по переводам в порядке времени и для каждого адреса помним весь баланс и его "грязную" часть.
    Если грязных денег на адресе 30%, то и в каждом исходящем переводе их 30%.
    Возвращает: сколько грязных денег осело на адресах и сколько прошло в каждом переводе.
    """
    balance, dirty = defaultdict(Decimal), defaultdict(Decimal)
    flow = {}
    for t in txs:
        if t.sender == source:
            moved = t.amount
        else:
            # Денег на адресе меньше, чем он тратит: значит, были старые, неизвестные нам. Считаем их чистыми.
            total = max(balance[t.sender], t.amount)
            moved = dirty[t.sender] * t.amount / total if total else ZERO
            balance[t.sender] = total - t.amount
            dirty[t.sender] -= moved
        balance[t.receiver] += t.amount
        if t.receiver != source:
            dirty[t.receiver] += moved
        if moved > 0:
            flow[t.id] = moved
    return {a: v for a, v in dirty.items() if v > 0}, flow


def find_path(txs, source, target):
    """Кратчайшая цепочка переводов, где каждый следующий не раньше предыдущего."""
    outgoing = defaultdict(list)
    for t in txs:
        outgoing[t.sender].append(t)
    queue = deque([(source, None, [])])
    best = {}                                    # адрес -> самое раннее время, когда мы туда дошли
    while queue:
        address, since, path = queue.popleft()
        if address == target and path:
            return path
        for t in outgoing[address]:
            if since and t.time < since:
                continue
            if t.receiver in best and best[t.receiver] <= t.time:
                continue
            best[t.receiver] = t.time
            queue.append((t.receiver, t.time, path + [t]))
    return []
