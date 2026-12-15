"""Групповые центроиды при симметричной стойке. Все входы mass.csv — ASSUMPTION."""
import csv
from pathlib import Path

with Path(__file__).with_name("mass.csv").open(encoding="utf-8-sig") as file:
    rows = list(csv.reader(file))[1:]
groups = [(int(n)*float(m), tuple(map(float, coords))) for _, n, m, *coords in rows]
mass = sum(m for m, _ in groups)
center = [sum(m*r[i] for m, r in groups)/mass for i in range(3)]
print(f"mass {mass:.0f} g; reserve {2500-mass:.0f} g; CoM mm {center}")
