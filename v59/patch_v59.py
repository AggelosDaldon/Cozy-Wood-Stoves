"""Cozy Wood Stoves v59; exact v58 input required. Assets use the previous original art."""
import sys,io,zipfile,json,hashlib,copy,math,random
from pathlib import Path
from PIL import Image,ImageDraw
from patch_v58 import (parse,tag,woodbounds,coalbounds,PATTERNS,png,display,NS)
from patch_v57 import box,log_element,A,BLOCK,ITEM,TEX,F,enc
BASE='41c43fcde92e6e3b721906ed9cd5b6ee0ba7a3752dce33225e90ecc7b85c9071'
DATA='data/cozywoodstoves/'
def flame_sheet(z,dim=False):
 src=Image.open(io.BytesIO(z.read(TEX+'stove_fire.png'))).convert('RGBA')
 out=Image.new('RGBA',(32,32*16))
 for f in range(16):
  im=Image.new('RGBA',(32,32))
  # Seven narrow overlapping tongues of fire. Their bases overlap through the middle.
  for i,(x,w,h) in enumerate([(-2,10,19),(2,9,28),(7,10,22),(11,11,31),(16,11,25),(22,9,30),(26,8,19)]):
   frame=(f+i*3)%16;hh=max(10,h+round(2*math.sin(2*math.pi*(f/16+i*.17))))
   sprite=src.crop((0,frame*16,16,frame*16+16)).resize((w,hh),Image.Resampling.NEAREST)
   if dim:
    px=sprite.load()
    for yy in range(hh):
     for xx in range(w):
      r,g,b,a=px[xx,yy];px[xx,yy]=(int(r*.91),int(g*.70),int(b*.50),a)
   im.alpha_composite(sprite,(x,32-hh))
  # Only the middle base is bridged; preserve dark spaces and irregular outer edges.
  for x in range(3,29):
   if im.getpixel((x,31))[3]<100:im.putpixel((x,31),(245,111 if dim else 167,24,255))
  out.paste(im,(0,f*32))
 return png(out)
def double(n,p,m):
 return 'large_stove' in n or ('fireplace' in n and (p!='single' or m!=0))
def large_fire(m,n,p,mask,stage,wood,v):
 m['elements']=[e for e in m['elements'] if not any(t.startswith('#v57_') or t=='#fire' for t in tag(e))]
 x,y,z,X,Y,Z,cx=woodbounds(n,p,mask);cz=(z+Z)/2
 if 'large_stove' in n:cx=10.4 if p=='left' else 5.6
 elif p=='left' or mask==2:cx=(x+X)/2+.7
 elif p=='right' or mask==1:cx=(x+X)/2-.7
 else:cx=(x+X)/2
 L=min(10.55,(X-x)*.91,(Z-z)*.96)
 L*=1-(.062*(5-wood) if stage else 0);t=L/3.814
 # Cross-stacked mini-firelogs, larger than v58 but constrained to the fire chamber.
 for i,(dx,dy,dz,axis,ang) in enumerate(PATTERNS[v][:wood]):
  length=L*(1,.94,.97,.88,.92)[i];theta=math.radians(ang)
  a=(t if axis=='z' else length)/2;b=(length if axis=='z' else t)/2
  rx=abs(a*math.cos(theta))+abs(b*math.sin(theta));rz=abs(a*math.sin(theta))+abs(b*math.cos(theta))
  xx=max(x+rx+.025,min(X-rx-.025,cx+dx*t));zz=max(z+rz+.025,min(Z-rz-.025,cz+dz*t))
  char=0 if not stage else min(5,max(1,6-wood+(1 if i==0 and wood<5 else 0)))
  m['elements'].append(log_element(m,xx,y+.14+dy*t,zz,length,t,axis,ang,('spruce','oak','pine')[(i+v)%3],char))
 if not (stage and wood):return m
 # A SINGLE shared animation: each chamber half maps to one half of the same
 # sprite. Join exactly at the block edge, including the base of its flame.
 x0,_,z0,x1,z1=coalbounds(n,p,mask)
 seam=mask if p=='single' else 2 if p=='left' else 1
 lo=x0+.16 if x0>0 else 0;hi=x1-.16 if x1<16 else 16
 h=min(Y-y-.19,(6.8+wood*.47) if stage==2 else (4.1+wood*.46))
 strength='bright' if stage==2 else 'dim'
 m['textures']['v59_wide_fire']=NS+'block/v59_wide_fire_'+strength
 n_uv=[8,0,16,16] if seam==2 else [0,0,8,16] if seam==1 else [0,0,16,16]
 s_uv=[0,0,8,16] if seam==2 else [8,0,16,16] if seam==1 else [0,0,16,16]
 # A continuous main flame across front of the logs with a lower, matching rear layer.
 for zz,hh in [(cz-1.6,h),(min(z1-.3,cz+2.55),h*.72)]:
  e=box((lo,y+.17,zz),(hi,y+.17+hh,zz+.012),'v59_wide_fire',('north','south'))
  e['faces']['north']['uv']=n_uv;e['faces']['south']['uv']=s_uv;e['shade']=False;m['elements'].append(e)
 # Two narrow orthogonal flickers add volume without dividing the main silhouette.
 for xx in (lo+(hi-lo)*.36,lo+(hi-lo)*.70):
  e=box((xx,y+.18,cz-2.9),(xx+.012,y+.18+h*.76,cz+3.0),'fire',('east','west'),[0,0,16,16]);e['shade']=False;m['elements'].append(e)
 return m
