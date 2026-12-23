"""A2 review sheets, orthographic rasterization of OCC triangles and vector dimensions."""
from mechanical.cad.fl_r02 import *
import numpy as np,pymupdf as pdf
from PIL import Image
import io
parts=geometry()
u=72/25.4
doc=pdf.open()
navy='142D46';teal='007978';red='B83C20'
def rgb(h):return tuple(bytes.fromhex(h.strip('#')))
def col(h):return tuple(v/255 for v in rgb(h))
def line(a,b,c=navy,w=.3,dash=False):
 p.draw_line(np.multiply(a,u).tolist(),np.multiply(b,u).tolist(),color=col(c),width=w*u,dashes='[8 4] 0' if dash else None)
def text(x,y,t,h=4,c=navy,b=False):
 p.insert_text((x*u,y*u),t,fontname='bold' if b else 'reg',fontfile='C:/Windows/Fonts/arial'+('bd' if b else '')+'.ttf',fontsize=h*u,color=col(c))
def page(title,scale):
 global p
 p=doc.new_page(width=594*u,height=420*u)
 text(12,21,'KODA   /   MINI',9,navy,True)
 text(104,21,title,8,teal,True)
 text(528,20,'FL    /    %02d'%len(doc),7,navy,True)
 line((12,30),(582,30),navy,.6)
 line((12,395),(582,395))
 text(12,407,'N8R2     /     R02      •      22.12.2026      /      A2     •     мм      /      '+scale,4)
 text(435,407,'ЭСКИЗ     /     НЕ ДЛЯ ИЗГОТОВЛЕНИЯ',5,red,True)
def dim(a,b,offset,label):
 a,b=np.array(a,float),np.array(b,float)
 e=(b-a)/np.linalg.norm(b-a);n=np.array([-e[1],e[0]])
 for v,k in [(a,1),(b,-1)]:
  q=v+offset*n
  line(v,q+np.sign(offset)*n*2,teal,.22)
  for s in [-1,1]:line(q,q+e*k*3+n*s*.8,teal)
 line(a+offset*n,b+offset*n,teal)
 x,y=(a+b)/2+offset*n
 w=1.35*len(label)+1
 p.draw_rect(pdf.Rect((x-w)*u,(y-3)*u,(x+w)*u,(y+3)*u),color=None,fill=(1,1,1))
 text(x-w+1,y+1.6,label,4.4,teal,True)
def leader(a,b,t):
 line(a,b,navy,.32)
 p.draw_circle(tuple(np.multiply(a,u)),u,color=col(navy),fill=col(navy))
 text(b[0]+1,b[1]+1,t,4.2,navy,True)
