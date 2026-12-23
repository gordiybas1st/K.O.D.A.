"""python -B -m mechanical.cad.fl_r02. All new interfaces ASSUMPTION, mm."""
import sys
if sys.platform == "win32":
 # The OCP wrappers import all VTK chart libraries even for STEP-only builds.
 import OCP.OCP as occ
 sys.modules.setdefault("OCP.IVtkOCC",occ.IVtkOCC)
 sys.modules.setdefault("OCP.IVtkVTK",occ.IVtkVTK)
from mechanical.cad.front_left import LEG,Q,EDGE,SERVO,SIDE,THICK,FOOT_R,YOKE_X,cheek,cylinder,build,cq,Path,math,combinations
import csv
root=Path(__file__).resolve().parents[2]
out=root/'mechanical/drawings/R02'
step=root/'mechanical/step/R02'
for d in (out,step):d.mkdir(exist_ok=True,parents=True)
O=(0,0,0)
A=(0,LEG.offset*1000,0)
B=(LEG.thigh*1000*math.sin(Q[1]),A[1],-LEG.thigh*1000*math.cos(Q[1]))
C=tuple(x*1000 for x in LEG.forward(*Q))
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
names=['MG996R • отведение','Палец опоры O','Вилка O с траверсой','625ZZ • опора O','MG996R • бедро','Бедро внутреннее','Бедро наружное','625ZZ • опора A','Палец опоры A','Качалка A','MG996R • колено','Голень внутренняя','Голень наружная','625ZZ • опора B','Палец опоры B','Качалка B с удлинителем','Ось стопы','Стопа']
colors=['#236ad0','#f58629','#60758b','#c4d2e0','#203452','#efbf36','#b73b32']
def box(p,d):return cq.Workplane().box(*d).val().translate(p)
def cyl(r,z,h,x=0,y=0):return cylinder((x,y,z),Z,r,h)
def holes(s,z,h):
 for x in [-7,7]:s=s.cut(cyl(1.2,z,h,x))
 return s
length,width,total=SERVO
depth=total-6
ear=7
pitch=length+ear
def motor():
 m=[]
 def add(s,c=0):m.append((s,c))
 for z,h,c in [(-depth,3,4),(-depth+3,depth-8,0),(-5,5,0)]:
  add(cq.Workplane().box(length,width,h).edges('|Z').fillet(1.5).val().translate((length/2-EDGE,0,z+h/2)),c)
 for x in [-EDGE-ear/2,length-EDGE+ear/2]:
  lug=box((x,0,-8),(ear,width,3))
  for y in [-6.5,6.5]:lug=lug.cut(cyl(1.9,-10,5,x,y))
  add(lug)
 add(cyl(9,0,2))
 add(cyl(5,0,3,15))
 add(cyl(3,2,4).cut(cyl(1,3,3)),3)
 for i,c in enumerate([4,6,5]):
  add(cylinder((length-EDGE,(i-1)*1.6,-31),X,.73,16),c)
 add(box((length-EDGE+20,0,-31),(8,7.6,3)),4)
 return m
def horn(ext=0):
 gap=.5 if ext else 0
 disk=holes(cyl(10,3+ext+gap,3-gap),3+ext,3)
 if ext:disk=disk.fuse(cyl(4,3,ext+gap))
 return [(disk.cut(cyl(3,3,3)).cut(cyl(1,6,max(ext,.1))),2),
 (cyl(2.4,6+ext,1.5).fuse(cyl(1,3,3+ext)),3)]
def loc(p,axis=Y,xd=X):return cq.Plane(p,xDir=xd,normal=axis).location
def move(seq,l):return [(s.moved(l),c) for s,c in seq]
def bearing(p,axis):
 return [(cylinder(p,axis,r,5).cut(cylinder(p,axis,b,5)),c) for r,b,c in [(8,6.6,3),(6.6,4,2),(4,2.5,3)]]
