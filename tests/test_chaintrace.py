from datetime import datetime, timedelta
from decimal import Decimal as D

from chaintrace.data import Tx
from chaintrace.patterns import find_patterns
from chaintrace.report import render
from chaintrace.trace import find_path, follow_money

T = datetime(2026, 12, 1)


def tx(minute, sender, receiver, amount):
    return Tx(T + timedelta(minutes=minute), f"{minute}{sender}{receiver}", sender, receiver, D(amount))


def names(txs, labels=None):
    return {(p.name, p.address) for p in find_patterns(txs, labels or {})}


def test_direct_transfer():
    assert follow_money([tx(0, "s", "a", 100)], "s")[0] == {"a": D(100)}


def test_mixing_is_proportional():
    txs = [tx(0, "s", "a", 100), tx(1, "clean", "a", 300), tx(2, "a", "b", 200)]
    assert follow_money(txs, "s")[0] == {"a": D(50), "b": D(50)}


def test_money_sent_before_is_clean():
    assert follow_money([tx(0, "a", "b", 100), tx(1, "s", "a", 100)], "s")[0] == {"a": D(100)}


def test_nothing_is_lost_or_created():
    txs = [tx(0, "s", "a", 100), tx(1, "x", "a", 50), tx(2, "a", "b", 70), tx(3, "b", "a", 30), tx(4, "a", "c", 90)]
    assert abs(sum(follow_money(txs, "s")[0].values()) - 100) < D("0.000001")


def test_path_respects_time():
    assert find_path([tx(0, "a", "b", 1), tx(1, "s", "a", 1)], "s", "b") == []
    assert len(find_path([tx(0, "s", "a", 1), tx(1, "a", "b", 1)], "s", "b")) == 2


def test_path_survives_cycle():
    assert find_path([tx(0, "s", "a", 1), tx(1, "a", "s", 1), tx(2, "s", "a", 1)], "s", "z") == []


def test_split_and_gather():
    assert ("Дробление", "s") in names([tx(i, "s", f"m{i}", 10) for i in range(5)])
    assert ("Сбор", "c") in names([tx(i, f"m{i}", "c", 10) for i in range(5)])


def test_slow_payments_are_not_split():
    assert names([tx(i * 90, "s", f"m{i}", 10) for i in range(5)]) == set()


def test_transit():
    assert ("Транзит", "a") in names([tx(0, "s", "a", 100), tx(10, "a", "b", 95)])


def test_exchange_is_ignored():
    assert names([tx(i, f"m{i}", "ex", 10) for i in range(9)], {"ex": ("Биржа", "exchange")}) == set()


def test_report_escapes_addresses():
    txs = [tx(0, "s", "<script>", 10)]
    assert "<script>" not in render(txs, "s", *follow_money(txs, "s"), [], {})