PALETTE={'particle':NS+'block/v55_iron','iron':NS+'block/v55_iron','trim':NS+'block/v55_trim','top':NS+'block/v55_top','flat':NS+'block/v55_flat','dark':NS+'block/v59_vent_dark'}
def model(es):return {'textures':dict(PALETTE),'elements':es}
def b(a,c,t='iron',faces=None):return box(a,c,t,faces)
def oct_pipe(y0,y1,r=4,tex='iron'):
 # Three rectilinear facets give a beveled cast-iron silhouette, no busy stripes.
 k=r*.67;es=[];inside=2.65
 # Open bore through the full length; outside corners are stepped to read as cast iron.
 for x,z,X,Z in [(8-k,8-r,8+k,8-r+.95),(8-r,8-r+.95,8+r,8-inside),(8-r,8-inside,8-inside,8+inside),(8+inside,8-inside,8+r,8+inside),(8-r,8+inside,8+r,8+r-.95),(8-k,8+r-.95,8+k,8+r)]:
  if X>x and Z>z:es.append(b((x,y0,z),(X,y1,Z),tex))
 return es
def turn(es,axis):
 # Remap solid geometry + faces for straight horizontal segments.
 mapping={'x':([1,0,2],{'north':'north','south':'south','east':'up','west':'down','up':'east','down':'west'}),'z':([0,2,1],{'north':'down','south':'up','west':'west','east':'east','up':'south','down':'north'})}
 if axis=='y':return copy.deepcopy(es)
 inds,faces=mapping[axis];out=[]
 for e in copy.deepcopy(es):
  e['from']=[e['from'][i] for i in inds];e['to']=[e['to'][i] for i in inds];e['faces']={faces[f]:v for f,v in e['faces'].items()};out.append(e)
 return out
def rot_y(es,turns):
 out=copy.deepcopy(es)
 for e in out:
  for _ in range(turns):
   x,y,z=e['from'];X,Y,Z=e['to'];e['from']=[16-Z,y,x];e['to']=[16-z,Y,X];e['faces']={{'north':'east','east':'south','south':'west','west':'north','up':'up','down':'down'}[f]:v for f,v in e['faces'].items()}
 return out
def install_model(ch,n,es,item=False):
 m=model(es);ch[BLOCK+n+'.json']=enc(m)
 if item:m['display']=display(.81);ch[ITEM+item+'.json']=enc(m)
