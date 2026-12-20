from pathlib import Path
import json,copy,zipfile,math
from PIL import Image,ImageDraw
out=Path('v55_overlay');base=zipfile.ZipFile('inputs/CozyWoodStoves_v52_45min.jar'); pre=out/'assets/cozywoodstoves'; ns='cozywoodstoves'
F=('north','south','east','west','up','down')
def save(p,o):
 p=pre/p;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(o,separators=(',',':'))+'\n')
def box(a,b,t='iron',extra=None,uv=None):
 return {'from':list(a),'to':list(b),'faces':{**{f:{'texture':'#'+t,**({'uv':uv} if uv else {})} for f in F},**(extra or {})}}
def face(t,uv=None):return {'texture':'#'+t,**({'uv':uv} if uv else {})}
def make_model(e):
 tx={'iron':'v55_iron','top':'v55_top','trim':'v55_trim','rail':'stove_rail','inner':'stove_firebox_inner','bark':'firewood_spruce_bark','end':'firewood_spruce_end','log':'stove_logs','embers':'stove_embers','fire':'stove_fire','particle':'v55_iron','glass':'v55_glass','panel':'v55_panel','plate':'v55_plate','split':'v55_split','flat':'v55_flat','oak_bark':'firewood_oak_bark','oak_end':'firewood_oak_end','pine_bark':'firewood_pine_bark','pine_end':'firewood_pine_end'}
 return {'credit':'Cozy Wood Stoves - iron collection','render_type':'minecraft:cutout','textures':{k:ns+':block/'+v for k,v in tx.items()},'elements':e}
def png(n,im):
 p=pre/'textures/block'/('v55_'+n+'.png');p.parent.mkdir(parents=True,exist_ok=True);im.save(p)
# Pixel artwork matching the iron palette; no colored body skins.
im=Image.new('RGBA',(16,16),(49,49,59,255));d=ImageDraw.Draw(im);d.rectangle((0,0,15,15),outline=(29,29,37,255));d.rectangle((1,1,14,14),outline=(65,65,75,255));d.rectangle((3,3,12,12),outline=(26,26,34,255));d.line((4,4,11,4),fill=(59,59,68,255));d.line((4,4,4,11),fill=(59,59,68,255));d.point((10,10),fill=(38,38,47,255));png('panel',im)
im=Image.new('RGBA',(16,16),(41,41,50,255));d=ImageDraw.Draw(im);d.rectangle((0,0,15,15),outline=(61,61,72,255));d.rectangle((2,2,13,13),outline=(29,29,38,255));d.rectangle((3,3,12,12),outline=(65,65,74,255));d.rectangle((5,5,10,10),outline=(27,27,34,255));d.point((7,7),fill=(55,55,66,255));png('plate',im)
# Transparent slightly smoked pane, muted edge highlights and delicate reflection.
im=Image.new('RGBA',(16,16),(132,145,151,18));d=ImageDraw.Draw(im)
d.rectangle((0,0,15,15),outline=(125,139,145,105))
d.line((1,1,14,1),fill=(160,174,181,125));d.line((1,1,1,14),fill=(151,164,170,115))
d.line((3,5,6,2),fill=(197,208,211,148));d.line((3,7,5,5),fill=(160,176,183,82));d.line((11,13,13,11),fill=(153,172,184,100));png('glass',im)
# Restrained cast iron: cool neutral graphite, stepped casting bevels and tiny iron specks.
import random
rng=random.Random(155)
for name,c in [('iron',(44,44,49)),('trim',(37,37,42)),('flat',(48,48,53)),('top',(48,48,53))]:
 im=Image.new('RGBA',(16,16));px=im.load()
 for y in range(16):
  for x in range(16):
   v=rng.choice([-2,-1,0,0,0,1,2])
   if (x,y) in ((3,4),(12,10),(7,13)):v-=5
   if name!='flat':
    if x==0 or y==0:v+=5
    if x==15 or y==15:v-=6
   px[x,y]=tuple(max(0,min(255,a+v)) for a in c)+(255,)
 if name=='top':
  d=ImageDraw.Draw(im)
  for X,Y in [(2,2),(9,2),(2,9),(9,9)]:
   d.rectangle((X,Y,X+4,Y+4),outline=(64,64,69,255));d.rectangle((X+1,Y+1,X+3,Y+3),outline=(33,33,38,255))
 elif name=='trim':
  d=ImageDraw.Draw(im);d.line((0,1,15,1),fill=(52,52,58,255));d.line((0,14,15,14),fill=(28,28,33,255))
 png(name,im)