def geometry():
 parts={}
 def put(i,s,c=1):parts[i]=s if isinstance(s,list) else [(s,c)]
 mo=motor()
 put(1,move(mo+horn(),loc((-52,0,0),X,(0,0,-1))))
 put(2,cylinder((31,0,0),X,2.5,13),2)
 bridge=cq.Workplane('YZ',origin=(YOKE_X,A[1]/2,0)).slot2D(A[1]+22,22).extrude(5).val().cut(cylinder((32,0,0),X,8,5))
 flange=cq.Workplane('YZ',origin=(-46,3,0)).slot2D(30,22).extrude(5).val()
 for z,r in [(0,3),(7,1.2),(-7,1.2)]:flange=flange.cut(cylinder((-46,0,z),X,r,5))
 rail=box((-4.5,14.5,0),(73,3,17)).cut(cylinder((0,13,0),Y,2.5,3))
 def seats(frame,base,low):
  for x in (-EDGE-ear/2,length-EDGE+ear/2):
   pad=box((x,0,(low-9.5)/2),(6,18,-9.5-low))
   for z in (-6.5,6.5):pad=pad.cut(cyl(1.9,low,-9.5-low,x,z))
   if x>0:pad=pad.cut(box((x,0,-20),(8,5.5,27)))
   frame=frame.fuse(pad.moved(base))
  return frame.clean()
 put(3,seats(bridge.fuse(rail,flange),loc((0,53,0),Y,(-1,0,0)),-37))
 put(4,bearing((32,0,0),X))
 la=loc((0,53,0),Y,(-1,0,0))
 put(5,move(mo,la))
 put(6,cheek(A,B,6,(8,2.5)))
 def drive(p,q,y,r):
  s=cheek(p,q,y,(3,r))
  for dx in [-7,7]:s=s.cut(cylinder((p[0]+dx,y,p[2]),Y,1.2,5))
  return s
 put(7,drive(A,B,59,5))
 put(8,bearing((0,6,0),Y))
 put(9,cylinder((0,5,0),Y,2.5,11),2)
 put(10,move(horn(),la))
 bx,_,bz=B
 lb=loc((bx,53,bz),Y,(-math.sin(Q[1]),0,math.cos(Q[1])))
 put(11,move(mo,lb))
 saddle=box((10,0,-39.5),(54,18,5)).cut(cyl(2.5,-42,5))
 put(6,seats(parts[6][0][0].fuse(saddle.moved(lb)),lb,-37))
 put(12,cheek(B,C,-2,(8,4)))
 put(13,drive(B,C,67,4))
 put(14,bearing((bx,-2,bz),Y))
 put(15,cylinder((bx,-3,bz),Y,2.5,19),2)
 put(16,move(horn(8),loc((bx,53,bz))))
 axle=cylinder((C[0],-2,C[2]),Y,4,74)
 put(17,axle,2)
 put(18,cq.Workplane().sphere(FOOT_R).val().translate(C).cut(axle),4)
 # Tie cheeks through the webs beside the lightening slot.
 for i,j,start,end,y,span in [(6,7,A,B,11,48),(12,13,B,C,3,64)]:
  dx,dz=end[0]-start[0],end[2]-start[2]
  for side in (-1,1):
   x,z=start[0]+.5*dx+side*8.5*dz/math.hypot(dx,dz),start[2]+.5*dz-side*8.5*dx/math.hypot(dx,dz)
   post=cylinder((x,y,z),Y,2.7,span)
   drill=cylinder((x,y-5,z),Y,1.2,span+10)
   put(i,parts[i][0][0].fuse(post).cut(drill))
   put(j,parts[j][0][0].cut(drill))
 return parts
def table(path,rows):
 with path.open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f,delimiter=';').writerows(rows)
def export(name,parts):
 a=cq.Assembly(name=name)
 for i,seq in parts.items():
  for j,(s,c) in enumerate(seq):
   assert s.isValid() and len(s.Solids())==1,(i,j)
   a.add(s,name=f'L{i:02}_{j:02}',color=cq.Color(*[int(colors[c][k:k+2],16)/255 for k in (1,3,5)]))
 path=str(step/(name+'.step'))
 a.export(path)
 s=cq.importers.importStep(path).val()
 assert s.isValid() and len(s.Solids())==sum(map(len,parts.values()))
 b=s.BoundingBox()
 print(name,len(s.Solids()),b.xlen,b.ylen,b.zlen,flush=True)
if __name__=='__main__':
 parts=geometry()
 export('MG996R',{1:motor()+horn()})
 export('FL_R02',parts)
 for f in [step.parent/'KODA_layout_study.step',step.parent/'KODA_FL/KODA_FL.step',root.parent.parent/'engineering/03_cad/assembly/Mini.step']:
  if f.exists():
   b=cq.importers.importStep(str(f)).val().BoundingBox()
   print(f.name,b.xlen,b.ylen,b.zlen,flush=True)




 rows=[['ID','R01','R02','Поз.','XYZ мм в сборке','Материал','Объём см3','Оценка г','Слайсер г','Весы г','Статус']]
 old=list(build())
 for i,seq in parts.items():
  g=cq.Compound.makeCompound([s for s,c in seq])
  b=g.BoundingBox()
  v=g.Volume()/1000
  cat=0 if i in (1,5,11) else 1 if i in (3,6,7,12,13) else 2 if i in (4,8,14) else 3 if i in (10,16) else 4 if i==18 else 5
  rows.append([f'L{i:02}',old[i-1],names[i-1],['N01','N14','N03','N02','N06*','N04*'][cat],'%.1f × %.1f × %.1f'%(b.xlen,b.ylen,b.zlen),['узел','PETG','сталь','полимер','TPU','сталь'][cat],round(v,3),round([55,v*1.27*.65,5,v*1.2,v*.7,7.85*v][cat],2),'','','ASSUMPTION'])
 for key,label,m in [('F1','12 комплектов ушей, по 1 г',12),('F2','6 комплектов качалок по 0,5 г',3),('F3','Стопоры и шайбы четырёх осей',4),('F5','4 стяжки щёк с гайками по 2 г',8),('F4','Петли и удлинители',5)]:
  rows.append([key,'',label,'TBD','','','',m,'','','EXPERIMENT_REQUIRED'])
 table(root/'calculations/mechanical/FL_mass.csv',rows)
 print(sum(row[7] for row in rows[1:]))