def pipe_assets(ch):
 straight=oct_pipe(.82,1.05)+oct_pipe(1.35,15.18)+oct_pipe(0,.82,4.35,'trim')+oct_pipe(15.18,16,4.35,'trim')+oct_pipe(1.05,1.35,4.09,'flat')
 for axis in 'xyz':install_model(ch,'chimney_pipe_'+axis,turn(straight,axis),'chimney_pipe' if axis=='y' else False)
 for up in (True,False):
  # North port is true north; vertical port is determined by elbow_up.
  y0,y1=(8,16) if up else (0,8)
  vertical=oct_pipe(y0 if up else .88,15.12 if up else y1)+oct_pipe(15.12 if up else 0,16 if up else .88,4.35,'trim')
  horiz=turn(oct_pipe(.88,8)+oct_pipe(0,.88,4.35,'trim'),'z')
  # squared-off casting around the corner, subtly highlighted seam plate
  body=[b((4,4,4),(12,12,12)),b((4.0,4.6,4.85),(4.18,11.4,11.15),'flat'),b((11.82,4.6,4.85),(12,11.4,11.15),'flat')]
  install_model(ch,'chimney_elbow_'+('up' if up else 'down'),vertical+horiz+body,'chimney_elbow' if up else False)
 variants={}
 for face,rot in [('north',0),('east',90),('south',180),('west',270)]:
  for k in ('true','false'):variants['elbow_up='+k+',facing='+face]={'model':NS+'block/chimney_elbow_'+('up' if k=='true' else 'down'),**({'y':rot} if rot else {})}
 ch[A+'blockstates/chimney_elbow.json']=enc({'variants':variants})
 for top in (False,True):
  n='chimney_top' if top else 'roof_chimney'
  # Outlet: compact iron vent; Top: taller raised weather hood with a visible gap.
  if top:
   core=oct_pipe(0,7.3)+oct_pipe(0,1.0,4.35,'trim')+[b((3.1,7.3,3.1),(12.9,8.35,12.9),'trim'),b((5.2,8.35,5.2),(10.8,8.7,10.8),'dark')]
   for x in (4,11):
    for z in (4,11):core.append(b((x,8.35,z),(x+1,13.2,z+1),'iron'))
   core += [b((2.2,13,2.2),(13.8,14,13.8),'trim'),b((3.1,14,3.1),(12.9,14.8,12.9),'iron'),b((4.4,14.8,4.4),(11.6,15.4,11.6),'flat')]
  else:
   core=oct_pipe(0,6.6)+oct_pipe(0,1.0,4.35,'trim')+[b((3.3,6.6,3.3),(12.7,7.6,12.7),'trim'),b((5.0,7.6,5),(11,8,11),'dark')]
   for x in (4,11):
    for z in (4,11):core.append(b((x,7.6,z),(x+1,11.8,z+1),'iron'))
   core += [b((2.8,11.7,2.8),(13.2,12.8,13.2),'trim'),b((3.6,12.8,3.6),(12.4,13.55,12.4),'flat')]
  states={}
  for face,rot in [('bottom',0),('north',0),('east',1),('south',2),('west',3)]:
   ext=[] if face=='bottom' else rot_y([*turn(oct_pipe(.85,5.0)+oct_pipe(0,.85,4.35,'trim'),'z')],rot)
   install_model(ch,n+'_'+face,core+ext,n if face=='bottom' else False)
   states['connection='+face]={'model':NS+'block/'+n+'_'+face}
  ch[A+'blockstates/'+n+'.json']=enc({'variants':states})
def recipe(items,out):
 return {'type':'minecraft:crafting_shapeless','category':'misc','ingredients':[{'item':i} for i in items],'result':{'item':NS+out},'show_notification':True}
def loot(n):
 return {'type':'minecraft:block','pools':[{'rolls':1.0,'conditions':[{'condition':'minecraft:survives_explosion'}],'entries':[{'type':'minecraft:item','name':NS+n}]}]}
