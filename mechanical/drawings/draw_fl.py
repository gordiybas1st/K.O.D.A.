"""python -m mechanical.drawings.draw_fl. Windows, ezdxf 1.4.5, reportlab."""
from math import atan2, cos, sin, degrees, hypot, radians
from pathlib import Path
import ezdxf
from ezdxf.enums import TextEntityAlignment
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from calculations.mechanical.front_left import B,C,ROOT,LEG

doc = ezdxf.new("R2010")
doc.units = ezdxf.units.MM
m = doc.modelspace()
font = Path("C:/Windows/Fonts/ARIALNI.TTF")
pdfmetrics.registerFont(TTFont("drawing",str(font)))
doc.styles.add("Drawing",font=font.name)
for layer in ("OUTLINE","DIM","AXIS","TEXT","FRAME"):
    doc.layers.add(layer)
pdf = Canvas(str(ROOT/"KODA_FL.pdf"),pagesize=(420*mm,297*mm))
pdf.setTitle("КОДА.01.01.000 ВО | KODA-mini | Передняя левая лапа")
pdf.scale(mm,mm)


def line(a,b,w=.25,layer="DIM"):
    pdf.setLineWidth(w)
    pdf.line(*a,*b)
    m.add_line(a,b,dxfattribs={"layer":layer,"lineweight":round(w*100)})


def text(x,y,value,h=3.5,angle=0):
    pdf.saveState()
    pdf.translate(x,y)
    pdf.rotate(angle)
    pdf.setFont("drawing",h/.72)
    pdf.drawCentredString(0,-h/2,value)
    pdf.restoreState()
    m.add_text(value,dxfattribs={"height":h,"rotation":angle,"style":"Drawing",
               "layer":"TEXT"}).set_placement((x,y),align=TextEntityAlignment.MIDDLE_CENTER)


def box(x,y,w,h,weight=.5):
    points=[(x,y),(x+w,y),(x+w,y+h),(x,y+h),(x,y)]
    for a,b in zip(points,points[1:]):
        line(a,b,weight,"FRAME")


def circle(p,r,w=.5):
    pdf.setLineWidth(w)
    pdf.circle(*p,r)
    m.add_circle(p,r,dxfattribs={"layer":"OUTLINE","lineweight":round(w*100)})


def axis(p,q):
    length=dist(p,q)
    ux,uy=(q[0]-p[0])/length,(q[1]-p[1])/length
    t=0
    while t<length:
        for delta,size in ((0,8),(10,1)):
            if t+delta<length:
                end=min(t+delta+size,length)
                line((p[0]+ux*(t+delta),p[1]+uy*(t+delta)),
                     (p[0]+ux*end,p[1]+uy*end),.18,"AXIS")
        t+=13


def dist(a,b):
    return hypot(a[0]-b[0],a[1]-b[1])


def arrow(p,ux,uy):
    pts=[p,(p[0]+4*ux-.65*uy,p[1]+4*uy+.65*ux),
         (p[0]+4*ux+.65*uy,p[1]+4*uy-.65*ux)]
    path=pdf.beginPath()
    path.moveTo(*p)
    for pt in pts[1:]:
        path.lineTo(*pt)
    path.close()
    pdf.drawPath(path,stroke=0,fill=1)
    m.add_solid(pts,dxfattribs={"layer":"DIM"})


def dim(a,b,offset,label):
    length=dist(a,b)
    u,v=(b[0]-a[0])/length,(b[1]-a[1])/length
    edge=offset+(2 if offset>0 else -2)
    for x,y in (a,b):
        line((x,y),(x-v*edge,y+u*edge))
    p=(a[0]-v*offset,a[1]+u*offset)
    q=(b[0]-v*offset,b[1]+u*offset)
    line(p,q)
    arrow(p,u,v)
    arrow(q,-u,-v)
    angle=degrees(atan2(v,u))
    text((p[0]+q[0])/2-v*3.5,(p[1]+q[1])/2+u*3.5,label,3.5,angle)


def link(a,b,r1,r2):
    length=dist(a,b)
    u,v=(b[0]-a[0])/length,(b[1]-a[1])/length
    for side in (-8,8):
        s,t=(r1*r1-64)**.5,(r2*r2-64)**.5
        line((a[0]-v*side+u*s,a[1]+u*side+v*s),
             (b[0]-v*side-u*t,b[1]+u*side-v*t),.5,"OUTLINE")
    axis(a,b)


def pivot(p,r):
    x,y=p
    circle(p,r)
    if r<13:
        circle(p,8,.25)
        circle(p,2.5)
    axis((x-r-3,y),(x+r+3,y))
    axis((x,y-r-3),(x,y+r+3))


box(20,5,395,287,.7)
box(20,278,70,14)
text(55,285,"КОДА.01.01.000 ВО",4,180)
for y,h,label in [(5,25,"Инв. № подл."),(30,35,"Подп. и дата"),(65,25,"Взам. инв. №"),
                  (90,25,"Инв. № дубл."),(115,35,"Подп. и дата")]:
    box(8,y,12,h,.25)
    line((13,y),(13,y+h))
    text(10.5,y+h/2,label,2.4,90)
text(397,2.6,"Формат А3",2.5)
# Проекция XZ
a=(90,244)
b=(a[0]+1000*B[0],a[1]+1000*B[2])
c=(a[0]+1000*C[0],a[1]+1000*C[2])
floor=c[1]-13
link(a,b,11,11)
link(b,c,11,13)
for point,r in ((a,11),(b,11),(c,13)):
    pivot(point,r)