def render(seq,center,scale,direction,shift={},labels=False):
 d=np.array(direction,float);d/=np.linalg.norm(d)
 x=np.cross(Z,d) if abs(d[2])<.99 else np.array(X,float)
 x/=np.linalg.norm(x) if x.dtype==float else 1
 mat=np.array([x,np.cross(x,d),d]).T
 meshes=[]
 for i,group in seq.items():
  for s,c in group:
   v,f=s.tessellate(.09,.23)
   meshes.append((i,(np.array([a.toTuple() for a in v])+shift.get(i,O))@mat,np.array(f),np.array(rgb(colors[c]))))
 v=np.vstack([m[1] for m in meshes])
 mid=(v.max(0)+v.min(0))/2
 def point(pt):return center+((np.array(pt)@mat-mid)*scale)[:2]
 res=5
 w,h=np.ceil(np.ptp(v,axis=0)[:2]*scale*res+4).astype(int)
 z=np.full((h,w),-1e5)
 img=np.full((h,w,3),255,np.uint8)
 ids=np.zeros_like(z,int)
 for i,v,f,color in meshes:
  q=(v-mid)*scale*res+[w/2,h/2,0]
  tri=q[f]
  normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
  brightness=.79-.27*(normal@[-.45,-.66,.61])/np.maximum(1e-10,np.linalg.norm(normal,axis=1))
  for (a,b,c),det,light in zip(tri,normal[:,2],brightness):
   if det> -1e-6:continue
   l,t=np.ceil(np.minimum(np.minimum(a,b),c)[:2]).astype(int)
   r,j=np.floor(np.maximum(np.maximum(a,b),c)[:2]).astype(int)+1
   if r<=l or j<=t:continue
   area=np.s_[t:j,l:r]
   xx=np.arange(l,r)-a[0];yy=np.arange(t,j)[:,None]-a[1]
   b=b-a;c=c-a
   m=(xx*c[1]-yy*c[0])/det;n=(yy*b[0]-xx*b[1])/det
   depth=a[2]+m*b[2]+n*c[2]
   mask=(m>=-1e-7)&(n>=-1e-7)&(m+n<=1.000001)&(depth>z[area])
   z[area][mask]=depth[mask];ids[area][mask]=i
   img[area][mask]=np.minimum(255,color*light+7)
 for axis in (0,1):
  edge=(np.abs(z-np.roll(z,1,axis))>6)&(ids>0)
  img[edge]=img[edge]*.48
 buf=io.BytesIO();Image.fromarray(img).save(buf,'PNG')
 origin=np.array(center)-np.array([w,h])/2/res
 p.insert_image(pdf.Rect(*(np.r_[origin,origin+[w/res,h/res]]*u)),stream=buf.getvalue())
 if labels:
  pts=[]
  for i in seq:
   ys,xs=np.where(ids==i)
   if not len(xs):print('hidden',i);continue
   k=np.argmin((ys-ys.mean())**2+(xs-xs.mean())**2)
   a=origin+np.array([xs[k],ys[k]])/res
   pts.append((a[1],a[0],i))
  for side in (-1,1):
   last=43
   for y0,x0,i in sorted(pts):
    if (x0<center[0])!=(side<0):continue
    dest=max(last,y0+({2:22,4:-11,15:8,14:10}.get(i,0)));last=dest+10
    leader((x0,y0),(center[0]+side*(w/res/2+31),dest),'L%02d'%i)
 return point
iso=(.72,1,.48)
shift={1:(-55,0,0),2:(86,0,0),4:(54,0,0),5:(0,0,50),6:(0,-65,0),7:(0,64,0),8:(0,-107,0),9:(0,-145,0),10:(0,32,0),11:(0,0,0),12:(0,-115,0),13:(0,154,0),14:(0,-162,0),15:(0,-192,0),16:(0,88,0),17:(0,256,0),18:(0,0,0)}
page('Передняя левая лапа    /    кинематическая цепь','3:2   •   виды 1:2')
f=render(parts,(167,201),1.5,iso)
for pt,tag,dx,dy in [(O,'O   +X',-60,-38),(A,'A   −Y',96,-9),(B,'B   +Y',-64,18),(C,'C',54,12)]:
 a=f(pt);leader(a,a+[dx,dy],tag)
for j,(n,t) in enumerate([(X,'Спереди'),(Y,'Слева'),(Z,'Сверху')]):
 render(parts,(330+94*j,99),.5,n)
 text(309+j*94,162,t,4.5,teal,True)
