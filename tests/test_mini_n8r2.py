import csv
import unittest
from pathlib import Path


class MiniEstimate(unittest.TestCase):
    def test_published_estimate(self):
        root = Path(__file__).resolve().parents[1]
        for name, count in (("MINI_N8R2.csv", 39), ("MINI_TOOLS.csv", 15), ("COMPACT.csv", 25), ("COMPACT_TOOLS.csv", 16)):
            path = Path("procurement") / name
            original = (root / path).read_bytes()
            for site in ("app", "docs"):
                self.assertEqual(original, (root / site / "downloads" / path).read_bytes())
            with (root / path).open(encoding="utf-8-sig", newline="") as f:
                rows = list(csv.DictReader(f, delimiter=";"))
            self.assertEqual(len(rows), count)
            if name == "MINI_N8R2.csv":
                self.assertEqual(len({r["Наименование"] for r in rows}), count)
                self.assertTrue(all(r["Комплектация"] and r["До оплаты"] for r in rows))
                for part in ("MG996R", "Качалка", "Подшипник", "Ось Ø5", "Удлинитель"):
                    matches = [r["Количество"] for r in rows if r["Наименование"].startswith(part)]
                    self.assertEqual(matches, ["12"])
                self.assertEqual(sum(int(r["Сумма ₽"]) for r in rows), 21840)
