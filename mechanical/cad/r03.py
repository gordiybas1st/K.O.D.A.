"""Mini R03 • CAD studies only. python -B -m mechanical.cad.r03"""
from mechanical.cad.fl_r02 import *
from calculations.mechanical.front_left import sweep, DESIGN, torques
import numpy as np
dest=root/'mechanical/step/R03'
pic=root/'mechanical/drawings/R03'
for d in (dest,pic): d.mkdir(parents=True,exist_ok=True)
milk,grey,black,amber,steel,pcb,power='E8E6E0 292D32 101114 FF9B24 929AA4 20594D 433950'.split()
base=geometry()
v=tuple((a-b)/95 for a,b in zip(C,B))
shin=loc(B,v,Y)
def rounded(d,p,r,axis='Z'):
 return cq.Workplane().box(*d).edges('|'+axis).fillet(r).val().translate(p)
def shell(d,p,r,t,axis='Z'):
 a=list(d);a['XYZ'.index(axis)]+=2
 for j in range(3):
  if j!='XYZ'.index(axis):a[j]-=2*t
 return rounded(d,p,r,axis).cut(rounded(a,p,r-t,axis))
def leg(k):
 # Local Z runs from knee to foot, X spans the bearing and horn.
 w,h,t={'A':(16,16,2),'B':(18,18,1.6),'C':(20,19,1.8),'D':(18,16,2.4)}[k]
 y=w/2
 fork=[]
 for sign in (-1,1):
  ring=cylinder((32,-0.,0),X,12.5,5)
  wall=cq.Workplane('XZ').polyline([(32,0),(37,0),(37,17),(y,49),(y-3.5,49),(y-3.5,46),(32,15)]).close().extrude(10,both=True).val()
  arm=ring.fuse(wall).clean()
  if sign<0:arm=arm.mirror('YZ')
  fork.append(arm)
 beam=shell((w,h,40),(0,0,66),4,t)
 if k in 'ACD':beam=beam.cut(box((0,-h/2,67),(w-2*t,2*t+1,36)))
 if k=='D':beam=beam.cut(box((0,h/2,67),(w-2*t,2*t+1,36)))
 link=beam.fuse(box((0,0,46),(w,18,4)),box((0,0,85),(w,14,4)),*fork).clean().moved(shin)
 bx,_,bz=B
 for x,r in [(0,8)]:
  link=link.cut(cylinder((bx,-2,bz),Y,r,5))
 for x,r in [(0,3),(-7,1.2),(7,1.2)]:
  link=link.cut(cylinder((bx+x,67,bz),Y,r,5))
 # Snap bead and matching elastic socket. Zero nominal clearance for layout only.
 stud=cyl(5,87,7).fuse(cyl(6,94,2))
 link=link.fuse(stud.moved(shin)).clean()
 foot=cq.Workplane().sphere(13).val().translate((0,0,95)).intersect(box((0,0,100),(30,30,26))).cut(stud).moved(shin)
 g={f'L{i:02}':[(s,[grey,milk,grey,steel,black,black,grey][c]) for s,c in seq] for i,seq in base.items() if i not in (12,13,17,18)}
 g['L12']=[(link,milk)];g['L18']=[(foot,black)]
 if k=='C':
  lid=box((0,-h/2+t/2,67),(w-2*t-.4,t-.2,35.6)).moved(shin)
  g['L13']=[(lid,grey)]
  g['L12']+=[(box((0,h/2-t-2,67),(2.2,4,36)).moved(shin),milk)]
 # Rounded lightening pockets between the drives on the outer thigh.
 plate=g['L07'][0][0]
 plate=cq.Workplane(obj=plate).faces('>Y').edges().fillet(.65).val()
 g['L07']=[(plate,milk)]
 if k in 'BC':
  # Roll the case inward, retaining the indexed output disk.
  g['L01']=[(s.rotate(O,X,-90),c) for s,c in g['L01'][:-2]]+g['L01'][-2:]
 if k=='C':
  bezel=cylinder((0,64,0),Y,13.5,2).cut(cylinder((0,64,0),Y,3,2))
  for dx in [-7,7]:bezel=bezel.cut(cylinder((dx,64,0),Y,1.2,2))
  g['L07'].append((bezel,grey))
  g['L19']=[(cylinder((0,66,0),Y,15,2).cut(cylinder((0,66,0),Y,8,2)),milk)]
 return g
