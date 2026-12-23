"""Discrete clearance checks for the redesigned FL fork relative to thigh."""
from mechanical.cad.r03 import *
rows=[['case','mode','dx','lift or stroke','min gap mm','interference mm3']]
for k in 'ABC':
 g=leg(k)
 moving=compound(g['L12']+g['L18']+g.get('L13',[]))
 fixed=compound(g['L06']+g['L07']+g['L11'])
 def measure(s,mode,x,z):
  gap=s.distance(fixed)
  volume=s.intersect(fixed).Volume() if gap<1e-5 else 0
  rows.append([k,mode,x,z,round(gap,4),round(volume,4)])
 for x,z,q,t in sweep():
  # Hip rotation is common to both bodies, cancel it in the relative frame.
  measure(moving.rotate(B,np.add(B,Y).tolist(),math.degrees(q[2]-Q[2])),'knee',x,z)
 for stroke in [2,5,10,20,30,45,65,90]:
  measure(moving.translate(tuple(i*stroke for i in v)),'assembly',0,stroke)
 print(k,min(r[-2] for r in rows[1:] if r[0]==k),max(r[-1] for r in rows[1:] if r[0]==k),flush=True)
table(root/'reports/R03_motion.csv',rows)

