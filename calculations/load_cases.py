"""Силы в локальных координатах. Единицы SI. Запуск python -m calculations.load_cases."""
from math import cos, sin, radians
from calculations.model import Leg, G


def jacobian(q, leg):
    r, h, k = q
    a, b = leg.thigh, leg.shin
    x, y, z = leg.forward(*q)
    depth = a*cos(h) + b*cos(h-k)
    return ((0, depth, -b*cos(h-k)),
            (-z, -x*sin(r), b*sin(h-k)*sin(r)),
            (y, x*cos(r), -b*sin(h-k)*cos(r)))


def moments(q, force, leg=Leg()):
    j = jacobian(q, leg)
    return tuple(sum(j[i][axis]*force[i] for i in range(3)) for axis in range(3))


if __name__ == "__main__":
    for degrees in ((0,25,50), (0,45,95), (15,-5,75)):
        q = tuple(map(radians, degrees))
        print(degrees, "N m", moments(q, (0,0,2.5*G/2)))