# Split spruce faces, restrained color grain at the game's pixel scale.
im=Image.new('RGBA',(16,16),(114,79,47,255));d=ImageDraw.Draw(im)
for y,c in [(0,(78,52,32,255)),(3,(143,101,62,255)),(5,(126,85,49,255)),(8,(88,58,33,255)),(11,(145,105,66,255)),(14,(92,60,35,255))]:d.line((0,y,15,y),fill=c)
d.line((2,6,8,7),fill=(103,68,41,255));d.line((10,1,15,2),fill=(146,103,63,255));png('split',im)

def builder(E):
 return lambda a,b,t='iron',**kw:E.append(box(a,b,t,**kw))
def feet(b,x,z,X,Z,h=2.6):
 for xx in (x,X-2):
  for zz in (z,Z-2):b((xx,0,zz),(xx+2,h,zz+2),'iron')
def perimeter(b,x,z,X,Z,y,t=.6):
 b((x,y,z),(X,y+t,z+.8),'trim');b((x,y,Z-.8),(X,y+t,Z),'trim');b((x,y,z+.8),(x+.8,y+t,Z-.8),'trim');b((X-.8,y,z+.8),(X,y+t,Z-.8),'trim')
def collar(b,y):
 # Tiny collar flush with the 8x8 vertical pipe, never a large raised cap.
 b((3.5,y,3.5),(12.5,min(15.4,y+.4),12.5),'iron')
 b((4,min(15.4,y+.4),4),(12,16,12),'iron')
def door(b,x,X,y,Y,z,op,glass=True,grate=False,reverse=False):
 if reverse:
  def mirrored(a,c,t='iron',**kw):
   b((16-c[0],a[1],a[2]),(16-a[0],c[1],c[2]),t,**kw)
  return door(mirrored,16-X,16-x,y,Y,z,op,glass,grate,False)
 # Entirely iron hardware. Actual bars are geometry, not painted.
 w=X-x;zn=z-.45
 if op:
  for yy in (y,Y-.65):b((x-.3,yy,zn-w),(x+.3,yy+.65,zn),'iron')
  for zz in (zn-w,zn-.55):b((x-.3,y,zz),(x+.3,Y,zz+.55),'iron')
  if glass:b((x-.025,y+.65,zn-w+.55),(x+.025,Y-.65,zn-.55),'glass',uv=[0,0,16,16])
  else:
   n=max(1,int(w/1.6))
   for j in range(1,n):zz=zn-w+j*w/n;b((x-.19,y+.6,zz),(x+.19,Y-.6,zz+.36),'iron')
  b((x-.65,(y+Y)/2-.55,zn-w+.25),(x-.28,(y+Y)/2+.55,zn-w+.9),'rail',uv=[0,0,3,4])
 else:
  for yy in (y,Y-.65):b((x,yy,zn),(X,yy+.65,zn+.65),'iron')
  for xx in (x,X-.6):b((xx,y,zn),(xx+.6,Y,zn+.65),'iron')
  if glass:b((x+.6,y+.65,zn+.29),(X-.6,Y-.65,zn+.31),'glass',uv=[0,0,16,16])
  else:
   n=max(1,int(w/1.6))
   for j in range(1,n):
    xx=x+j*w/n;b((xx,y+.6,zn+.1),(xx+.4,Y-.6,zn+.55),'iron')
  b((X-1.0,(y+Y)/2-.65,zn-.5),(X-.35,(y+Y)/2+.65,zn+.03),'rail',uv=[0,0,3,4])
 # visible discrete hinge knuckles
 for yy in (y+.7,Y-1.5):b((x-.35,yy,z-.25),(x+.35,yy+.75,z+.48),'trim')
def ashdraw(b,x,X,y,Y,z):
 b((x,y,z),(X,Y,z+.45),'panel',uv=[0,0,16,16])
 b(((x+X)/2-1.25,(y+Y)/2-.25,z-.35),((x+X)/2+1.25,(y+Y)/2+.27,z),'rail',uv=[0,0,5,2])
