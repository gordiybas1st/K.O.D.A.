import csv
import unittest
from collections import Counter
from scripts.mini_n8r2 import build, root

class MiniEstimate(unittest.TestCase):
    def test_published_estimate(self):
        rows = build()
        with (root/"MINI_N8R2.csv").open(encoding="utf-8-sig") as file:
            table = list(csv.reader(file, delimiter=";"))
        self.assertEqual(table[1:], [list(map(str,r)) for r in rows])
        self.assertEqual(len(set(r[0] for r in rows)),len(rows))
        qty = Counter()
        for code,stage,parent,name,q,unit,price,total,note,source in rows:
            self.assertEqual(q*price,total)
            self.assertNotIn(code,{"M-005","M-006","M-010"})
            qty[code]=q
        for ids in (("N-001","N-011","N-015"),("N-002","N-012","N-016"),
                    ("N-014","N-018"),("M-001","M-007","M-011"),("M-008","M-019","M-020")):
            self.assertEqual(sum(qty[k] for k in ids),12)
        self.assertEqual(sum(r[7] for r in rows),21840)