for i,name in enumerate(names):
 x=295+143*(i//9);y=188+15*(i%9)
 text(x,y,'L%02d'%(i+1),4.6,teal,True);text(x+17,y,name,4.6)
text(293,337,'0°  /  25°  /  50°      •      O → A   35     /     A → B   85     /     B → C   95',5,navy,True)
text(293,352,'Положительное вращение по правилу правой руки. Выноски на листе 02.')
for i,t in enumerate(['Сервопривод','Печать','Оси и качалки','Опоры и крепёж','Эластомер / крышки']):
 x=23+i*109;line((x,379),(x+13,379),colors[i],4);text(x+18,381,t,4.6)
page('Разнесение    /    идентификаторы спецификации','1:1')
g=render(parts,(276,205),1,iso,shift,True)
for pt,lo,hi in [(O,(-110,0,0),(135,0,0)),(A,(0,-160,0),(0,110,0)),(B,(0,-205,0),(0,170,0)),(C,(0,-128,0),(0,296,0))]:
 line(g(np.add(pt,lo)),g(np.add(pt,hi)),teal,.24,True)
text(20,379,'O   вдоль X      /      A, B, C   вдоль Y      •      L05 поднят для обзора. L10 и L16 включают центральный винт. Комплекты F1–F5 уточнить.',4.6)



page('MG996R    /    карта обмера партии N01','4:1   •   аксонометрия 2:1')
front=render({1:motor()},(181,118),4,Z)
side=render({1:motor()+horn()},(181,283),4,(0,-1,0))
render({1:motor()+horn()},(473,103),2,(.6,-1,.7))
dim(front((-10,10,0)),front((30.9,10,0)),-22,'A')
dim(front((-17,-10,0)),front((37.9,-10,0)),28,'D')
dim(front((-13.5,6.5,0)),front((34.4,6.5,0)),-28,'E')
dim(front((-17,10,0)),front((-17,-10,0)),15,'B')
dim(front((34.4,6.5,0)),front((34.4,-6.5,0)),-20,'F')
dim(front((-10,0,0)),front(O),8,'G')
leader(front((-13.5,-6.5,0)),(23,160),'H')
leader(front(O),(210,92),'J')
dim(side((-10,0,-36.7)),side((-10,0,6)),-49,'C')
leader(side((34.4,0,-8)),(265,213),'K')
leader(side((0,0,6)),(176,189),'L')
leader(side((45,0,-31)),(300,314),'M')
for j,t in enumerate(['A  Длина корпуса    40,9','B  Ширина    20','C  Высота до вала    42,7*','D  Размах ушей    54,9','E  Шаг вдоль    47,9','F  Шаг поперёк    13','G  Ось от торца    10','H  Отверстия    Ø3,8','J  Шлиц, зубья, Ø    TBD','K  Ухо, толщина и уступ','L  Винт, резьба и вылет','M  Кабель, штекер, изгиб','N  Диск и шаг отверстий','P  Масса и маркировка']):
 x=337+j%2*124;y=185+j//2*25
 text(x,y,t,4.4);line((x,y+10),(x+111,y+10),'94A9B6')
text(22,386,'* Границы размера C проверить. A–C по карточке 39177178. Остальное — гипотеза. Снять качалку, записать партию, прибор и результаты для каждой сервы.',4.5,red)
page('Базы и размеры    /    исходная поза FL','3:2   •   сверху 3:4')
f=render(parts,(168,204),1.5,Y)
v=render(parts,(372,203),1.5,X)
top=render(parts,(524,112),.75,Z)
dim(f(A),f(B),-32,'85')
dim(f(B),f(C),-32,'95')
dim(v(O),v(A),-39,'35')
dim(v((0,72,0)),v((0,72,-176.1354)),-26,'176,14')
dim(v((0,-2,C[2])),v((0,72,C[2])),33,'74')
leader(f(C)+[0,19.5],(232,367),'R13')
for a,t in [(O,'O'),(A,'A'),(B,'B')]:
 q=top(a) if t=='O' else f(a)
 line(q-[28,0],q+[28,0],teal,.4,True)
 text(q[0]-40,q[1]-12,t+'–'+t,4.4,teal,True)
 line(q-[0,8],q+[0,8],teal,.3)
for j,t in enumerate(['X вперёд • Y влево • Z вверх','O–O   Y = 0','A–A   Z = 0','B–B   Z = −77,04','Ось C   Ø8, сквозная','Контакт ниже C на 13','Пределы хода TBD','Сечения на листах 05–07']):
 text(477,202+j*19,t,4.6)
text(19,382,'Слева    /    Y+                                                      Спереди    /    X+                                      Габарит с выводами  140,9 × 84 × 193,1',5,teal,True)
def section(indices,axis,z0,scale,x0,y0):
 # Horizontal ordinate is the joint axis. Each cut face keeps its inner wires.
 for i in indices:
  for s,c in parts[i]:
   bb=s.BoundingBox()
   if not (bb.ymin<0<bb.ymax if axis==X else bb.zmin<z0<bb.zmax):continue
   plane=cq.Plane((0,0,z0),xDir=axis,normal=Y if axis==X else Z)
   if axis==X:s=s.intersect(box((0,0,0),(300,90,42)))
   elif j==1:s=s.intersect(box((0,35,0),(36,150,100)))
   if not s.Solids():continue
   cut=cq.Workplane(plane).newObject([s]).section().val()
   for face in cut.Faces():
    sh=p.new_shape()
    edges=[]
    for wire in face.Wires():
     pts=wire.sample(.015)[0]
     path=[((x0+scale*(a.x if axis==X else a.y))*u,(y0-scale*(a.z if axis==X else a.x-zref))*u) for a in pts]
     sh.draw_polyline(path+[path[0]])
     edges.extend(zip(path,path[1:]+path[:1]))
    sh.finish(fill=tuple(.52+.48*q for q in col(colors[c])),color=col(navy),even_odd=True,width=.9)
    sh.commit()
    if not edges:continue
    sums=[sum(a) for a,b in edges]
    hatch=p.new_shape()
    for k in np.arange(min(sums)+5,max(sums),12):
     cross=sorted(a[0]+(b[0]-a[0])*(k-sum(a))/(sum(b)-sum(a)) for a,b in edges if min(sum(a),sum(b))<=k<max(sum(a),sum(b)))
     for l,r in zip(cross[::2],cross[1::2]):hatch.draw_line((l,k-l),(r,k-r))
    hatch.finish(color=col(navy),width=.27,closePath=False)
    hatch.commit()
 line((18,y0),(571,y0),teal,.3,True)
for j,(tag,indices,xx,sc,zz,notes) in enumerate([
 ('O',[1,2,3,4],373,3.8,0,['Рама держит L01 и L02. Качалка L01 ведёт L03.','L04 в L03 вращается наружным кольцом. Внутреннее на L02.','В проекции между фланцами пусто. Траверса смещена к Y = 13…16.']),
 ('A',[3,5,6,7,8,9,10],137,5,0,['L03 держит L05 и палец L09. Диск L10 ведёт L07.','Стяжки связывают L07 и L06. Наружное кольцо L08 следует за L06.','Между L06 и траверсой 2 мм. Между торцом L09 и крышкой 0,3 мм.']),
 ('B',[6,7,11,12,13,14,15,16],165,5,B[2],['L06 держит L11 и L15. Удлинитель L16 проходит в L07 к L13.','L13 через стяжки ведёт L12. Наружное кольцо L14 следует за L12.','Втулка Ø8 в Ø10. Радиально 1 мм, от диска до L07 по оси 0,5 мм.'])]):
 page('Сечение   '+tag+'–'+tag+'    /    '+['отведение','бедро','колено'][j],['3,8:1','5:1','5:1'][j])
 zref=B[0] if j==2 else 0
 section(indices,X if j==0 else Y,zz,sc,xx,155)
 lo=[32,6,-2][j]
 dim((xx+sc*lo,155+8*sc),(xx+sc*(lo+5),155+8*sc),54 if j!=2 else 45,'5')
 for pos,label,dy in [[(-70,'L01',8),(-44,'L03',5),(34,'L04',6),(41,'L02',0)],[(8,'L08',6),(14,'L09',0),(33,'L05',6),(57,'L10',6),(62,'L07',5)],[(0,'L14',6),(10,'L15',0),(30,'L11',5),(61,'L07',7),(66,'L16',6),(70,'L13',5)]][j]:
  a=xx+sc*pos
  leader((a,155-dy*sc),(a+(pos-27)*.35,57),label)
 for k,t in enumerate(notes):text(20,274+18*k,t,5.3,navy,k==0)
 text(20,341,'625ZZ     /     Ø5 × Ø16 × 5      •      Наружное кольцо в гнезде, внутреннее на неподвижном пальце. Посадка и осевые стопоры TBD.',4.6,red)
 text(20,360,'Сначала закрепить серву и центральный винт, затем установить щёки. Доступ отвёртки со стороны выхода. Не зажимать оба кольца.',4.5)
 text(20,378,'Местный разрез без внутренностей редуктора. Синий — привод, оранжевый — несущая деталь, серый — передача и опора.',4.5)
doc.subset_fonts()
doc.save(str(out/'FL_R02.pdf'),deflate=True,garbage=4)
for i,sheet in enumerate(pdf.open(str(out/'FL_R02.pdf')),1):
 sheet.get_pixmap(dpi=150).save(str(out/f'{i:02}.png'))






