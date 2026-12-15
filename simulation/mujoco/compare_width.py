"""Сравнение ширины при одинаковом управлении. Оси сдвинуты внутрь рамы."""
import csv
from run import HERE, run

with (HERE/"width_comparison.csv").open("w",newline="",encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(["hip_y_mm","stance_outside_mm","static_lateral_margin_mm","case",
                     "seconds","min_base_z_m","max_tilt_deg","end_x_m","end_y_m","end_yaw_deg"])
    for hip in (.055,.042):
        half_track = (hip+.035)*1000
        for case in ("stand","lift","walk","servo_loss"):
            writer.writerow([round(hip*1000),round(2*(half_track+13)),round(half_track),*run(case,hip)])
