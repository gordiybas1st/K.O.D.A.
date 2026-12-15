"""Исследовательская сборка без посадок и крепёжных отверстий. CadQuery 2.8.0, мм."""
from pathlib import Path
import math
import cadquery as cq

ROOT = Path(__file__).resolve().parents[1]
HIP_X, HIP_Y, OFFSET, THIGH, SHIN = 100,55,35,85,95
HIP_HEIGHT = 176
HIP, KNEE = map(math.radians,(25,50))
assembly = cq.Assembly(name="KODA_study")
white = cq.Color(.88,.9,.9)
black = cq.Color(.12,.13,.14)
orange = cq.Color(1,.38,.06)


def box(x,y,z,center):
    return cq.Workplane("XY").box(x,y,z).translate(center).val()


def rod(a,b,r):
    direction = cq.Vector(*b).sub(cq.Vector(*a))
    return cq.Solid.makeCylinder(r,direction.Length,cq.Vector(*a),direction.normalized())


assembly.add(box(240,120,6,(0,0,HIP_HEIGHT+5)),name="frame_datum",color=white)
assembly.add(box(90,36,24,(-25,0,HIP_HEIGHT+20)),name="battery_allowance",color=orange)
assembly.add(box(62,64,48,(144,0,HIP_HEIGHT+30)),name="head_allowance",color=white)
for x, prefix in ((HIP_X,"F"),(-HIP_X,"R")):
    for s, suffix in ((1,"L"),(-1,"R")):
        name = prefix+suffix
        hip = (x,s*(HIP_Y+OFFSET),HIP_HEIGHT)
        knee = (x+THIGH*math.sin(HIP),hip[1],HIP_HEIGHT-THIGH*math.cos(HIP))
        foot = (knee[0]+SHIN*math.sin(HIP-KNEE),hip[1],knee[2]-SHIN*math.cos(HIP-KNEE))
        for part, shape, color in (
            ("roll",rod((x,s*HIP_Y,HIP_HEIGHT),hip,8),black),
            ("thigh",rod(hip,knee,8),white),("shin",rod(knee,foot,8),white),
            ("foot",cq.Workplane("XY").sphere(13).translate(foot).val(),black)):
            assembly.add(shape,name=name+"_"+part,color=color)

step = ROOT/"step"/"KODA_layout_study.step"
step.parent.mkdir(exist_ok=True)
assembly.export(str(step))
loaded = cq.importers.importStep(str(step)).val()
bounds = loaded.BoundingBox()
assert loaded.isValid()
print("STEP solids:", len(loaded.Solids()), "XYZ mm:", bounds.xlen,bounds.ylen,bounds.zlen)
# Габаритная болванка звена для проверки траектории, без сборочных отверстий.
template = rod((0,0,0),(0,0,-THIGH),8)
stl = ROOT/"stl"/"thigh_clearance_only.stl"
stl.parent.mkdir(exist_ok=True)
cq.exporters.export(template,str(stl))