def disguise(ch,z,palette):
 lang=json.loads(z.read(A+'lang/en_us.json'));lang['block.cozywoodstoves.chimney_top']='Chimney Top'
 lang['block.cozywoodstoves.roof_chimney']='Chimney Outlet'
 ch[DATA+'recipes/chimney_top.json']=enc(recipe([NS+'roof_chimney','minecraft:iron_ingot'], 'chimney_top'))
 ch[DATA+'loot_tables/blocks/chimney_top.json']=enc(loot('chimney_top'))
 im=Image.new('RGBA',(8,8),(0,0,0,0));d=ImageDraw.Draw(im);d.rectangle((0,0,7,7),fill=(34,33,34,255));d.rectangle((1,1,6,6),fill=(79,79,80,255));d.rectangle((2,2,5,5),fill=(29,29,30,255));d.line((1,1,6,1),fill=(118,118,116,255));ch[TEX+'v59_pipe_marker.png']=png(im)
 tagfile='data/minecraft/tags/blocks/mineable/pickaxe.json';tag=json.loads(z.read(tagfile));tag['values'].append(NS+'chimney_top')
 for line in Path(palette).read_text().splitlines():
  mat,side,top,bottom=line.split();n='disguised_pipe_'+mat;lang['block.cozywoodstoves.'+n]='Disguised Pipe ('+mat.replace('_',' ').title()+')';tag['values'].append(NS+n)
  ch[DATA+'recipes/'+n+'.json']=enc(recipe([NS+'chimney_pipe','minecraft:'+mat],n));ch[DATA+'loot_tables/blocks/'+n+'.json']=enc(loot(n))
  states={}
  for ax in ('x','y','z'):
   # Preserve the normal appearance/orientation of the vanilla material.
   # Ends of directional blocks follow the installed pipe's axis.
   ends={'x':('west','east'),'y':('down','up'),'z':('north','south')}[ax]
   tex={'particle':'minecraft:block/'+side,'side':'minecraft:block/'+side,'top':'minecraft:block/'+top,'bottom':'minecraft:block/'+bottom,'marker':NS+'block/v59_pipe_marker'}
   cube=box((0,0,0),(16,16,16),'side',uv=[0,0,16,16])
   # Block families such as sandstone keep their normal top/bottom regardless of pipe axis.
   log=mat.endswith(('_log','_stem','bamboo_block')) or mat in ('basalt','deepslate')
   tf=ends if log else ('down','up')
   for k in F:
    face=cube['faces'][k];face['cullface']=k
    if k==tf[0]:face['texture']='#bottom'
    if k==tf[1]:face['texture']='#top'
    if log and ax!='y' and k not in ends and k in ('north','south','east','west'):face['rotation']=90
   es=[cube]
   for k in ends:
    f={'north':((7.05,7.05,-.008),(8.95,8.95,0)),'south':((7.05,7.05,16),(8.95,8.95,16.008)),'east':((16,7.05,7.05),(16.008,8.95,8.95)),'west':((-.008,7.05,7.05),(0,8.95,8.95)),'up':((7.05,16,7.05),(8.95,16.008,8.95)),'down':((7.05,-.008,7.05),(8.95,0,8.95))}[k]
    e=box(*f,'marker',(k,),[0,0,16,16]);e['faces'][k]['cullface']=k;es.append(e)
   m={'textures':tex,'elements':es}
   ch[BLOCK+n+'_'+ax+'.json']=enc(m)
   if ax=='y':
    m['display']=display(.69);ch[ITEM+n+'.json']=enc(m)
   states['axis='+ax]={'model':NS+'block/'+n+'_'+ax}
  ch[A+'blockstates/'+n+'.json']=enc({'variants':states})
 ch[tagfile]=enc(tag);ch[A+'lang/en_us.json']=enc(lang)