def logs(E,bounds,wood,stage):
 x,y,z,X,Y,Z=bounds;w=X-x;dep=Z-z
 b=builder(E)
 if stage:
  # Narrow strips of embers under the logs, rather than a luminous floor.
  b((x+.9,y+.025,z+1.4),(X-.9,y+.12,Z-.25),'embers',extra={'up':face('embers',[2,2,13,10])})
 # Exact user-supplied firewood-stack geometry rescaled uniformly.
 stack=json.loads(base.read('assets/cozywoodstoves/models/block/firewood_stack_5.json'))
 # Rotate the compact group 90 degrees so the end grain faces the player.
 # Every log has the original spruce/oak/pine bark, cut-end mapping and relative proportions.
 raw=stack['elements'];mn=[min(e['from'][k] for e in raw) for k in range(3)];mx=[max(e['to'][k] for e in raw) for k in range(3)]
 sx,sy,sz=[mx[k]-mn[k] for k in range(3)]
 sc=min((w-.40)/sz,(dep-.45)/sx,.58,(Y-y-.7)/sy)
 cx=(x+X)/2;cz=(z+Z)/2
 mapping={'0':'bark','1':'end','2':'oak_bark','3':'oak_end','4':'pine_bark','5':'pine_end'}
 rotate={'north':'east','east':'south','south':'west','west':'north','up':'up','down':'down'}
 for el in raw[:wood]:
  aa=el['from'];bb=el['to'];p0=(cx+(mx[2]-bb[2]-sz/2)*sc,y+.14+(aa[1]-mn[1])*sc,cz+(aa[0]-mn[0]-sx/2)*sc)
  p1=(cx+(mx[2]-aa[2]-sz/2)*sc,y+.14+(bb[1]-mn[1])*sc,cz+(bb[0]-mn[0]-sx/2)*sc)
  fs={}
  for f,vv in el['faces'].items():
   v=copy.deepcopy(vv);v['texture']='#'+mapping[v['texture'][1:]]
   if f in ('up','down'):v['rotation']=90
   fs[rotate[f]]=v
  E.append({'from':list(p0),'to':list(p1),'faces':fs})
 if stage:
  # Flames behind and between the logs, lower than the original overfilled v54.
  for u,v,ww,hh in [(.17,.14,.23,.47),(.60,.66,.30,.83),(.25,.82,.39,.66)]:
   if stage==1:hh*=.72
   a=x+w*u;c=min(X-.15,a+w*ww);zz=z+dep*v;lo=y+.25;hi=min(Y-.3,y+max(2.2,(Y-y)*hh))
   if hi<=lo or c<=a:continue
   E.append({'from':[a,lo,zz],'to':[c,hi,zz+.01],'shade':False,'faces':{'north':face('fire',[0,0,16,16]),'south':face('fire',[0,0,16,16])}})
