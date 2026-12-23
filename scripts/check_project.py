"""Повторная сверка локальных ссылок, BOM, FMEA, массы и сметы. Стандартная библиотека."""
import csv
import re
from pathlib import Path
from urllib.parse import unquote
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]


def records(relative):
    with (ROOT/relative).open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def check():
    for path in ROOT.rglob("*.md"):
        relative = path.relative_to(ROOT)
        # Сайт хранит неизменённые скачиваемые копии; их ссылки относятся к исходному дереву проекта.
        if relative.parts[:2] in {("app", "downloads"), ("docs", "downloads")}:
            continue
        for target in re.findall(r"\[[^\]]*\]\(([^)]+)\)", path.read_text(encoding="utf-8-sig")):
            if "://" in target or target.startswith("#"):
                continue
            assert (path.parent/unquote(target.split("#")[0])).exists(), (path,target)
    bom = records("hardware/BOM.csv")
    assert len({r["ID"] for r in bom}) == len(bom)
    for row in bom:
        if row["Ориентир цены ₽"]:
            assert float(row["Сумма по ориентиру ₽"]) == (
                float(row["Количество"])+float(row["Запас"]))*float(row["Ориентир цены ₽"])
    drive = bom[0]
    assert int(drive["Количество"]) == 12 and int(drive["Запас"]) == 1
    assert round((int(drive["Сумма по ориентиру ₽"])+2500+23500)*1.2) == 60122
    assert round((int(drive["Сумма по ориентиру ₽"])+6500+38000)*1.2) == 82322
    fmea = records("docs/engineering/FMEA.csv")
    assert len({r["ID"] for r in fmea}) == len(fmea)
    assert all(int(r["RPN"]) == int(r["Severity"])*int(r["Occurrence"])*int(r["Detection"]) for r in fmea)
    mass = records("calculations/mass.csv")
    assert sum(int(r["количество"])*float(r["масса_ед_г"]) for r in mass) == 2322
    xml = ElementTree.parse(ROOT/"simulation/mujoco/koda.xml")
    joints = {j.attrib["name"] for j in xml.findall(".//worldbody//joint")}
    assert len(joints) == 12 and joints == {a.attrib["joint"] for a in xml.findall(".//actuator/position")}
    assert len(records("simulation/mujoco/metrics.csv")) == 11
    print(f"{len(bom)} BOM, {len(fmea)} FMEA, 12 joints, 11 scenarios; budgets and links OK")
    import json
    from collections import Counter
    with (ROOT/"procurement/MINI_N8R2.csv").open(encoding="utf-8-sig",newline="") as src:
        mini = list(csv.DictReader(src, delimiter=";"))
    assert [int(r["№"]) for r in mini] == list(range(1,40))
    amounts = Counter()
    for r in mini:
        total = int(r["Сумма ₽"])
        assert total == int(r["Количество"])*int(r["Цена за ед. ₽"]), r["Наименование"]
        amounts[r["Категория"].capitalize()] += total
    budget = json.loads((ROOT/"app/src/data/site.json").read_text(encoding="utf8"))["budget"]
    assert sum(c["amount"] for c in budget["categories"]) == budget["base"]
    assert sum(amounts.values()) == 21840
    assert budget["servoCount"] == 14 and budget["baseServoPrice"] == 250
    assert amounts["Доставка"] == 350
    assert sum(r["Условие"]=="Стоп" for r in mini)==14
    print("Mini N8R2: 39 items, 21490 + 350 = 21840 RUB")

    with (ROOT / "procurement/COMPACT.csv").open(encoding="utf-8-sig", newline="") as src:
        compact = list(csv.DictReader(src, delimiter=";"))
    assert len({r["ID"] for r in compact}) == len(compact)
    costs = Counter()
    for r in compact:
        qty, price = int(r["Количество"]), int(r["Цена ₽"])
        assert qty > 0 and price > 0 and int(r["Итого ₽"]) == qty * price, r["ID"]
        assert (r["Блок"] == "Этап 2") == (r["Очередь"] == "2")
        if r["Очередь"] != "2":
            costs[r["Блок"]] += qty * price
    assert sum(int(r["Количество"]) for r in compact if r["ID"] in {"C01","C02","C03"}) == 14
    assert set(costs) == {"Робот", "Монтаж", "Доставка"}
    assert sum(costs.values()) == budget["base"] == 14068 <= budget["limit"] == 15000
    with (ROOT / "procurement/COMPACT_TOOLS.csv").open(encoding="utf-8-sig", newline="") as src:
        tools = list(csv.DictReader(src, delimiter=";"))
    assert {r["ID"]: int(r["План ₽"]) for r in tools if r["План ₽"]} == {
        r["ID"]: int(r["Итого ₽"]) for r in compact if r["Блок"] == "Монтаж"
    }
    print("Compact: 14 MG90S, 14068 RUB incl. tools and shipping, 932 RUB reserve")


if __name__ == "__main__":
    check()
