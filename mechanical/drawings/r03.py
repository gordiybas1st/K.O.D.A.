"""Orthographic CAD previews. Run after mechanical.cad.r03."""
from mechanical.cad.r03 import *
from PIL import Image,ImageDraw,ImageFont
from numba import njit
from scipy.ndimage import gaussian_filter
@njit
def paint(tri,colors,w,h):
 depth=np.full((h,w),-10000.)
 image=np.zeros((h,w,3),np.float32)
 for i in range(len(tri)):
  a,b,c=tri[i]
  nx,ny,nz=np.cross(b-a,c-a)
  if nz>=-1e-8:continue
  norm=math.sqrt(nx*nx+ny*ny+nz*nz)
  diffuse=max(0,(nx*.48+ny*.72-nz*.5)/norm)
  spec=max(0,(nx*.24+ny*.38-nz*.89)/norm)**20
  light=.55+.47*diffuse+.10*max(0,-nx/norm)
  for y in range(max(0,math.ceil(min(a[1],b[1],c[1]))),min(h,int(max(a[1],b[1],c[1]))+1)):
   for x in range(max(0,math.ceil(min(a[0],b[0],c[0]))),min(w,int(max(a[0],b[0],c[0]))+1)):
    m=((x-a[0])*(c[1]-a[1])-(y-a[1])*(c[0]-a[0]))/nz
    n=((y-a[1])*(b[0]-a[0])-(x-a[0])*(b[1]-a[1]))/nz
    if m< -1e-6 or n< -1e-6 or m+n>1.000001:continue
    z=a[2]+m*(b[2]-a[2])+n*(c[2]-a[2])
    if z>depth[y,x]:
     depth[y,x]=z
     for j in range(3):image[y,x,j]=colors[i,j]*light+spec*36+4
 return image,depth
def mesh(g):
 res={}
 for name,seq in g.items():
  faces=[];colors=[]
  for s,c in seq:
   v,f=s.tessellate(.09,.24)
   faces.append(np.array([a.toTuple() for a in v])[f])
   colors.extend([tuple(bytes.fromhex(c))]*len(f))
  res[name]=(np.concatenate(faces),np.array(colors))
 return res
def scene(k):
 data=mesh(body(k));one=mesh(leg(k))
 for tag,x,y in [('FL',100,55),('FR',100,-55),('RL',-100,55),('RR',-100,-55)]:
  for n,(tri,c) in one.items():
   t=tri if y>0 else tri[:,::-1]*[1,-1,1]
   data[tag+'_'+n]=(t+[x,y,0],c)
 return data,one
skins={'Skin','Lid','Guard','Head','Ears'}
iso=(.82,1,.48)
def view(data,d=iso,mode='',w=1500,h=1140,span=480,center=(-12,0,-34)):
 axis=np.array(d,float);axis/=np.linalg.norm(axis)
 right=np.cross(Z,axis) if d!=Z else np.array([0.,-1.,0.])
 right/=np.linalg.norm(right)
 mat=np.array([right,np.cross(right,axis),axis]).T*w/span
 shapes=[];colors=[]
 for name,(tri,c) in data.items():
  if mode=='open' and name in skins:continue
  offset=O
  if mode=='exploded':
   if name[:2] in ['FL','FR','RL','RR']:offset=(0,74 if name[1]=='L' else -74,-28)
   elif name in ['Head','Glass','N10','Eyes','Ears']:offset=(85,0,45)
   elif name in ['Lid','N26']:offset=(0,0,151)
   elif name in ['Skin','N11']:offset=(0,0,94)
   elif name not in ['Frame','Guard']:offset=(0,0,39)
  shapes.append((tri-center+offset)@mat+[w/2,h/2,0]);colors.append(c)
 img,z=paint(np.concatenate(shapes),np.concatenate(colors),w,h)
 bg=z< -9999
 shadow=gaussian_filter((~bg).astype('f'),12)
 for radius in (2,7,18):
  for axis in (0,1):
   for r in [-radius,radius]:
    delta=np.roll(z,r,axis)-z
    img[(delta>radius*1.6)&(delta<130)]*=.936
 img[bg]=np.array([225,228,231])-shadow[bg,None]*46
 return Image.fromarray(np.clip(img,0,255).astype('uint8'))
def save(k):
 data,one=scene(k)
 hero=view(data,w=2048,h=1600);hero.save(pic/f'{k}_hero.png')
 opened=view(data,mode='open')
 views=[view(data,d) for d in [X,Y,Z,(-1,0,0)]]+[view(one,(-.68,1,.45),w=1350,h=1190,span=272,center=(-16,35,-79)),opened,Image.blend(opened,view(data),.32),view(data,mode='exploded',span=745,center=(5,0,20))]
 for name,img in zip(['front','side','top','rear','leg','open','transparent','exploded'],views):img.save(pic/f'{k}_{name}.png')
 print(k,flush=True)
if __name__=='__main__':
 for k in 'ABC':save(k)

