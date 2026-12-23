"""SI. Thin-wall screening only, no material allowables."""
from mechanical.cad.r03 import *
from calculations.mechanical.r02 import test
test()
E,G=1.5e9,.55e9
rows=[['case','leg g','total g','knee neutral Nm','peak Nm','F N','I m4','J m4','stress Pa','tip m','twist deg','head g','balance mm']]
for k,(w,h,t) in zip('ABCD',[(16,16,2),(18,18,1.6),(20,19,1.8),(18,16,2.4)]):
 w,h,t=w/1000,h/1000,t/1000
 g=leg(k)
 with (root/f"calculations/mechanical/R03_{'B' if k=='D' else k}.csv").open(encoding='utf-8-sig') as f:
  mass={r[0]:list(map(float,r[2:])) for r in list(csv.reader(f,delimiter=';'))[1:]}
 if k=='D':
  for prefix in ('FL','FR','RL','RR'):
   mass[prefix+'_L12'][0]=compound(g['L12']).Volume()*.0008255
 total=sum(v[0] for v in mass.values())
 fl=sum(v[0] for n,v in mass.items() if n.startswith('FL_'))
 force=DESIGN*total/1500
 torque=max(torques(q,force)[2] for x,z,q,m in sweep())
 I=(h*w**3-(h-2*t)*(w-2*t)**3)/12
 J=2*(w-t)**2*(h-t)**2*t/(w+h-2*t)
 if k!='B':
  count=2 if k=='D' else 1
  I-=count*t*(w-2*t)**3/12
  J=(2*h+(2-count)*(w-2*t))*t**3/3
 cm=sum(v[0]*np.array(v[1:]) for v in mass.values())/total
 head=sum(mass[n][0] for n in ('Ears','Glass','Head','N10'))
 margin=min(90-abs(cm[1]),100-abs(cm[0]-C[0]))
 rows.append([k,round(fl,2),round(total,2),torques(Q,force)[2],torque,force,I,J,force*.04*w/(2*I),force*.04**3/(3*E*I),math.degrees(force*.01*.04/(G*J)),round(head,2),round(margin,2)])
 print([round(float(x),4) if j else x for j,x in enumerate(rows[-1])])
 for n in ('L14','L15','L16','L06','L07','L11'):
  assert compound(g['L12']).intersect(compound(g[n])).Volume()<1e-4
table(root/'calculations/mechanical/R03_compare.csv',rows)

results={r[0]:(r[2],r[1]) for r in rows[1:4]}
table(root/'calculations/mechanical/R03_grid.csv',[['dx','lift','case','O','A','B']]+[[x,z,k,*torques(q,DESIGN*m/1500)] for x,z,q,t in sweep() for k,(m,l) in results.items()])
