"""KODA-mini FL. From project root: python -m mechanical.cad.front_left"""
import math
from itertools import combinations
from pathlib import Path

import cadquery as cq

from calculations.mechanical.front_left import LEG, Q

OUT = Path(__file__).resolve().parents[1] / "step" / "KODA_FL"
WHITE = (.90, .92, .95)
GRAPHITE = (.12, .15, .20)
STEEL = (.54, .60, .67)
ORANGE = (1., .32, .04)
SERVO = (40.9, 20., 42.7)
EDGE = 10.0  # assumed distance from output centre to short end
SIDE = 24.0  # half the clear gap between thigh cheeks
THICK = 5.
FOOT_R = 13.
YOKE_X = 32.


def cylinder(origin, axis, radius, length):
    return cq.Solid.makeCylinder(radius, length, origin, axis)


def block(center, size):
    return cq.Workplane("XY").box(*size).edges().fillet(1.3).val().translate(center)


def cheek(start, end, y, radii):
    """Capsule profile on XZ with two concentric joint bores and a lightening slot."""
    dx, dz = end[0]-start[0], end[2]-start[2]
    length = math.hypot(dx, dz)
    plane = cq.Plane((start[0], y, start[2]), xDir=(dx,0,dz), normal=(0,1,0))
    middle = cq.Workplane(plane).center(length/2, 0)
    part = middle.slot2D(length+23,23).extrude(THICK).val()
    part = part.cut(middle.slot2D(length-33,11).extrude(THICK).val())
    for point,radius in zip((start,end),radii):
        part = part.cut(cylinder((point[0],y,point[2]),(0,1,0),radius,THICK))
    return part.clean()


def build(leg=LEG, angles=Q):
    roll,hip,knee = angles
    offset = leg.offset*1000
    a = (0,offset,0)
    b = (1000*leg.thigh*math.sin(hip), offset, -1000*leg.thigh*math.cos(hip))
    c = tuple(1000*v for v in leg.forward(0,hip,knee))
    parts = {}

    def add(name, solid, color=WHITE, fixed=False):
        if roll and not fixed:
            solid = solid.rotate((0,0,0),(1,0,0),math.degrees(roll))
        assert solid.isValid() and len(solid.Solids()) == 1, name
        parts[name] = (solid,color)

    def bearing(tag, origin, direction):
        outer = cylinder(origin,direction,8,5)
        bore = cylinder(origin,direction,2.5,5)
        add(tag+"_625ZZ",outer.cut(bore),STEEL)

    long, width, axial = SERVO
    y_axis, x_axis = (0,1,0),(1,0,0)
    add("O_servo_envelope",block((-18-axial/2,0,EDGE-long/2),(axial,width,long)),GRAPHITE,True)
    add("O_shaft",cylinder((-18,0,0),x_axis,2.5,YOKE_X+23),ORANGE)
    bridge = cq.Workplane("YZ",origin=(YOKE_X,offset/2,0)).slot2D(offset+22,22).extrude(5).val()
    bridge = bridge.fuse(block(((EDGE+YOKE_X)/2,offset,0),(YOKE_X-EDGE,30,17)))
    add("O_yoke",bridge.cut(cylinder((YOKE_X,0,0),x_axis,8,5)))
    bearing("O",(YOKE_X,0,0),x_axis)
    add("A_servo_envelope",block((EDGE-long/2,offset,0),(long,axial,width)),GRAPHITE)
    inner, outer = offset-SIDE-THICK, offset+SIDE
    add("A_inner",cheek(a,b,inner,(8,2.5)))
    add("A_outer",cheek(a,b,outer,(2.5,2.5)))
    bearing("A",(0,inner,0),y_axis)
    add("A_support_pin",cylinder((0,inner,0),y_axis,2.5,SIDE+THICK-axial/2),STEEL)
    add("A_drive_proxy",cylinder((0,offset+axial/2,0),y_axis,2.5,SIDE+THICK-axial/2),ORANGE)
    body = block((b[0],offset,b[2]+long/2-EDGE),(width,axial,long))
    add("B_servo_envelope",body.rotate(b,(b[0],offset+1,b[2]),-math.degrees(hip)),GRAPHITE)
    low, high = inner-THICK-3, outer+THICK+3
    add("B_inner",cheek(b,c,low,(8,4)))
    add("B_outer",cheek(b,c,high,(2.5,4)))
    bearing("B",(b[0],low,b[2]),y_axis)
    add("B_support_pin",cylinder((b[0],low,b[2]),y_axis,2.5,offset-axial/2-low),STEEL)
    add("B_drive_proxy",cylinder((b[0],offset+axial/2,b[2]),y_axis,2.5,high+THICK-offset-axial/2),ORANGE)
    axle = cylinder((c[0],low,c[2]),y_axis,4,high+THICK-low)
    add("C_crossbar",axle,STEEL)
    add("C_foot",cq.Workplane("XY").sphere(FOOT_R).val().translate(c).cut(axle),GRAPHITE)
    return parts


def check(parts):
    for (name,(a,_)),(other,(b,_)) in combinations(parts.items(),2):
        first,second = a.BoundingBox(),b.BoundingBox()
        if any(getattr(first,k+"max") <= getattr(second,k+"min")+1e-6 or
               getattr(second,k+"max") <= getattr(first,k+"min")+1e-6 for k in "xyz"):
            continue
        volume = a.intersect(b).Volume()
        if volume > 1e-4:
            raise ValueError(f"{name} intersects {other}: {volume:.4f} mm3")


if __name__ == "__main__":
    parts = build()
    check(parts)
    OUT.mkdir(exist_ok=True,parents=True)
    assembly = cq.Assembly(name="KODA_FL_study")
    for name,(solid,color) in parts.items():
        assembly.add(solid,name=name,color=cq.Color(*color))
    path = OUT/"KODA_FL.step"
    assembly.export(str(path))
    loaded = cq.importers.importStep(str(path)).val()
    assert loaded.isValid() and len(loaded.Solids()) == len(parts)
    bounds = loaded.BoundingBox()
    print(len(parts), "bodies. XYZ mm:",bounds.xlen,bounds.ylen,bounds.zlen)
    for name,(solid,_) in parts.items():
        cq.exporters.export(solid,str(OUT/(name+".step")))
