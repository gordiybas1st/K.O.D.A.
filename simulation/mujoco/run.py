"""Сценарии предварительной модели. Результат — метрики, без допуска изделия."""
import csv
import math
from pathlib import Path
import mujoco
import numpy as np

HERE = Path(__file__).parent
CASES = ("stand", "sit", "rise", "walk", "turn", "lift", "link_loss",
         "servo_loss", "push", "heavy_pack", "low_friction")


def target(case, t):
    angles = np.tile([0., 25., 50.], (4, 1))
    ramp = min(1., max(0., t-.5))
    if case in ("sit", "rise"):
        angles[:, 1:] += np.array([14, 28]) * (ramp if case == "sit" else 1-ramp)
    if case == "lift":
        angles[0, 1:] += np.array([12, 24])*ramp
    if case in ("walk", "turn", "link_loss"):
        for i, phase in enumerate((0, .5, .75, .25)):
            angle = 2*math.pi*(t*.5 + phase)
            direction = -1 if case == "turn" and i%2 else 1
            angles[i, 1] += 6*math.sin(angle)*ramp*direction
            angles[i, 2] += 8*max(0., math.cos(angle))*ramp
        if case == "link_loss" and t >= 1.0:
            return np.tile(np.radians([0,25,50]), 4)
    return np.radians(angles.ravel())


def run(case, hip_y=None):
    model = mujoco.MjModel.from_xml_path(str(HERE/"koda.xml"))
    if hip_y is not None:
        for leg in ("FL","FR","RL","RR"):
            model.body_pos[model.body(leg).id,1] = hip_y if leg.endswith("L") else -hip_y
    if case == "heavy_pack":
        body = model.body("battery").id
        model.body_mass[body] *= 1.5
        model.body_inertia[body] *= 1.5
    if case == "low_friction":
        model.geom_friction[:,0] = .15
    data = mujoco.MjData(model)
    mujoco.mj_setConst(model, data)
    data.qpos[7:] = target(case, 0)
    min_z = 1.
    max_tilt = 0.
    for _ in range(1500):
        data.ctrl[:] = target(case, data.time)
        if case == "servo_loss" and data.time >= 1:
            model.actuator_forcerange[2] = [0,0]
        if case == "push":
            data.xfrc_applied[model.body("trunk").id,1] = 8 if 1 <= data.time < 1.1 else 0
        mujoco.mj_step(model,data)
        min_z = min(min_z,data.qpos[2])
        up = data.xmat[model.body("trunk").id,8]
        max_tilt = max(max_tilt, math.degrees(math.acos(np.clip(up,-1,1))))
    rotation = data.xmat[model.body("trunk").id].reshape(3,3)
    yaw = math.degrees(math.atan2(rotation[1,0], rotation[0,0]))
    return [case, round(data.time,3), round(min_z,4), round(max_tilt,2),
            round(data.qpos[0],4), round(data.qpos[1],4), round(yaw,2)]


if __name__ == "__main__":
    with (HERE/"metrics.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["scenario","seconds","min_base_z_m","max_tilt_deg","end_x_m","end_y_m","end_yaw_deg"])
        writer.writerows(run(case) for case in CASES)
