from pathlib import Path
from PIL import Image,ImageDraw
import json,copy,zipfile,random,math
base=zipfile.ZipFile('inputs/CozyWoodStoves_v52_45min.jar')
out=Path('v54_overlay');ns='cozywoodstoves';pre=f'assets/{ns}/';data=f'data/{ns}/'
names=['cabin_stove','tall_iron_stove','cooking_stove','potbelly_stove','fireplace','wide_fireplace','wide_fireplace_glass']
titles=['Cabin Stove','Tall Iron Stove','Cooking Stove','Potbelly Stove','Fireplace Insert','Wide Fireplace','Wide Glass Fireplace']
def put(p,o):
 p=out/p;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(o,separators=(',',':'))+'\n')
def img(n,im):
 p=out/pre/'textures/block'/('v54_'+n+'.png');p.parent.mkdir(parents=True,exist_ok=True);im.save(p)
def clamp(x):return max(0,min(255,int(x)))
def texture(n,basecolor,seed,kind):
 rng=random.Random(seed);im=Image.new('RGBA',(16,16));px=im.load()
 for y in range(16):
  for x in range(16):
   v=rng.choice([-4,-3,-1,0,0,1,2,3]);v+=3 if y<2 else -3 if y>13 else 0
   if kind=='cast':v+=2 if x in (2,13) else 0
   if kind=='panel':v+=(9 if x==1 or y==1 else -9 if x==14 or y==14 else 0)
   if kind=='burner':v+=(-13 if 4<math.hypot(x-7.5,y-7.5)<6 else 3 if math.hypot(x-7.5,y-7.5)<4 else 0)
   px[x,y]=tuple(clamp(c+v) for c in basecolor)+(255,)
 if kind=='panel':
  for x,y in [(2,2),(13,2),(2,13),(13,13)]:px[x,y]=tuple(clamp(c+26) for c in basecolor)+(255,)
 img(n,im)
pal=[(65,62,54),(53,61,63),(71,60,48),(54,53,49),(67,59,52),(73,66,59),(58,62,61)]
for i,n in enumerate(names):
 c=pal[i];texture(n+'_body',c,15+i,'cast');texture(n+'_panel',tuple(a+5 for a in c),70+i,'panel');texture(n+'_top',tuple(a+12 for a in c),20+i,'cast')