def stove(i,op,wood=5,stage=2):
 E=[];b=builder(E)
 if i==0: # compact cabin, crafted iron rim and four short legs
  x,z,X,Z=1.6,1.8,14.4,14.2;f=3.1;Y=13.7
  feet(b,x,z,X,Z,2.4);perimeter(b,x+.5,z+.5,X-.5,Z-.5,1.35,.8)
  b((1.1,2.35,1.25),(14.9,3.35,14.75),'trim')
  for xx in (x,X-1.4):b((xx,3.25,z),(xx+1.4,13.8,Z),'iron')
  b((x+1.4,3.25,Z-1.35),(X-1.4,13.8,Z),'inner',extra={'south':face('iron')})
  b((x,13.55,z),(X,14.2,Z),'iron');b((.8,14.2,.9),(15.2,15,15.1),'top',extra={'north':face('iron'),'east':face('iron'),'west':face('iron'),'south':face('iron')})
  b((2.8,3.35,2.0),(13.2,4.0,12.9),'inner');b((2.8,12.95,2),(13.2,13.65,3),'trim')
  door(b,3.1,12.9,4.0,12.95,2.0,op);collar(b,15)
  # small cast side panel with inset detail, all iron.
  b((14.39,5.25,4.3),(14.65,11.4,11.7),'panel',extra={'east':face('panel',[0,0,16,16])})
  b((1.35,5.25,4.3),(1.61,11.4,11.7),'panel',extra={'west':face('panel',[0,0,16,16])})
  bounds=(3.1,4,3.45,12.9,12.7,12.3)
 elif i==1: # narrow tall iron stove: separate ash pan, tall framed fire door
  x,z,X,Z=3,3,13,13
  b((2.1,0,2.1),(13.9,.8,13.9),'iron');b((2.7,.8,2.7),(13.3,1.5,13.3),'trim')
  for xx in (x,X-1.3):b((xx,1.5,z),(xx+1.3,14.25,Z),'iron')
  b((4.3,1.5,11.7),(11.7,14.25,13),'inner',extra={'south':face('iron')})
  b((4.3,1.5,3),(11.7,3.8,11.7),'iron')
  ashdraw(b,4.2,11.8,1.9,3.3,2.65)
  b((2.8,3.5,2.8),(13.2,4.25,13.2),'trim');b((4.3,12.8,3),(11.7,14.2,11.7),'iron')
  door(b,4.3,11.7,4.25,12.8,3.0,op)
  b((2.5,14,2.5),(13.5,14.65,13.5),'trim');b((2.1,14.65,2.1),(13.9,15.05,13.9),'top',extra={f:face('iron') for f in F if f!='up'})
  collar(b,15.05)
  for xx in (3.0,12.8):b((xx,4.5,4.05),(xx+.2,12.5,11.9),'panel',extra={'east':face('panel',[0,0,16,16]),'west':face('panel',[0,0,16,16])})
  bounds=(4.5,4.25,4.05,11.5,12.6,11.5)
 elif i==2: # compact cooking range, low and wide with two distinct functional-looking faces
  x,z,X,Z=.8,1.3,15.2,14.7
  feet(b,1.2,1.7,14.8,14.3,2.5)
  b((.55,2.25,1.05),(15.45,3.2,14.95),'trim')
  b((.8,3.2,1.3),(2,13.9,14.7),'iron')
  b((13.9,3.2,1.3),(15.2,13.9,14.7),'iron')
  b((2,3.2,13.4),(13.9,13.9,14.7),'inner',extra={'south':face('iron')})
  b((2,3.2,1.3),(13.9,4,13.4),'inner')
  b((8.5,4,1.35),(13.9,13.9,13.4),'iron')
  ashdraw(b,8.9,13.55,4.15,7,1.05);ashdraw(b,8.9,13.55,7.3,12.6,1.05)
  b((2,12.9,1.3),(8.5,14,13.4),'iron')
  door(b,2,8.45,4.0,12.8,1.3,op)
  b((.45,13.9,.95),(15.55,14.55,15.05),'trim');b((0.3,14.55,.8),(15.7,15.12,15.2),'iron')
  b((.9,15.12,2),(6.1,15.35,8.5),'plate',uv=[0,0,16,16])
  b((10.2,15.12,8.5),(15.1,15.35,14),'plate',uv=[0,0,16,16])
  collar(b,15.35)
  bounds=(2.25,4,2.8,8.25,12.65,13.0)
 else: # potbelly, visibly sculpted stepped iron barrel and taper
  feet(b,4.1,4.1,11.9,11.9,2.2)
  b((3.55,2.05,3.55),(12.45,2.75,12.45),'trim')
  # stepped curving barrel with broad middle and narrowed shoulder, open at the front
  for x,z,X,Z,y,Y in [(3.1,3.1,12.9,12.9,2.75,4.0),(2.1,2.6,13.9,13.4,4.0,10.8),(2.6,3.1,13.4,12.9,10.8,12.5),(3.4,3.9,12.6,12.1,12.5,13.8)]:
   b((x,y,z+1.1),(x+1.5,Y,Z-1.1),'iron');b((X-1.5,y,z+1.1),(X,Y,Z-1.1),'iron')
   b((x+1.5,y,Z-1.7),(X-1.5,Y,Z),'inner',extra={'south':face('iron')})
   if y<4 or y>=10.8:b((x+1.5,y,z),(X-1.5,Y,z+1.35),'iron')
  b((4.0,3.7,3.7),(12,4.42,12.1),'inner')
  # Curved cast protrusions formed as connected square bands, no oversized chimney.
  b((1.8,4.1,4.2),(3.7,4.65,11.8),'trim');b((12.3,4.1,4.2),(14.2,4.65,11.8),'trim')
  b((1.85,10.25,4.0),(3.7,10.8,12),'trim');b((12.3,10.25,4),(14.15,10.8,12),'trim')
  b((3.4,4.42,2.55),(4.1,10.65,4.25),'iron');b((11.9,4.42,2.55),(12.6,10.65,4.25),'iron')
  door(b,4.1,11.9,4.42,10.65,2.55,op)
  b((3.05,13.8,3.05),(12.95,14.35,12.95),'trim');b((2.8,14.35,2.8),(13.2,15.1,13.2),'top',extra={f:face('iron') for f in F if f!='up'})
  collar(b,15.1)
  bounds=(4.2,4.42,4.0,11.8,10.5,11.7)
 logs(E,bounds,wood,stage);return make_model(E)
