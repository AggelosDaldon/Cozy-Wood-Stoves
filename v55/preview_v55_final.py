import json,zipfile,io,math
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
z=zipfile.ZipFile('inputs/CozyWoodStoves_v52_45min.jar')
root=Path('v55_overlay/assets/cozywoodstoves');W=360;H=330;cam=np.array([.56,.39,-.91]);cam=cam/np.linalg.norm(cam);right=np.cross(cam,[0,1,0]);right=right/np.linalg.norm(right);up=np.cross(right,cam);up=up/np.linalg.norm(up)
cache={}
def gettex(path):
 if path not in cache:
  ns,p=path.split(':');name='textures/'+p+'.png';file=root/name
  im=Image.open(file if file.exists() else io.BytesIO(z.read('assets/'+ns+'/'+name))).convert('RGBA');im=im.crop((0,0,im.width,im.width));cache[path]=np.array(im)
 return cache[path]
def read(n):
 m=json.loads((root/'models/block'/f'{n}.json').read_text())
 pane=root/'models/block'/(n.split('_stage')[0]+'_pane.json')
 if pane.exists():
  pp=json.loads(pane.read_text());m['elements']+=pp['elements']
 return m
def render(models,w=W,h=H,s=12,center=8):
 buf=np.full((h,w),-1e9);out=np.full((h,w,3),[57,57,58],dtype=np.uint8)
 def raster(verts,uv,tex,shade,trans=False):
  p=np.array(verts)-np.array([center,7.5,7]);xy=np.stack((w/2+(p@right)*s,h/2-(p@up)*s),axis=1);depth=p@cam
  for ia,ib,ic in ((0,1,2),(0,2,3)):
   v=xy[[ia,ib,ic]];d=depth[[ia,ib,ic]];u=np.array(uv)[[ia,ib,ic]];mn=np.maximum(np.floor(v.min(axis=0)).astype(int),[0,0]);mx=np.minimum(np.ceil(v.max(axis=0)).astype(int),[w-1,h-1])
   if np.any(mx<mn):continue
   y,x=np.mgrid[mn[1]:mx[1]+1,mn[0]:mx[0]+1];p1=v[1]-v[0];p2=v[2]-v[0];den=p1[0]*p2[1]-p1[1]*p2[0]
   if abs(den)<1e-8:continue
   dx=x-v[0,0]+.5;dy=y-v[0,1]+.5;b=(dx*p2[1]-dy*p2[0])/den;c=(p1[0]*dy-p1[1]*dx)/den;a=1-b-c;mask=(a>=0)&(b>=0)&(c>=0); zz=a*d[0]+b*d[1]+c*d[2];tx=np.clip(((a*u[0,0]+b*u[1,0]+c*u[2,0])*tex.shape[1]/16).astype(int),0,tex.shape[1]-1);ty=np.clip(((a*u[0,1]+b*u[1,1]+c*u[2,1])*tex.shape[0]/16).astype(int),0,tex.shape[0]-1);rgb=tex[ty,tx];sub=buf[y,x];mask&=(zz>sub+1e-5)&(rgb[:,:,3]>(0 if trans else 100))
   if trans:
    a=rgb[:,:,3][mask][:,None]/255.0
    out[y[mask],x[mask]]=np.clip(out[y[mask],x[mask]]*(1-a)+rgb[:,:,:3][mask]*shade*a,0,255).astype(np.uint8)
   else:
    buf[y[mask],x[mask]]=zz[mask];out[y[mask],x[mask]]=np.clip(rgb[:,:,:3][mask]*shade,0,255).astype(np.uint8)
 for m,shift in models:
  for e in sorted(m['elements'],key=lambda ee:all(f['texture']=='#glass' for f in ee['faces'].values())):
   x,y,q=e['from'];X,Y,Q=e['to'];fs={'north':([(x,Y,q),(X,Y,q),(X,y,q),(x,y,q)],(0,0,-1),[x,16-Y,X,16-y]),'south':([(X,Y,Q),(x,Y,Q),(x,y,Q),(X,y,Q)],(0,0,1),[16-X,16-Y,16-x,16-y]),'east':([(X,Y,q),(X,Y,Q),(X,y,Q),(X,y,q)],(1,0,0),[q,16-Y,Q,16-y]),'west':([(x,Y,Q),(x,Y,q),(x,y,q),(x,y,Q)],(-1,0,0),[16-Q,16-Y,16-q,16-y]),'up':([(x,Y,Q),(X,Y,Q),(X,Y,q),(x,Y,q)],(0,1,0),[x,q,X,Q]),'down':([(x,y,q),(X,y,q),(X,y,Q),(x,y,Q)],(0,-1,0),[x,q,X,Q])}
   for f,v in e['faces'].items():
    verts,norm,uv=fs[f]
    if np.dot(cam,norm)<=0:continue
    u,vv,U,V=v.get('uv',uv);t=gettex(m['textures'][v['texture'][1:]]);shade={'north':1.32,'south':1.18,'east':1.04,'west':1.04,'up':1.48,'down':.73}[f] if e.get('shade',True) else .85
    raster([(a+shift,b,c) for a,b,c in verts],[(u,vv),(U,vv),(U,V),(u,V)],t,shade,v['texture']=='#glass')
 return Image.fromarray(out)
fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';big=ImageFont.truetype(fontpath,25);med=ImageFont.truetype(fontpath,19);small=ImageFont.truetype(fontpath,15)
canvas=Image.new('RGB',(1440,1390),(38,38,38));d=ImageDraw.Draw(canvas)
d.text((20,13),'COZY WOOD STOVES v55  |  Cast iron & glass',font=big,fill=(235,235,237))
for i,(n,title) in enumerate([('cabin_stove','Cabin'),('tall_iron_stove','Tall'),('cooking_stove','Cooking'),('potbelly_stove','Potbelly')]):
 for j,op in enumerate(('closed','open')):
  x=i*360;y=55+j*282;m=read(f'{n}_single_m0_{op}_stage2_wood5');canvas.paste(render([(m,0)],360,254,10.1),(x,y));d.text((x+15,y+257),title+' / '+op,font=med,fill=(220,221,223))
d.text((20,625),'Classic glass variations',font=big,fill=(234,235,237))
for j,op in enumerate(('closed','open')):
 x=j*720;y=658
 canvas.paste(render([(read(f'small_stove_glass_single_m0_{op}_stage2_wood5'),0)],245,280,8.6),(x,y))
 ms=[(read(f'large_stove_glass_{part}_m0_{op}_stage2_wood5'),i*16) for i,part in enumerate(('left','right'))]
 canvas.paste(render(ms,475,280,9.3,16),(x+245,y))
 d.text((x+12,y+280),'Small glass / '+op,font=small,fill=(220,221,223));d.text((x+263,y+280),'Large glass / '+op,font=small,fill=(220,221,223))
d.text((20,973),'Modular fireplaces: two matching blocks, opposing outward hinges',font=big,fill=(234,235,237))
for i,(n,title) in enumerate([('fireplace','Iron fender'),('fireplace_glass','Glass door')]):
 x=720*i;y=1010
 for j,op in enumerate(('closed','open')):
  ms=[(read(f'{n}_single_m{ma}_{op}_stage2_wood5'),k*16) for k,ma in enumerate((2,1))]
  canvas.paste(render(ms,360,330,8.1,16),(x+j*360,y))
  d.text((x+j*360+12,y+331),title+' / '+op,font=small,fill=(220,221,223))
canvas.save('/mnt/data/CozyWoodStoves_v55_Preview.png')
