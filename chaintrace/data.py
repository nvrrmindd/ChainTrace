"""Загрузка переводов и меток адресов из CSV."""
import csv
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal


@dataclass(frozen=True)
class Tx:
    time: datetime
    id: str
    sender: str
    receiver: str
    amount: Decimal      # Decimal, а не float: в деньгах нельзя терять копейки


def load_transactions(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        txs = [Tx(datetime.fromisoformat(r["time"]), r["tx"], r["from"], r["to"], Decimal(r["amount"]))
               for r in csv.DictReader(f)]
    return sorted(txs, key=lambda t: t.time)


def load_labels(path):
    """address,name,type - например биржа, миксер, мошенник."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        return {r["address"]: (r["name"], r["type"]) for r in csv.DictReader(f)}