def fireplace(mask=0,glass=False,op=False,wood=5,stage=2):
 # One full cube. Bit 1: west neighbor; bit 2: east neighbor.
 E=[];b=builder(E);left=mask&1;right=mask&2
 # Full 16 x 16 x 16 envelope with a recessed hearth, flat ceiling and no pipe collar.
 b((0,0,0),(16,1.1,16),'iron');b((0,1.1,0),(16,2.2,16),'trim')
 b((0 if left else 1.5,2.2,13.8),(16 if right else 14.5,13,16),'inner',extra={'south':face('iron')})
 b((0,13,0),(16,14.2,16),'trim');b((0,14.2,0),(16,16,16),'flat',extra={'north':face('iron',[1,0,15,2]),'south':face('iron',[1,0,15,2])})
 if not left:
  b((0,2.2,0),(1.5,13,16),'iron');b((1.5,2.2,.1),(2.2,13,1.6),'trim')
 if not right:
  b((14.5,2.2,0),(16,13,16),'iron');b((13.8,2.2,.1),(14.5,13,1.6),'trim')
 # Continuous horizontal surround; thin face bevel casts shadow.
 b((0,12.25,.25),(16,13.0,1.05),'iron');b((0,2.2,.25),(16,2.75,1.15),'iron')
 xa=.28 if left else 2.15;xb=15.72 if right else 13.85
 # Raised iron grate/andirons inside, not painted in the texture.
 b((xa+.35,2.9,3.05),(xb-.35,3.35,3.65),'trim')
 b((xa+.35,2.9,10.9),(xb-.35,3.35,11.5),'trim')
 for xx in (xa+1.0,(xa+xb)/2,xb-1.35):b((xx,2.75,3.65),(xx+.45,3.0,10.9),'iron')
 # Glass variant has a full-height glass gate; no-glass has a much lower cast iron fender.
 if glass:door(b,xa,xb,2.95,12.15,1.15,op,True,reverse=bool(left and not right))
 else:door(b,xa,xb,2.95,7.25,1.15,op,False,reverse=bool(left and not right))
 logs(E,(xa+.65,3.25,4.0,xb-.65,12.0,12.7),wood,stage)
 return make_model(E)
def classic_glass(n,part,op,wood,stage):
 # Use the exact classic stove silhouette from the user's existing mod; replace only door bars,
 # its chimney collar and firelog stack. Input model isn't distributed with patch source.
 name='small_stove' if n=='small_stove_glass' else 'large_stove_'+part
 model=json.loads(base.read('assets/cozywoodstoves/models/block/'+name+('_open' if op else '_closed')+'_unlit_wood_0.json'))
 E=model['elements'];b=builder(E)
 if n=='small_stove_glass':bars=(24,25,26);bounds=(3.25,4.2,3.8,12.75,13.4,12.8);xa,xb=4.8,11.2;hinge=3
 elif part=='left':bars=(21,22,23);bounds=(3.25,4.2,3.8,15.2,13.4,12.8);xa,xb=4.8,13.2;hinge=3
 else:bars=(22,23,24);bounds=(.8,4.2,3.8,12.75,13.4,12.8);xa,xb=2.8,11.2;hinge=13
 E[:]=[e for i,e in enumerate(E) if i not in bars]
 for e in E:
  if e['from']==[5,15.2,5] and e['to']==[11,16,11]:e['from']=[4,15.2,4];e['to']=[12,16,12]
 if op:
  z0=-5.2 if n=='small_stove_glass' else -6.7
  b((hinge-.025,5.2,z0),(hinge+.025,12,.7),'glass',uv=[0,0,16,16])
 else:b((xa,5.2,2.13),(xb,12,2.17),'glass',uv=[0,0,16,16])
 logs(E,bounds,wood,stage)
 m=make_model(E);m['textures']['firebox']=ns+':block/stove_firebox_inner';m['textures']['logs']=ns+':block/stove_logs'
 return m