text(110,272,"Вид со стороны левого борта",4)
text(73,251,"A",4)
text(143,167,"B",4)
text(66,81,"C",4)
dim(b,a,-27,"85")
dim(c,b,-27,"95")
line((43,floor),(156,floor))
dim((90,floor),a,48,"176,14*")
axis((a[0],a[1]-14),(a[0],a[1]-66))
arc = [(a[0]+54*sin(radians(t)),a[1]-54*cos(radians(t))) for t in range(26)]
for start,end in zip(arc,arc[1:]):
    line(start,end)
arrow(arc[0],1,0)
arrow(arc[-1],-cos(radians(25)),-sin(radians(25)))
text(99,197,"25°",3)
dim((c[0],c[1]),(b[0],c[1]),-40,"40,15*")
line((b[0],b[1]-11),(b[0],122))
line((b[0],108),(b[0],c[1]))
text(60,47,"+X",3.5)
line((46,40),(74,40))
arrow((74,40),-1,0)
line((46,40),(46,58))
arrow((46,58),0,-1)
text(39,56,"+Z")
# Поперечная проекция
o=(185,244)
a2=(o[0]+1000*LEG.offset,244)
b2=(a2[0],b[1])
c2=(a2[0],c[1])
text(205,282,"Вид спереди",4)
link(o,a2,11,11)
link(a2,b2,11,11)
link(b2,c2,11,13)
for point,r in ((o,11),(a2,11),(b2,11),(c2,13)):
    pivot(point,r)
text(169,249,"O",4)
text(236,245,"A",4)
text(236,167,"B",4)
text(239,82,"C",4)
dim(o,a2,23,"35")
line((210.81,c2[1]+9.19),(189,c2[1]+31))
arrow((210.81,c2[1]+9.19),-.7071,.7071)
line((189,c2[1]+31),(169,c2[1]+31))
text(179,c2[1]+35,"Ø26")
line((175,floor),(249,floor))
text(194,46,"+Y")
line((180,39),(208,39))
arrow((208,39),-1,0)
text(134,22,"Размеры в миллиметрах.  Все обозначения осей приведены для левой лапы.",3.5)
# Координаты
text(339,278,"Координаты центров относительно O, мм",4)
box(266,212,139,55)
for x in (299,335,369):
    line((x,212),(x,267))
for y in (223,234,245,256):
    line((266,y),(405,y))
for i,row in enumerate([("Центр","X","Y","Z"),("O","0","0","0"),("A","0","35","0"),
                         ("B","35,92","35","−77,04"),("C","−4,23","35","−163,14")]):
    for x,label in zip((282,317,352,387),row):
        text(x,261.5-11*i,label)
text(336,199,"Состав опытного узла",4)
for i,(name,qty) in enumerate([("MG996R, позиционный 180°","3"),("Подшипник 625ZZ, 5×16×5","3"),
                              ("Опорная ось Ø5, длина по вилке","3"),("Бедро, голень и переходная вилка","по 1"),
                              ("Накладка стопы","1")]):
    y=188-i*10
    text(321,y,name)
    text(388,y,qty)
    line((267,y-5),(405,y-5),.18)
for i,label in enumerate(["1. Эскизная компоновка. Изготовление по листу запрещено.",
                          "2. O — ось отведения. A — бедро. B — колено.",
                          "3. C — центр стопы. Сгиб колена 50°. Отведение 0°.",
                          "4. Шарниры и стержни показаны условно.",
                          "5. Посадки, крепёж и выходы жгутов уточнить обмером.",
                          "6. * Размеры для справок. Масса узла подлежит проверке."]):
    text(334,131-10*i,label,3.35)
# Основная надпись, 185×55
box(230,5,185,55,.7)
for x in (237,247,270,285,295):
    line((x,35 if x==237 else 5),(x,60),.5)
for y in range(10,60,5):
    line((230,y),(295,y),.5 if y==35 else .18)
for x,label in zip((233.5,242,258.5,277.5,290),("Изм.","Лист","№ докум.","Подп.","Дата")):
    text(x,37.5,label,2.3)
for i,label in enumerate(("Разраб.","Пров.","Т. контр.","","Н. контр.","Утв.")):
    text(238.5,32.5-5*i,label,2.5)
line((295,45),(415,45),.5)
line((365,5),(365,45),.5)
line((295,20),(365,20),.5)
for y in (20,25,40):
    line((365,y),(415,y),.5)
for x in (380,397):
    line((x,25),(x,45),.5)
for x in (370,375):
    line((x,25),(x,40),.25)
line((385,20),(385,25),.5)
for x,label in [(372.5,"Лит."),(388.5,"Масса"),(406,"Масштаб")]:
    text(x,42.5,label,2.5)
text(355,52,"КОДА.01.01.000 ВО",5)
text(330,37,"Лапа передняя левая",4)
text(330,28,"Чертёж общего вида",3.5)
text(330,12.5,"Эскизная компоновка",3.5)
text(367.5,32.5,"Э")
text(406,32.5,"1:1",4)
text(375,22.5,"Лист",2.5)
text(400,22.5,"Листов 1",2.5)
text(390,12.5,"KODA-mini",4)
pdf.save()
doc.saveas(ROOT/"KODA_FL.dxf")