def axe(z,ch):
 im=Image.new('RGBA',(16,16));r=random.Random(599)
 for y in range(16):
  for x in range(16):
   v=r.randint(-6,6)+(8 if y%4==0 else 0);im.putpixel((x,y),(max(0,135+v),max(0,72+v),max(0,37+v),255))
 ch[TEX+'v59_hatchet_wrap.png']=png(im)
 # Original hatchet silhouette: wider flared steel blade, dark poll, amber ferrule,
 # tapered wooden grip. Cutting edge rests partially in the stump.
 pivot=[8.15,12.85,8.0]
 def a(lo,hi,t):
  e=box(lo,hi,'hatchet_'+t,uv=[0,0,16,16]);e['rotation']={'origin':pivot,'axis':'z','angle':22.5};return e
 parts=[
  a((8.03,12.3,7.58),(8.87,19.65,8.42),'handle'),
  a((7.94,19.3,7.52),(8.96,20.36,8.48),'grip'),
  a((8.0,20.36,7.58),(8.89,20.68,8.42),'handle'),
  a((7.83,13.25,7.44),(9.05,14.47,8.56),'wrap'),
  a((7.37,11.93,7.30),(9.33,13.62,8.70),'head'),
  a((6.19,11.63,7.42),(7.37,13.96,8.58),'head'),
  a((5.45,11.28,7.48),(6.19,14.28,8.52),'head'),
  a((4.91,11.14,7.57),(5.45,14.43,8.43),'edge'),
  a((4.57,11.07,7.7),(4.91,14.52,8.30),'edge'),
  a((9.33,12.04,7.43),(9.76,13.51,8.57),'head')]
 for name in z.namelist():
  if name.startswith(BLOCK+'stump_combined_') and name.endswith('_axe.json'):
   m=json.loads(z.read(name));m['elements']=[e for e in m['elements'] if not any(t.startswith('#hatchet_') for t in tag(e))];m['textures']['hatchet_wrap']=NS+'block/v59_hatchet_wrap';m['elements']+=copy.deepcopy(parts);ch[name]=enc(m)
def main(src,dest,classes,palette):
 assert hashlib.sha256(Path(src).read_bytes()).hexdigest()==BASE
 with zipfile.ZipFile(src) as z:
  ch={};count=0;names=set(z.namelist())
  for k in ('bright','dim'):
   ch[TEX+'v59_wide_fire_'+k+'.png']=flame_sheet(z,k=='dim');ch[TEX+'v59_wide_fire_'+k+'.png.mcmeta']=enc({'animation':{'frametime':2,'interpolate':False}})
  for f in names:
   if not f.startswith(BLOCK) or not f.endswith('.json'):continue
   p=parse(Path(f).stem)
   if not p:continue
   n,part,mask,op,stage,wood,v=p
   if double(n,part,mask):
    q=json.loads(z.read(f));ch[f]=enc(large_fire(q,n,part,mask,stage,wood,v));count+=1
  dark=Image.open(io.BytesIO(z.read(TEX+'v55_flat.png'))).convert('RGBA');dark=dark.point(lambda x:int(x*.48) if x<255 else 255);ch[TEX+'v59_vent_dark.png']=png(dark);pipe_assets(ch);disguise(ch,z,palette);axe(z,ch)
  for f in Path(classes).rglob('*.class'):ch[f.relative_to(classes).as_posix()]=f.read_bytes()
  meta='META-INF/mods.toml';ch[meta]=z.read(meta).replace(b'version = "1.0.58"',b'version = "1.0.59"',1);assert ch[meta]!=z.read(meta)
  with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=7) as new:
   for info in z.infolist():new.writestr(info,ch.get(info.filename,z.read(info.filename)))
   for n,value in ch.items():
    if n not in names:new.writestr(n,value)
 with zipfile.ZipFile(dest) as z:
  assert z.testzip() is None;names=set(z.namelist());assert len(names)==len(z.namelist())
  for n in ch:
   if not n.endswith('.json'):continue
   q=json.loads(z.read(n))
   if n.startswith((BLOCK,ITEM)):
    for e in q.get('elements',[]):
     assert all(-16<=a<=b<=32 for a,b in zip(e['from'],e['to'])),(n,e)
     for f in e['faces'].values():assert f['texture'][1:] in q['textures'],(n,f)
    for t in q.get('textures',{}).values():
     if t.startswith(NS):assert A+'textures/'+t.split(':')[1]+'.png' in names,(n,t)
   if n.startswith(A+'blockstates/'):
    for v in q.get('variants',{}).values():
     for m in v if isinstance(v,list) else [v]:
      if m['model'].startswith(NS):assert A+'models/'+m['model'].split(':')[1]+'.json' in names,(n,m)
 print('Verified',count,'large/connected fire models;',len(ch),'changed/new assets/classes;',len(Path(palette).read_text().splitlines()),'disguised pipe materials.')
if __name__=='__main__':main(*sys.argv[1:])