def split_layers(m):
 body=copy.deepcopy(m);glass=copy.deepcopy(m)
 def is_glass(e):return all(f['texture']=='#glass' for f in e['faces'].values())
 body['elements']=[x for x in body['elements'] if not is_glass(x)]
 glass['elements']=[x for x in glass['elements'] if is_glass(x)]
 # Remove thin, edge-on faces, retain the two broad pane faces.
 for e in glass['elements']:
  d=[b-a for a,b in zip(e['from'],e['to'])]
  pair=('west','east') if d[0]<d[2] else ('north','south')
  e['faces']={k:v for k,v in e['faces'].items() if k in pair}
 glass['render_type']='minecraft:translucent'
 return body,glass
ids=['cabin_stove','tall_iron_stove','cooking_stove','potbelly_stove','small_stove_glass','fireplace','fireplace_glass','wide_fireplace','wide_fireplace_glass','large_stove_glass']
titles=['Cabin Stove','Tall Iron Stove','Cooking Stove','Potbelly Stove','Small Stove (Glass)','Fireplace','Glass Fireplace','Legacy Wide Fireplace','Legacy Wide Glass Fireplace','Large Stove (Glass)']
shapes=[]
def dump_block(n):
 idx=ids.index(n);conn=n in ('fireplace','fireplace_glass');large=idx>=7;glass=n not in ('fireplace','wide_fireplace')
 keys=json.loads(base.read('assets/cozywoodstoves/blockstates/'+('large_stove' if large else 'small_stove')+'.json'))['variants']
 variants={};multi=[];overlay_models=set()
 for mask in range(4 if conn else 1):
  for part in ('left','right') if large else ('single',):
   for op in (False,True):
    for stage in range(3):
     for wood in range(6):
      if idx<4:m=stove(idx,op,wood,stage)
      elif n in ('small_stove_glass','large_stove_glass'):m=classic_glass(n,part,op,wood,stage)
      elif conn:m=fireplace(mask,glass,op,wood,stage)
      else:m=fireplace(2 if part=='left' else 1,glass,op,wood,stage)
      style=f'{n}_{part}_m{mask}_{"open" if op else "closed"}'
      modelid=f'{style}_stage{stage}_wood{wood}'
      if glass:
       body,pane=split_layers(m)
       save(Path('models/block')/(modelid+'.json'),body)
       if style not in overlay_models:save(Path('models/block')/(style+'_pane.json'),pane);overlay_models.add(style)
      else:save(Path('models/block')/(modelid+'.json'),m)
      if idx<5 and stage==0 and wood==0:
       for e in m['elements']:
        if any(f['texture']=='#glass' for f in e['faces'].values()):continue
        aa=[max(0,min(16,a)) for a in e['from']];bb=[max(0,min(16,b)) for b in e['to']]
        if all(a<b for a,b in zip(aa,bb)):shapes.append(' '.join(map(str,[idx,int(op),*aa,*bb])))
      if mask==0 and not op and stage==wood==0:
       if not large:save(Path('models/item')/(n+'.json'),{**m,'display':{'gui':{'rotation':[25,135,0],'scale':[.67,.67,.67]},'ground':{'scale':[.4,.4,.4]},'fixed':{'scale':[.6,.6,.6]}}})
       elif part=='left':itemleft=m
       else:
        mm=copy.deepcopy(itemleft);other=copy.deepcopy(m)
        for e in mm['elements']:e['from'][0]-=8;e['to'][0]-=8
        for e in other['elements']:e['from'][0]+=8;e['to'][0]+=8
        mm['elements']+=other['elements'];mm['display']={'gui':{'rotation':[25,135,0],'scale':[.42,.42,.42]},'ground':{'scale':[.32,.32,.32]},'fixed':{'scale':[.48,.48,.48]}}
        save(Path('models/item')/(n+'.json'),mm)
  for k,v in keys.items():
   props=dict(p.split('=') for p in k.split(','));part=props.get('part','single');op=props['open'];stage=0 if props['lit']=='false' else (2 if props['fire_stage']=='2' else 1)
   style=f'{n}_{part}_m{mask}_{"open" if op=="true" else "closed"}';mid=f'{style}_stage{stage}_wood{props["wood_level"]}'
   if conn:props.update(join_left=str(bool(mask&1)).lower(),join_right=str(bool(mask&2)).lower())
   apply={'model':ns+':block/'+mid,'y':v.get('y',0)}
   if glass:
    multi.append({'when':props,'apply':apply})
   else:variants[','.join(f'{a}={b}' for a,b in sorted(props.items()))]=apply
 # Only four facing rotations and two door states per pane, independent of fuel/lighting.
 if glass:
  for mask in range(4 if conn else 1):
   for part in ('left','right') if large else ('single',):
    for op in ('false','true'):
     for facing,y in [('north',0),('east',90),('south',180),('west',270)]:
      props={'facing':facing,'open':op}
      if large:props['part']=part
      if conn:props.update(join_left=str(bool(mask&1)).lower(),join_right=str(bool(mask&2)).lower())
      mid=f'{n}_{part}_m{mask}_{"open" if op=="true" else "closed"}_pane'
      multi.append({'when':props,'apply':{'model':ns+':block/'+mid,'y':y}})
  save(Path('blockstates')/(n+'.json'),{'multipart':multi})
 else:save(Path('blockstates')/(n+'.json'),{'variants':variants})