def body(k):
 g={}
 def add(n,s,c=milk):g.setdefault(n,[]).append((s,c))
 # z = 0 at O. Side rails and transverse members sit above the drive ears.
 L,W,H={'A':(235,100,36),'B':(250,110,41),'C':(262,116,46)}[k]
 for sign in [-1,1]:
  add('Frame',box((0,sign*42,20),(L,6,6)),grey)
  for x in [-100,100]:
   add('Frame',box((x,sign*21,20),(10,36,6)),grey)
  add('Frame',shell((312,17,6),(-9,sign*53.5,20),1.9,1.3,'X'),grey)
  for x in [-100,100]:
   add('Frame',box((x+41.5,sign*55,8),(5,13,18)).cut(cylinder((x+39,sign*55,0),X,2.5,5)),grey)
   if k in 'BC':
    pad=box((x-63,sign*68.5,3.5),(3,6.5,27))
    for dz in [-6.5,6.5]:pad=pad.cut(cylinder((x-64.5,sign*68.5,dz),X,1.9,3))
    add('Frame',pad,grey)
    add('Frame',box((x-63,sign*67,19),(4,10,4)),grey)
    continue
   pad=box((x-63,sign*55,13.75),(3,20,6.5))
   for dy in [-6.5,6.5]:pad=pad.cut(cylinder((x-64.5,sign*55+dy,13.5),X,1.9,3))
   add('Frame',pad,grey)
 add('Deck',rounded((L,W,1.6),(0,0,23.8),9),grey)
 z=24.6
 for name,x,y,a,b,h in [('N19',-23,0,106,35,26),('N07',-79,29,64,23,12),('N08',-77,-31,64,24,12),('N09',-28,32,20,16,7),('N21',9,-32,54,24,17),('N22',10,32,44,21,15),('N23_28',55,0,40,36,14),('N25_29_30_31_32_33',-95,0,30,34,20),('N12_27',55,32,35,20,10),('N24',55,-32,32,20,11)]:
  add(name,rounded((a,b,h),(x,y,z+h/2),2),power if name=='N19' else pcb)
 # Rear service opening, top switch and removable ventilated lid
 top=z+H
 skin=shell((L,W,H),(0,0,z+H/2),13,1.3).cut(box((-L/2,29,z+9),(9,18,13)))
 if k=='A':
  for sign in (-1,1):skin=skin.cut(rounded((140,10,20),(0,sign*W/2,z+17),5,'Y'))
 if k=='C':
  for sign in (-1,1):
   for xx in (-40,-8,24):skin=skin.cut(rounded((24,6,5),(xx,sign*W/2,z+9),2,'Y'))
 add('Skin',skin)
 lid=rounded((L,W,1.5),(0,0,top+.75),13)
 for x in range(-65,55,12):
  lid=lid.cut(rounded((5,45,4),(x,0,top),2))
 add('Lid',lid.cut(cyl(9,top-1,4,-94,0)))
 add('N26',cyl(8,top-12,16,-94),black)
 add('N26',cyl(11,top+4,4,-94),'B74432')
 for sign in [-1,1]:
  add('N11',rounded((34,1,3),(18,sign*(W/2+.5),top-8),1,'Y'),amber)
  if k!='A':
   for x in (-100,100):

    # Open underside, curved shoulder guards
    hood=shell((50,39,43),(x-10,sign*91,-2),16,1.4,'Y').intersect(box((x-10,sign*91,17),(60,42,10)))
    add('Guard',hood)

    add('Guard',box((x-10,sign*66.75,19),(10,9.5,2)))
 fw,fh,dep={'A':(76,55,16),'B':(82,58,22),'C':(94,64,27)}[k]
 x=L/2+dep/2+1.4;z=top-8
 add('Head',shell((dep,fw,fh),(x,0,z),16,1.4,'X'))
 add('Head',rounded((1.4,fw,fh),(x-dep/2-.7,0,z),16,'X').cut(box((x-dep/2,0,z-12),(6,15,7))))
 face=x+dep/2
 add('N10',rounded((8,61,44),(face-5,0,z),5,'X'),black)
 add('Glass',rounded((1,fw-3,fh-3),(face-.5,0,z),15,'X'),black)
 for s in (-1,1):
  yy=s*(fw/2-14)
  ear=cq.Workplane('YZ',origin=(x-4,yy,z+fh/2)).polyline([(-11,0),(11,0),(s*5,17)]).close().extrude(8).edges('|X').fillet(2).val()
  add('Ears',ear)
  add('Ears',cq.Workplane('YZ',origin=(x+4,yy,z+fh/2+2)).polyline([(-6,0),(6,0),(s*3,10)]).close().extrude(.6).val(),grey)
  for j in range(-3,4):
   add('Eyes',box((face+.2,13*s+j*2.15,z+3-abs(j)**1.6),(.4,2.1,3)), 'FAFCFF')
 return g

