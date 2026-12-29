"""Синтетические переводы: мошенник дробит деньги, собирает их и выводит на биржу и в миксер."""
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(11)
Path("samples").mkdir(exist_ok=True)
T = datetime(2026, 12, 1, 10)
rows = []


def add(minutes, sender, receiver, amount):
    rows.append([T + timedelta(minutes=minutes), sender, receiver, amount])


people = [f"user_{i:03}" for i in range(80)]
for _ in range(1500):                                     # обычная жизнь
    a, b = random.sample(people, 2)
    add(random.randint(-20000, 20000), a, b, random.randint(5, 400))
for i in range(12):                                       # жертвы переводят мошеннику
    add(i * 40, people[i], "scam_wallet", 1000)
for i in range(6):                                        # дробление на 6 кошельков, затем сбор
    add(600 + i, "scam_wallet", f"mule_{i}", 2000)
    add(620 + i, f"mule_{i}", "collector", 1980)
add(700, "clean_friend", "collector", 3960)               # чистые деньги смешиваются с грязными
add(760, "collector", "exchange_A", 9000)
add(790, "collector", "mixer_X", 6000)
rows.sort(key=lambda r: r[0])
with open("samples/transactions.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["time", "tx", "from", "to", "amount"])
    w.writerows([t.isoformat(), f"tx{i:05}", a, b, v] for i, (t, a, b, v) in enumerate(rows))
with open("samples/labels.csv", "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows([["address", "name", "type"], ["scam_wallet", "Мошенник", "scam"],
                             ["exchange_A", "Биржа A", "exchange"], ["mixer_X", "Миксер X", "mixer"]])
