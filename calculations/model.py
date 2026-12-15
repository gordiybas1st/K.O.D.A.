"""Модель одной правой/левой лапы в локальных осях X вперёд, Y наружу, Z вверх.
Геометрия и углы предварительные. SI, радианы, нуль при вертикальных звеньях.
"""
import math
from dataclasses import dataclass

G = 9.80665


@dataclass(frozen=True)
class Leg:
    offset: float = 0.035
    thigh: float = 0.085
    shin: float = 0.095
    limits = ((-30, 30), (-65, 65), (10, 125))

    def forward(self, roll, hip, knee):
        a, b = self.thigh, self.shin
        x = a * math.sin(hip) + b * math.sin(hip - knee)
        depth = a * math.cos(hip) + b * math.cos(hip - knee)
        y = self.offset * math.cos(roll) + depth * math.sin(roll)
        z = self.offset * math.sin(roll) - depth * math.cos(roll)
        return x, y, z

    def inverse(self, x, y, z):
        """Нижняя ветвь, сгиб колена назад. Только допустимые позы."""
        if not all(map(math.isfinite, (x, y, z))):
            raise ValueError("nonfinite target")
        depth2 = y*y + z*z - self.offset**2
        if depth2 <= 1e-12:
            raise ValueError("roll singularity or unreachable target")
        depth = math.sqrt(depth2)
        a, b = self.thigh, self.shin
        cosine = (x*x + depth2 - a*a - b*b) / (2*a*b)
        if abs(cosine) >= 1 - 1e-10:
            raise ValueError("singularity or unreachable target")
        knee = math.acos(cosine)
        hip = math.atan2(x, depth) + math.atan2(b*math.sin(knee), a+b*cosine)
        roll = math.atan2(z, y) + math.atan2(depth, self.offset)
        angles = (roll, hip, knee)
        for angle, (low, high) in zip(angles, self.limits):
            if not low-1e-8 <= math.degrees(angle) <= high+1e-8:
                raise ValueError("joint limit")
        return angles


def stability_margin(polygon, point):
    """Signed distance to nearest supporting line of a CCW convex polygon."""
    if len(polygon) == 2:
        (x, y), (u, v) = polygon
        dx, dy = u-x, v-y
        length2 = dx*dx + dy*dy
        if length2 == 0:
            return -math.hypot(point[0]-x, point[1]-y)
        t = ((point[0]-x)*dx + (point[1]-y)*dy)/length2
        t = max(0., min(1., t))
        return -math.hypot(point[0]-x-t*dx, point[1]-y-t*dy)
    if len(polygon) < 2:
        raise ValueError("at least two supports are required")
    distances = []
    for (x, y), (u, v) in zip(polygon, polygon[1:] + polygon[:1]):
        distances.append(((u-x)*(point[1]-y)-(v-y)*(point[0]-x))/math.hypot(u-x,v-y))
    return min(distances)


def runtime_minutes(mean_servo_a, battery_ah=3, fraction=0.8, efficiency=0.88):
    return 60*11.1*battery_ah*fraction / ((12*6*mean_servo_a+5)/efficiency)


if __name__ == "__main__":
    for supports in (4, 3, 2):
        force = 2.5*G/supports
        print(supports, round(force, 3), [round(force*r, 3) for r in (.035, .06, .08)])
    for current in (.25, .6, 1):
        print(current, round(runtime_minutes(current), 2))