for n in ids:dump_block(n)
shapes=[]
for i,bb in enumerate([(1,0,1,15,15.2,15),(2.1,0,2.1,13.9,15.05,13.9),(.3,0,.8,15.7,15.35,15.2),(1.8,0,2.5,14.2,15.1,13.5),(1,0,1,15,15.2,15)]):
 for op in range(2):
  for b in (bb,(4,15,4,12,16,12)):shapes.append(' '.join(map(str,[i,op,*b])))
Path('v55_shapes.tsv').write_text('\n'.join(shapes)+'\n')
def data_save(path,o):
 p=out/'data/cozywoodstoves'/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(o,separators=(',',':'))+'\n')
for i,n in enumerate(ids):
 data_save('loot_tables/blocks/'+n+'.json',{'type':'minecraft:block','pools':[{'rolls':1,'conditions':[{'condition':'minecraft:survives_explosion'}],'entries':[{'type':'minecraft:item','name':ns+':'+n}]}]})
 # Legacy wide types remain loadable, but are replaced in creative/crafting by modular fireplaces.
 if n in ('wide_fireplace','wide_fireplace_glass'):continue
 if n in ('small_stove_glass','large_stove_glass','fireplace_glass'):
  original=n.removesuffix('_glass')
  data_save('recipes/'+n+'.json',{'type':'minecraft:crafting_shapeless','ingredients':[{'item':ns+':'+original},{'item':'minecraft:glass_pane'}],'result':{'item':ns+':'+n}})
 else:
  recipe_patterns={'cabin_stove':['III',' F ','I I'],'cooking_stove':['IPI','IFI','III'],'fireplace':['III','BFB','BBB'],'potbelly_stove':[' I ','IFI',' I '],'tall_iron_stove':[' I ','IFI','IBI']}
  ingredients={'I':'minecraft:iron_ingot','F':'minecraft:furnace','P':'minecraft:heavy_weighted_pressure_plate','B':'minecraft:bricks' if n=='fireplace' else 'minecraft:iron_bars'}
  pattern=recipe_patterns[n];data_save('recipes/'+n+'.json',{'type':'minecraft:crafting_shaped','pattern':pattern,'key':{k:{'item':ingredients[k]} for k in set(''.join(pattern)) if k!=' '},'result':{'item':ns+':'+n}})
 # All new types receive matching heating integration.
 data_save('cold_sweat/block_temp/'+n+'.json',{'block':{'blocks':[ns+':'+n],'state':{'lit':True}},'temperature':0.4,'range':6.0,'max_effect':1.2,'fade':True,'units':'MC','required_mods':[ns]})
(out/'lang_additions.json').write_text(json.dumps({f'block.{ns}.{n}':v for n,v in zip(ids,titles)},indent=2))
print('Generated',len(list(pre.rglob('*.json'))),'model assets,',len(shapes),'shape elements')