for n,c,k in [('rim',(39,38,35),'cast'),('handle',(133,106,65),'panel'),('inner',(42,32,28),'cast'),('hearth',(85,73,60),'cast'),('burner',(47,45,41),'burner'),('collar',(61,61,59),'cast')]:texture(n,c,43,k)
# Split firewood with longitudinal bark strips and hand-drawn cut grain.
rng=random.Random(82)
for n in ('bark','split','end'):
 im=Image.new('RGBA',(16,16));px=im.load()
 for y in range(16):
  for x in range(16):
   if n=='bark':
    c=[(76,45,25),(94,57,32),(112,69,39),(137,85,50)][(x*5//7+x//3+y//6)%4];v=rng.randint(-8,8)
   elif n=='split':
    c=(171,119,70);v=rng.randint(-7,8)+(12 if (y+x//5)%5==0 else -5)
   else:
    rad=math.hypot((x-7.5)*.8,y-7.5);c=(182,132,79) if rad<7 else (87,50,27);v=(-20 if int(rad*1.35)%3==0 else 8)+rng.randint(-5,5)
    if (x==8 and y>=8) or (y==6 and x<5):v-=35
   px[x,y]=tuple(clamp(a+v) for a in c)+(255,)
 img(n,im)
im=Image.new('RGBA',(16,16),(0,0,0,0));d=ImageDraw.Draw(im);d.line((1,1,14,1),fill=(156,176,171,255));d.line((1,1,1,14),fill=(95,125,124,255));d.line((3,4,5,2),fill=(169,187,180,255));d.line((11,13,13,11),fill=(117,155,150,255));img('glass',im)
im=Image.new('RGBA',(16,16),(0,0,0,255));p=im.load()
for y in range(16):
 for x in range(16):
  r=rng.random();p[x,y]=((189,64,18,255) if r>.83 else (105,40,19,255) if r>.6 else (45,29,24,255))
img('embers',im)
# New animated pixel flame, with irregular flame tongues and transparent background.
im=Image.new('RGBA',(16,16*8),(0,0,0,0));p=im.load()
for f in range(8):
 for x in range(16):
  h=4+int(9*max(0,math.sin((x+f*.42)*.74)) + 3*max(0,math.cos((x-f*.33)*1.1)))
  for y in range(max(1,16-h),16):
   t=(16-y)/(h+0.01)
   if t>.7 and (x+f+y)%7==0:continue
   p[x,y+16*f]=(240,72,15,255) if t>.7 else (251,128,24,255) if t>.38 else (255,199,66,255) if t>.13 else (255,231,124,255)
img('flame',im);put(pre+'textures/block/v54_flame.png.mcmeta',{'animation':{'frametime':2,'interpolate':False}})
F=['north','south','east','west','up','down']
def face(t,uv=None):return {'texture':'#'+t,**({'uv':uv} if uv else {})}
def box(a,b,t='body',extra=None,full=False):
 return {'from':list(a),'to':list(b),'faces':{**{f:face(t,[0,0,16,16] if full else None) for f in F},**(extra or {})}}
def model(n,els):
 tex={k:f'{ns}:block/v54_{v}' for k,v in {'body':n+'_body','panel':n+'_panel','top':n+'_top','particle':n+'_body','rim':'rim','handle':'handle','inner':'inner','hearth':'hearth','burner':'burner','collar':'collar','bark':'bark','split':'split','end':'end','glass':'glass','embers':'embers','flame':'flame'}.items()}
 return {'credit':'Original Cozy Wood Stoves v54 models','render_type':'minecraft:cutout','textures':tex,'elements':els}
# bounds, floor, ceiling, outer silhouette all strictly within one block; collar centered against pipe.
# Cooking range includes a dedicated cook plate; potbelly has a segmented swollen body.
designs=[(2,2.4,2,14,12.4,14),(3,1.3,3,13,13,13),(1,3,1.5,15,11.8,14.5),(2.5,3.8,2.5,13.5,11.7,13.5),(1,1.4,1,15,13,15)]
def collar(E,y):
 E.extend([box((3.5,y,3.5),(12.5,min(y+.7,15),12.5),'collar'),box((4,min(y+.7,15),4),(12,16,12),'collar')])
def small(n,i,op):
 x,y,z,X,Y,Z=designs[i];E=[];b=lambda a,c,t='body',**kw:E.append(box(a,c,t,**kw))
 # low footings or legs
 if i==4:
  b((.5,0,.5),(15.5,1.1,15.5),'hearth');b((1,1.1,1),(15,2,15),'rim')
 elif i==1:
  b((2.3,0,2.3),(13.7,1.3,13.7),'rim')
 else:
  for xx in (x,X-1.6):
   for zz in (z,Z-1.6):b((xx,0,zz),(xx+1.6,y,zz+1.6),'rim')
  b((x-.3,y-.25,z-.3),(X+.3,y+.45,Z+.3),'rim')
 # recessed cavity and outer back, top, hearth
 f=y+.6;ceil=Y-.7;fx=x+.9;FX=X-.9
 if i==2:FX=8.5
 b((x,y,z),(x+.9,Y,Z),'panel');b((X-.9,y,z),(X,Y,Z),'panel');b((x+.9,y,Z-.9),(X-.9,Y,Z),'inner');b((x+.9,y,z),(X-.9,f,Z-.9),'hearth')
 b((x-.25,ceil,z-.25),(X+.25,Y+.1,Z+.25),'top')
 if i==3:
  # Narrow base and shoulder create different silhouette without exceeding footprint.
  b((x-.6,f+1.0,z+1),(x,ceil-1.2,Z-1),'body');b((X,f+1.0,z+1),(X+.6,ceil-1.2,Z-1),'body')
  b((x-.45,f+.2,z+.5),(X+.45,f+.8,Z+.4),'rim');b((x-.45,ceil-.7,z+.5),(X+.45,ceil-.1,Z+.4),'rim')
 if i==2:
  b((8.5,f,z+.25),(X-.9,ceil,Z-.9),'panel');b((9,f+1,z-.15),(X-1,f+3,z+.3),'rim');b((10,f+1.7,z-.5),(X-2,f+2.2,z-.1),'handle')
  b((9.5,Y+.1,3),(13.7,Y+.55,7.2),'burner',full=True)
 if i==0:
  b((x-.35,Y+.1,z-.35),(X+.35,Y+.65,Z+.35),'top')
 if i==1:
  b((x-.6,Y+.1,z-.6),(X+.6,Y+.65,Z+.6),'top')
  b((x+.8,f+.2,z-.18),(X-.8,f+.8,z+.4),'rim')
 if i==4:
  b((.5,Y-.25,.5),(15.5,Y+.5,15.5),'hearth')
 collar(E,Y+.65 if i in (0,1) else Y+.52 if i==4 else Y+.1)
 # cast door frames, with actual hinge on left, bounded within block x; opening projects forward.
 a=fx+.1;c=FX-.1;bottom=f+.2;top=ceil-.1;dz=z-.55
 b((a-.25,bottom-.2,z-.25),(c+.25,bottom+.4,z+.25),'rim');b((a-.25,top-.4,z-.25),(c+.25,top+.2,z+.25),'rim')
 # open = hinge rotates 90° around local left frame; width becomes depth.
 w=c-a
 if op:
  for yy in (bottom,top-.65):b((a-.3,yy,dz-w),(a+.3,yy+.65,dz),'rim')
  for zz in (dz-w,dz-.55):b((a-.3,bottom,zz),(a+.3,top,zz+.55),'rim')
  if i!=4:b((a,bottom+.5,dz-w+.55),(a,top-.55,dz-.55),'glass',full=True)
  else:
   for zz in range(1,int(w),2):b((a-.18,bottom+.5,dz-zz),(a+.18,top-.5,dz-zz+.3),'rim')
  b((a-.65,(bottom+top)/2,dz-w+.2),(a-.3,(bottom+top)/2+.75,dz-w+1),'handle')
 else:
  for yy in (bottom,top-.65):b((a,yy,dz),(c,yy+.65,dz+.55),'rim')
  for xx in (a,c-.55):b((xx,bottom,dz),(xx+.55,top,dz+.55),'rim')
  if i==4:
   for xx in range(1,int(w),2):b((a+xx,bottom+.5,dz+.1),(a+xx+.35,top-.5,dz+.45),'rim')
  else:b((a+.55,bottom+.65,dz+.22),(c-.55,top-.65,dz+.22),'glass',full=True)
  b((c-1.1,(bottom+top)/2,dz-.5),(c+.1,(bottom+top)/2+.75,dz),'handle')
 return E,(fx,f,z+.9,FX,ceil,Z-1),(x,y,z,X,Y,Z)
def wide(n,part,op):
 L=part=='left';a=1 if L else 0;A=16 if L else 15;E=[];b=lambda a,c,t='body',**kw:E.append(box(a,c,t,**kw));glass=n.endswith('glass')
 # shared, flush mantel, firebrick back and base, visible unbroken central firebox.
 b((0 if not L else .5,0,.5),(16 if L else 15.5,1.1,15.5),'hearth')
 b((a,1.1,1),(A,2,15),'rim');b((a,2,13.5),(A,13,15),'inner')
 if L:b((a,2,1.2),(a+1.15,13,13.5),'panel')
 else:b((A-1.15,2,1.2),(A,13,13.5),'panel')
 b((a,12.1,1),(A,13.35,15),'body');b((0 if not L else .5,13.35,.5),(16 if L else 15.5,14,15.5),'top')
 collar(E,14)
 # cast iron grate and raised andirons inside
 xa=a+1.1 if L else 0;xb=16 if L else A-1.1
 for k in range(3,14,3):
  b((k,2.15,3.1),(k+.38,2.5,12.5),'rim')
 b((xa,2.3,3),(xb,2.7,3.6),'rim');b((xa,2.3,11.8),(xb,2.7,12.4),'rim')
 # outward hinge at the outer edge, no overlap at center.
 t=3.;T=11.85;u=1.0;v=15.85 if L else .15;hx=2 if L else 14;w=abs(v-hx);lo=min(v,hx);hi=max(v,hx)
 if op:
  for yy in (t,T-.6):b((hx-.28,yy,u-w),(hx+.28,yy+.6,u),'rim')
  for zz in (u-w,u-.5):b((hx-.28,t,zz),(hx+.28,T,zz+.5),'rim')
  if glass:b((hx,t+.6,u-w+.5),(hx,T-.6,u-.5),'glass',full=True)
  else:
   for k in range(2,int(w),2):b((hx-.18,t+.6,u-k),(hx+.18,T-.6,u-k+.32),'rim')
  b((hx-.65 if L else hx+.28,(t+T)/2,u-w+.4),(hx-.28 if L else hx+.65,(t+T)/2+.9,u-w+1.25),'handle')
 else:
  for yy in (t,T-.6):b((lo,yy,u),(hi,yy+.6,u+.6),'rim')
  for xx in (lo,hi-.5):b((xx,t,u),(xx+.5,T,u+.6),'rim')
  if glass:b((lo+.5,t+.6,u+.28),(hi-.5,T-.6,u+.28),'glass',full=True)
  else:
   for xx in range(math.ceil(lo+1),math.floor(hi),2):b((xx,t+.6,u+.14),(xx+.34,T-.6,u+.48),'rim')
  xx=hi-1.4 if L else lo+.3;b((xx,(t+T)/2,u-.55),(xx+1,(t+T)/2+.85,u),'handle')
 return E,(xa+.35,2.65,4,xb-.35,12.05,13.1),None
def fuel(E,bounds,stage,wood):
 x,y,z,X,Y,Z=bounds;w=X-x;dep=Z-z
 if stage:E.append(box((x,y-.08,z),(X,y+.08,Z),'embers'))
 # short pieces, staggered layers, visible split face and bark sides, end grain oriented toward viewer.
 for k in range(wood):
  col=k%3;row=k//3;length=min(dep*.72,6.6);width=min(w/3.3,2.5);xx=x+(w-width)*col/2;zz=z+(.5 if col==1 else 1.15)+(row*.5);yy=y+row*1.4+.12
  if row:
   xx=x+w*.13+(k-3)*w*.36;zz=z+1.6
  E.append(box((xx,yy,zz),(min(X,xx+width),yy+1.25,min(Z,zz+length)),'bark',{'north':face('end',[0,0,16,16]),'south':face('end',[0,0,16,16]),'up':face('split',[0,0,16,16])},True))
 if stage:
  for j in range(2):
   zz=z+1+j*min(2,dep*.35);h=(Y-y)*(.57 if stage==1 else .91)-j*.45
   E.append({'from':[x+.2+j*.25,y+.22,zz],'to':[X-.2-j*.25,y+h,zz],'shade':False,'faces':{'north':face('flame',[0,0,16,16]),'south':face('flame',[0,0,16,16])}})
shape=[]
for i,n in enumerate(names):
 wideflag=i>=5;parts=['left','right'] if wideflag else ['single']
 for part in parts:
  for op in (False,True):
   E,bounds,outer=wide(n,part,op) if wideflag else small(n,i,op)
   if not wideflag:
    # Compact collision union: visible outer solid walls and structural components, excluding open chamber contents.
    x,y,z,X,Y,Z=outer; boxes=[(x,0,z,X,Y,Z),(3.5,Y,3.5,12.5,16,12.5)]
    if not op:boxes.append((x,y,max(0,z-.7),X,Y,z))
    for a in boxes:shape.append(' '.join(map(str,[i,int(op),*a])))
   for stage in range(3):
    for wood in range(6):
     el=copy.deepcopy(E);fuel(el,bounds,stage,wood);mid=f'{n}_{part}_{"open" if op else "closed"}_stage{stage}_wood{wood}'
     put(pre+'models/block/'+mid+'.json',model(n,el))
 variants={}
 for key,v in json.loads(base.read(pre+'blockstates/'+('large_stove' if wideflag else 'small_stove')+'.json'))['variants'].items():
  p=dict(s.split('=') for s in key.split(','));stage=int(p['fire_stage']) if p['lit']=='true' else 0;part=p.get('part','single')
  mid=f'{n}_{part}_{"open" if p["open"]=="true" else "closed"}_stage{stage}_wood{p["wood_level"]}'
  variants[key]={'model':ns+':block/'+mid,'y':v.get('y',0)}
 put(pre+'blockstates/'+n+'.json',{'variants':variants})
 if wideflag:
  # Item model displays both actual halves, centered on inventory item.
  a,_,_=wide(n,'left',False);b,_,_=wide(n,'right',False)
  for e in a:
   e['from'][0]-=8;e['to'][0]-=8
  for e in b:
   e['from'][0]+=8;e['to'][0]+=8
  item=model(n,a+b);item['display']={'gui':{'rotation':[24,135,0],'scale':[.42,.42,.42]},'ground':{'translation':[0,2,0],'scale':[.32,.32,.32]},'fixed':{'scale':[.49,.49,.49]},'thirdperson_righthand':{'scale':[.36,.36,.36]},'firstperson_righthand':{'rotation':[0,135,0],'scale':[.4,.4,.4]}}
  put(pre+'models/item/'+n+'.json',item)
 else:put(pre+'models/item/'+n+'.json',{'parent':ns+':block/'+n+'_single_closed_stage0_wood0','display':{'gui':{'rotation':[25,135,0],'scale':[.66,.66,.66]},'ground':{'scale':[.4,.4,.4]},'fixed':{'scale':[.55,.55,.55]}}})
 if wideflag:
  # Breaking either half uses a single drop; player-destruction of its partner is inherited and does not drop it.
  put(data+'loot_tables/blocks/'+n+'.json',{'type':'minecraft:block','pools':[{'rolls':1,'conditions':[{'condition':'minecraft:survives_explosion'}],'entries':[{'type':'minecraft:item','name':ns+':'+n}]}]})
  put(data+'recipes/'+n+'.json',{'type':'minecraft:crafting_shaped','pattern':['III','SGS','III'],'key':{'I':{'item':'minecraft:iron_ingot'},'S':{'item':ns+':fireplace'},'G':{'item':'minecraft:glass_pane' if n.endswith('glass') else 'minecraft:iron_bars'}},'result':{'item':ns+':'+n}})
  # Match original temperature integration.
  put(data+'cold_sweat/block_temp/'+n+'.json',{'block':{'blocks':[ns+':'+n],'state':{'lit':True}},'temperature':0.4,'range':6.0,'max_effect':1.2,'fade':True,'units':'MC','required_mods':[ns]})
 else:
  for kind in ['recipes','loot_tables/blocks']:
   p=Path('v53_overlay')/data/kind/(n+'.json');put(data+kind+'/'+n+'.json',json.loads(p.read_text()))
put('lang_additions.json',{f'block.{ns}.{n}':t for n,t in zip(names,titles)})
Path('v54_shapes.tsv').write_text('\n'.join(shape)+'\n')
print('generated',len(list(out.rglob('*.json'))),'JSONs and',len(list(out.rglob('*.png'))),'original textures')