def compound(seq):return cq.Compound.makeCompound([s for s,c in seq])
def run(k):
 g=leg(k)
 for name,seq in g.items():
  for s,c in seq:assert s.isValid() and len(s.Solids())==1,(name,len(s.Solids()))
 data=body(k)
 for tag,x,y in [('FL',100,55),('FR',100,-55),('RL',-100,55),('RR',-100,-55)]:
  for n,seq in g.items():
   data[tag+'_'+n]=[((s if y>0 else s.mirror('XZ')).translate((x,y,0)),c) for s,c in seq]
 shapes={n:compound(seq) for n,seq in data.items()}
 rows=[['ID','ID','мм³']]
 bounds={n:s.BoundingBox() for n,s in shapes.items()}
 for a,b in combinations(shapes,2):
  if '_' in a and a[:2] in ('FR','RL','RR') and b[:2]==a[:2]:continue
  s,t=shapes[a],shapes[b]
  ba,bb=bounds[a],bounds[b]
  if any(getattr(ba,j+'max')<=getattr(bb,j+'min')+1e-5 or getattr(bb,j+'max')<=getattr(ba,j+'min')+1e-5 for j in 'xyz'):continue
  vol=s.intersect(t).Volume()
  if vol>.0001:rows.append([a,b,round(vol,4)])
 print(k,rows,flush=True)
 table(root/f'reports/R03_{k}_clash.csv',rows)


 for label,groups in [('FL',g),('Mini',data)]:
  asm=cq.Assembly(name=label+k)
  for n,seq in groups.items():
   for idx,(s,color) in enumerate(seq):
    assert s.isValid(),n
    asm.add(s,name=n+'_'+str(idx),color=cq.Color(*[a/255 for a in bytes.fromhex(color)]))
  file=str(dest/f'{label}_{k}.step')
  asm.export(file)
  recovered=cq.importers.importStep(file).val()
  assert recovered.isValid() and len(recovered.Solids())==sum(len(sh.Solids()) for seq in groups.values() for sh,c in seq)
  b=recovered.BoundingBox()
  print(label,k,b.xlen,b.ylen,b.zlen,flush=True)
 with open(root/'calculations/mechanical/FL_mass.csv',encoding='utf-8-sig') as f:
  old={r['ID']:float(r['Оценка г']) for r in csv.DictReader(f,delimiter=';')}
 scale={'N07':14,'N08':13,'N09':2,'N10':23,'N19':195,'N21':35,'N22':12,'N23_28':20,'N25_29_30_31_32_33':40,'N26':18,'N12_27':4,'N24':7,'Eyes':0}
 masses=[]
 for n,s in shapes.items():
  vol=s.Volume()/1000
  key=n[3:]
  m=scale.get(n,old.get(key,vol*1.27))
  if key in ['L12','L13','L18','L07']:m=vol*(.7 if key=='L18' else .8255)
  masses.append([n,round(vol,2),round(m,2),*np.round(s.Center().toTuple(),2)])
 for tag,x,y in [('FL',100,55),('FR',100,-55),('RL',-100,55),('RR',-100,-55)]:
  masses.append([tag+'_F',0,old['F1']+old['F2']+3+old['F4']+old['F5']/2+(1 if k=='C' else 0),x,y,-35])
 masses.append(['Harness_mounts',0,35,0,0,20])
 table(root/f'calculations/mechanical/R03_{k}.csv',[['ID','см³','г ASSUMPTION','X','Y','Z']]+masses)
 m=sum(r[2] for r in masses)
 cm=sum(np.array(r[3:])*r[2] for r in masses)/m
 legmass=sum(r[2] for r in masses if r[0].startswith('FL_'))
 print('mass',k,m,legmass,cm,flush=True)
 return m,legmass
if __name__=='__main__':
 for k in 'ABC':run(k)
