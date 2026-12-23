from mechanical.cad.fl_r02 import *
from calculations.mechanical.front_left import sweep,DESIGN,torques
from calculations.load_cases import jacobian
import xml.etree.ElementTree as ET
def test():
 tree=ET.parse(root/'simulation/mujoco/koda.xml')
 for tag in ['FL','FR','RL','RR']:
  sign=1 if tag[1]=='L' else -1
  body=tree.find(f".//body[@name='{tag}']")
  def vec(node,key):return tuple(map(float,node.get(key).split()))
  assert vec(body,'pos')==(.1 if tag[0]=='F' else -.1,.055*sign,0)
  for axis,limits in zip([(sign,0,0),(0,-1,0),Y],LEG.limits):
   joint=body.find('joint')
   assert vec(joint,'axis')==axis and vec(joint,'range')==limits
   body=body.find('body')
  node=tree.find(f".//body[@name='{tag}']/body")
  assert vec(node,'pos')==(0,sign*LEG.offset,0)
  assert vec(node.find('body'),'pos')==(0,0,-LEG.thigh)
  foot=node.find(f"body/geom[@name='foot{tag}']")
  assert vec(foot,'pos')==(0,0,-LEG.shin) and float(foot.get('size'))==FOOT_R/1000
 for dx,dz,q,t in sweep():
  p=LEG.forward(*q)
  assert math.dist(LEG.inverse(*p),q)<1e-8
  for i in range(3):
   q2=list(q);q2[i]+=1e-7
   assert math.dist([(a-b)/1e-7 for a,b in zip(LEG.forward(*q2),p)],[row[i] for row in jacobian(q,LEG)])<1e-6
 assert abs(torques(Q,DESIGN)[2]-.575822)<1e-6
 print('FK IK J MJCF OK')
def audit():
 test()
 parts=geometry()
 solids={i:cq.Compound.makeCompound([s for s,c in seq]) for i,seq in parts.items()}
 assert math.dist(solids[18].Center().toTuple(),C)<1e-6
 rows=[['L','L','зазор мм','пересечение мм³']]
 for i,j in combinations(solids,2):
  a,b=solids[i],solids[j]
  gap=a.distance(b)
  if gap>2:continue
  vol=a.intersect(b).Volume() if gap<1e-5 else 0
  if vol>.0001:print('CLASH',i,j,vol,flush=True)
  rows.append([i,j,round(gap,4),round(vol,4)])
 table(root/'reports/FL_clearance.csv',rows)


 rows=[['Ввод','Препятствие','Отвод мм','Объём мм3']]
 for i,axis in [(5,Y),(11,Y),(7,Y),(13,Y),(17,Y),(8,(0,-1,0)),(14,(0,-1,0)),(4,X)]:
  for offset in [2,10,25,55]:
   s=solids[i].translate(tuple(v*offset for v in axis))
   for j in {5:[3],11:[6],7:[6,11,10],13:[12,16],17:[12,13,18],8:[6],14:[12],4:[3]}[i]:
    vol=s.intersect(solids[j]).Volume()
    rows.append([i,j,offset,round(vol,4)])
    if vol>.0001:print('blocked',i,j,offset,vol)
 for i,x,y,z,targets in [(1,-46,0,0,[3]),(5,0,59,0,[7]),(11,B[0],67,B[2],[13])]:
  tool=cylinder((x,y,z),X if i==1 else Y,2,30)
  for j in targets:rows.append(['Инструмент '+str(i),j,0,round(tool.intersect(solids[j]).Volume(),4)])
 table(root/'reports/FL_paths.csv',rows)
 with (root/'calculations/mechanical/FL_mass.csv').open(encoding='utf-8-sig') as f:
  mass=sum(float(row['Оценка г']) for row in csv.DictReader(f,delimiter=';'))
 total=(4*mass+195+325)/1000
 table(root/'calculations/mechanical/FL_loads.csv',[['dx мм','dz мм','O 1.5','A 1.5','B 1.5','O R02','A R02','B R02']]+[[x,z,*t,*torques(q,DESIGN*total/1.5)] for x,z,q,t in sweep()])


if __name__=='__main__':audit()
