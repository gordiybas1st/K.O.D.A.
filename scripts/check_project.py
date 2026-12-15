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
    mini = records("procurement/KODA_MINI_BOM.csv")
    import json
    from collections import Counter
    assert len({r["ID"] for r in mini}) == len(mini)
    stages = Counter()
    quantities = Counter()
    goods = delivery = 0
    for row in mini:
        quantity = int(row["Количество"])+int(row["Запас"])
        value = quantity*int(row["Ориентир цены ₽"])
        assert value == int(row["Сумма по ориентиру ₽"]), row["ID"]
        stages[row["Этап первого применения"]] += value
        quantities[row["MPN или исходный кандидат"]] += quantity
        if row["Категория"] == "Доставка":
            delivery += value
        else:
            goods += value
    assert quantities["MG996R 180°, арт. 39177178"] == quantities["625ZZ"] == 12
    budget = json.loads((ROOT/"app/src/data/site.json").read_text(encoding="utf8"))["budget"]
    cumulative = 0
    assert set(stages) == {s["stage"] for s in budget["purchases"]}
    for item in budget["purchases"]:
        cumulative += stages[item["stage"]]
        assert item["amount"] == stages[item["stage"]] and item["cumulative"] == cumulative
    assert goods == 14590 and delivery == 350
    assert cumulative == goods+delivery == budget["base"] <= budget["limit"]
    assert goods - 400 - 150 + 900 == 14940
    print(f"Mini BOM: {goods} goods + {delivery} logistics = {cumulative} RUB")


if __name__ == "__main__":
    check()
