"""Запуск из корня: python -m calculations.plot_workspace"""
from math import radians
from pathlib import Path
import matplotlib.pyplot as plt
from calculations.model import Leg

leg = Leg()
fig, axes = plt.subplots(1, 2, figsize=(9, 4), layout="constrained")
for roll in (-30, 0, 30):
    points = [leg.forward(*map(radians, (roll, hip, knee)))
              for hip in range(-65,66,3) for knee in range(10,126,3)]
    for axis, index in zip(axes, (0, 1)):
        axis.scatter([p[index]*1000 for p in points], [p[2]*1000 for p in points],
                     s=1, alpha=.35, label=f"{roll}°")
for axis, name in zip(axes, ("X, мм", "Y наружу, мм")):
    axis.set(xlabel=name, ylabel="Z, мм", aspect="equal")
    axis.grid(alpha=.2)
axes[1].legend(title="Отведение")
fig.suptitle("Достижимость по углам • до проверки столкновений")
fig.savefig(Path(__file__).with_name("workspace.png"), dpi=160)
