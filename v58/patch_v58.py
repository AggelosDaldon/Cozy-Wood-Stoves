"""Cozy Wood Stoves v58: authored assets for the user's exact v57 Forge build."""
import sys,io,zipfile,json,hashlib,copy,math,random,re
from pathlib import Path
from PIL import Image,ImageDraw
# Shared v57 firelog proportions and the tall stove coordinate map. No base art is redistributed here.
from patch_v57 import box,log_element,tall_y,bounds as oldbounds,NEW,OLD,A,BLOCK,ITEM,TEX,F,enc
BASE_SHA='28a894f48c27916aa5ba07b6066ae535645f89a4e89aaa13f4b7b87052d120af'
NS='cozywoodstoves:'
def png(im):
 b=io.BytesIO();im.save(b,format='PNG');return b.getvalue()
def tag(e):return {f['texture'] for f in e['faces'].values()}
def dynamic(e):return any(t.startswith('#v57_') or t in ('#embers','#fire','#v58_coals') for t in tag(e))
def parse(stem):
 v=0
 if re.search(r'_v57_[12]$',stem):v=int(stem[-1]);stem=stem[:-6]
 t=NEW.match(stem);o=OLD.match(stem)
 if t:n,p,mask,op,stage,w=t.groups();return n,p,int(mask),op,int(stage),int(w),v
 if o:n,p,op,stage,w=o.groups();return n,p or 'single',0,op,{'unlit':0,'lit_dim':1,'lit_bright':2}[stage],int(w),v
 return None
def coalsheet(intensity):
 # A full bed of charcoal fragments. Individual pieces glow at different phases.
 # All frames share the same coal structure, so the fire flickers rather than crawling.
 S=32;frames=16;rng=random.Random(5827)
 sites=[]
 for j in range(0,S,4):
  for i in range(0,S,4):
   sites.append((i+rng.uniform(.25,3.8),j+rng.uniform(.25,3.8),rng.random(),rng.uniform(0,math.tau),rng.randint(-5,5)))
 image=Image.new('RGBA',(S,S*frames))
 for y in range(S):
  for x in range(S):
   ds=sorted(((min(abs(x-a),S-abs(x-a))**2+min(abs(y-b),S-abs(y-b))**2,k) for k,(a,b,_,_,_) in enumerate(sites)))
   dist,idx=ds[0];second=ds[1][0];_,_,heat,phase,speck=sites[idx]
   edge=max(0,1-(second-dist)/7.0)
   ridge=max(0,1-dist/7)
   noise=random.Random(991+x*331+y*719).uniform(-4,4)+speck
   for f in range(frames):
    t=f/frames*math.tau
    flick=.61+.23*math.sin(t+phase)+.16*math.sin(2*t-phase*.71)
    live=max(0,(heat-(.44-.14*intensity))/(.68))
    glow=max(0,min(1,(edge*.8+ridge*.2)*live*flick*intensity))
    # Charcoal is graphite/ash on top; narrow orange seams and scattered red-hot pieces below.
    base=24+15*ridge+noise
    rr=base+glow*215;gg=base*.89+glow**1.65*106;bb=base*.83+glow**2.15*27
    if heat>.83 and ridge>.5:
     q=(heat-.83)/.17*flick*intensity*.36
     rr+=q*133;gg+=q*55
    image.putpixel((x,y+S*f),tuple(max(0,min(255,round(a))) for a in (rr,gg,bb))+(255,))
 return png(image)
def woodbounds(n,p,m):
 x,y,z,X,Y,Z,cx=oldbounds(n,p,m)
 if 'fireplace' in n:
  if p!='single':m=2 if p=='left' else 1
  x=.35 if m&1 else 2.45;X=15.65 if m&2 else 13.55;z=2.7;Z=13.45
  cx=11.15 if m==2 else 4.85 if m==1 else 8
 elif 'large_stove' in n:
  x=3.1 if p=='left' else .2;X=15.8 if p=='left' else 12.9;z=2.8;Z=12.95;cx=11.18 if p=='left' else 4.82
 return x,y,z,X,Y,Z,cx
def coalbounds(n,p,m):
 # Bounds of the visible firebox floor, not the footprint of individual logs.
 if 'fireplace' in n:
  if p!='single':m=2 if p=='left' else 1
  return (0 if m&1 else 2.2,3.355,1.75,16 if m&2 else 13.8,13.7)
 if 'large_stove' in n:return (3.01 if p=='left' else 0,4.205,2.52,16 if p=='left' else 12.99,12.96)
 if n in ('small_stove','small_stove_glass'):return 3.02,4.205,2.52,12.98,12.96
 if n=='tall_iron_stove':return 4.32,4.265,3.24,11.68,11.68
 if n=='cabin_stove':return 3.03,4.01,2.58,12.97,12.79
 if n=='cooking_stove':return 2.02,4.01,1.86,8.48,13.39
 if n=='potbelly_stove':return 4.105,4.425,3.72,11.895,11.68
 raise ValueError(n)
PATTERNS=[
 [(0,0,-.12,'z',0),(-1.06,0,.25,'z',0),(1.06,0,-.26,'z',0),(0,1.0,-.72,'x',22.5),(.12,1.0,1.02,'x',0)],
 [(.1,0,0,'x',0),(-.12,0,-1.07,'x',0),(.05,0,1.07,'x',0),(-.57,1.0,0,'z',-22.5),(1.12,1.0,.07,'z',0)],
 [(0,0,.02,'z',0),(1.07,0,.27,'z',0),(-1.07,0,-.28,'z',0),(.20,1.0,-.82,'x',-22.5),(-.19,1.0,.98,'x',0)]]
def firebox(model,n,p,mask,stage,wood,v):
 model['elements']=[e for e in model['elements'] if not dynamic(e)]
 es=[];x,y,z,X,Y,Z,cx=woodbounds(n,p,mask);cz=(z+Z)/2
 large='large_stove' in n or 'fireplace' in n
 L=min(8.7 if large else 6.7,(X-x)*.84,(Z-z)*.88,2*(min(cx-x,X-cx)-.20)/.98)
 L=max(3.4,L);L*=1-(.058*(5-wood) if stage else 0);t=L/3.814
 if stage and wood:
  x0,y0,z0,x1,z1=coalbounds(n,p,mask)
  strength='low' if wood==1 else 'high' if stage==2 and wood>=3 else 'medium'
  model['textures']['v58_coals']=NS+'block/v58_coals_'+strength
  e=box((x0,y0,z0),(x1,y0+.065,z1),'v58_coals',('up','north','south')+(() if x0==0 else ('west',))+(() if x1==16 else ('east',)),[0,0,16,16]);e['shade']=False;es.append(e)
 for i,(dx,dy,dz,axis,ang) in enumerate(PATTERNS[v][:wood]):
  length=L*(1.0,.94,.97,.88,.92)[i]
  theta=math.radians(ang);a=(t if axis=='z' else length)/2;b=(length if axis=='z' else t)/2
  rx=abs(a*math.cos(theta))+abs(b*math.sin(theta));rz=abs(a*math.sin(theta))+abs(b*math.cos(theta))
  xx=max(x+rx+.03,min(X-rx-.03,cx+dx*t));zz=max(z+rz+.03,min(Z-rz-.03,cz+dz*t))
  char=0 if not stage else min(5,max(1,6-wood+(1 if i==0 and wood<5 else 0)))
  es.append(log_element(model,xx,y+.14+dy*t,zz,length,t,axis,ang,('spruce','oak','pine')[(i+v)%3],char))
 if stage and wood:
  # More visible and layered flames; larger fuel chambers get wider & higher fire sheets.
  hmax=Y-y-.15
  baseh=min(hmax,(4.9 if large else 4.3)+(wood*.56) if stage==2 else (3.1 if large else 2.9)+(wood*.39))
  fw=min((X-x)*.76,L*(.70 if large else .60))
  frontz=cz-L*.24
  placements=[(-.65,-.67,.88,1.0),(.65,.35,1.0,1.03),(-.38,1.3,.80,.85),(.90,-1.05,.75,.80)]
  count=(4 if large else 3) if stage==2 and wood>=3 else 2 if wood>=2 else 1
  for i,(off,d,hs,ws) in enumerate(placements[:count]):
   w=fw*ws;xx=max(x+w/2+.03,min(X-w/2-.03,cx+off*t));zz=max(z+.1,min(Z-.15,cz+d*t));h=baseh*hs
   q=box((xx-w/2,y+.16,zz),(xx+w/2,y+.16+h,zz+.012),'fire',('north','south'),[0,0,16,16]);q['shade']=False;es.append(q)
   if i<2: # perpendicular flames remain visible from a side angle
    wd=min((Z-z)*.64,w*.82);zp=max(z+wd/2+.05,min(Z-wd/2-.05,zz));xp=max(x+.05,min(X-.07,xx))
    q=box((xp,y+.16,zp-wd/2),(xp+.012,y+.16+h*.93,zp+wd/2),'fire',('east','west'),[0,0,16,16]);q['shade']=False;es.append(q)
 if n=='tall_iron_stove':
  for e in es:
   e['from'][1]=round(tall_y(e['from'][1]),4);e['to'][1]=round(tall_y(e['to'][1]),4)
   if 'rotation' in e:e['rotation']['origin'][1]=round(tall_y(e['rotation']['origin'][1]),4)
 model['elements']+=es
 return model
def uv_for(e,face):
 x,y,z=e['from'];X,Y,Z=e['to']
 return {'north':[16-X,16-Y,16-x,16-y],'south':[x,16-Y,X,16-y],'west':[z,16-Y,Z,16-y],'east':[16-Z,16-Y,16-z,16-y],'up':[x,z,X,Z],'down':[x,16-Z,X,16-z]}[face]
def normalize(e,shift,scale=1,dy=0):
 # Bake texture UV from the local block BEFORE translating, clamp to sprite's own atlas rectangle.
 for f,p in e['faces'].items():p['uv']=[round(max(0,min(16,x)),5) for x in p.get('uv',uv_for(e,f))]
 for key in ('from','to'):
  x,y,z=e[key];e[key]=[round((x+shift)*scale,5),round(y*scale+dy,5),round((z-8)*scale+8,5)]
 if 'rotation' in e:
  x,y,z=e['rotation']['origin'];e['rotation']['origin']=[round((x+shift)*scale,5),round(y*scale+dy,5),round((z-8)*scale+8,5)]
 return e
def display(k):
 # Proper held / dropped / framed transforms for a miniature 3D block.
 return {'gui':{'rotation':[25,135,0],'scale':[k,k,k]},'ground':{'translation':[0,2,0],'scale':[.48,.48,.48]},'fixed':{'rotation':[0,180,0],'scale':[.82,.82,.82]},'firstperson_righthand':{'rotation':[0,45,0],'translation':[0,2,0],'scale':[.58,.58,.58]},'firstperson_lefthand':{'rotation':[0,225,0],'translation':[0,2,0],'scale':[.58,.58,.58]},'thirdperson_righthand':{'rotation':[75,45,0],'translation':[0,2.5,0],'scale':[.4,.4,.4]},'thirdperson_lefthand':{'rotation':[75,225,0],'translation':[0,2.5,0],'scale':[.4,.4,.4]}}
def item_models(z,up):
 def get(n):return json.loads(z.read(BLOCK+n+'.json'))
 def wide(n):
  es=[];textures={}
  for i,p in enumerate(('left','right')):
   s=f'{n}_{p}_m0_closed_stage0_wood0' if n!='large_stove' else f'{n}_{p}_closed_unlit_wood_0'
   m=get(s);textures.update(m['textures'])
   elements=m['elements']
   if 'glass' in n:
    pane=get(s.split('_stage')[0]+'_pane');textures.update(pane['textures']);elements+=pane['elements']
   es.extend(normalize(copy.deepcopy(e),i*16,.5,4) for e in elements)
  return {'render_type':'minecraft:cutout','textures':textures,'elements':es,'display':display(.94)}
 for n in ('large_stove','large_stove_glass','wide_fireplace','wide_fireplace_glass'):
  up[ITEM+n+'.json']=enc(wide(n))
 m=get('small_stove_closed_unlit_wood_0');m['elements']=[normalize(e,0) for e in m['elements']];m['display']=display(.74);up[ITEM+'small_stove.json']=enc(m)
 m=get('stove_grill');m['elements']=[normalize(e,0,1,7.6) for e in m['elements']];m['display']=display(.90);up[ITEM+'stove_grill.json']=enc(m)
def recipe_updates(z,changes):
 I={'item':'minecraft:iron_ingot'};C={'item':'minecraft:cobblestone'}
 patterns={'small_stove':[' I ','ICI','III'],'large_stove':['III','CIC','ICI'],'cabin_stove':['III',' C ','I I'],'tall_iron_stove':[' I ','ICI','I I'],'potbelly_stove':[' I ','ICI',' I '],'cooking_stove':['III','ICI','ICC'],'fireplace':['III','ICI','CCC'],'stove_grill':['IBI',' B ','IBI'],'chimney_pipe':['I I',' C ','I I']}
 for n,p in patterns.items():
  recipe={'type':'minecraft:crafting_shaped','category':'misc','pattern':p,'key':{k:v for k,v in [('I',I),('C',C),('B',{'item':'minecraft:iron_bars'})] if any(k in s for s in p)},'result':{'item':NS+n,'count':4 if n=='chimney_pipe' else 1},'show_notification':True}
  changes['data/cozywoodstoves/recipes/'+n+'.json']=enc(recipe)
 # Current glass conversions remain cheap (stove plus glass). Repair the original large stove unlock.
 p='data/cozywoodstoves/advancements/recipes/decorations/large_stove.json'
 m=json.loads(z.read(p));m['criteria']['has_iron']=m['criteria'].pop('has_small_stove');m['criteria']['has_iron']['conditions']['items']=[{'items':['minecraft:iron_ingot']}];m['requirements']=[[('has_iron' if k=='has_small_stove' else k) for k in row] for row in m['requirements']];changes[p]=enc(m)
 # Stumps now use three logs/wood of their own species instead of demanding a crafted tool.
 for n in ('oak','spruce','birch','jungle','acacia','dark_oak','mangrove','cherry','bamboo','crimson','warped'):
  p='data/cozywoodstoves/recipes/chopping_stump_'+n+'.json';m=json.loads(z.read(p));old=m['key']['W']['item']
  raw='minecraft:'+n+('_stem' if n in ('crimson','warped') else '_block' if n=='bamboo' else '_log')
  m['key']={'W':[{'item':old},{'item':raw}]} if raw!=old else {'W':{'item':old}};m['pattern']=['WWW'];changes[p]=enc(m)
def texture_art(kind):
 colors={'handle':(123,83,44),'head':(58,59,61),'edge':(155,160,163),'grip':(85,55,33)}
 c=colors[kind];im=Image.new('RGBA',(16,16));r=random.Random(581+len(kind)*19)
 for y in range(16):
  for x in range(16):
   v=r.randint(-6,6)
   if kind in ('handle','grip'):v+=(7 if x in (2,7,12) else -5 if x in (0,15,5,11) else 0)
   elif x in (0,15) or y==0:v+=12
   elif y==15:v-=11
   im.putpixel((x,y),tuple(max(0,min(255,a+v)) for a in c)+(255,))
 return png(im)
def stump_models(z,changes,removed):
 for kind in ('handle','head','edge','grip'):changes[TEX+'v58_hatchet_'+kind+'.png']=texture_art(kind)
 pivot=[8.15,12.85,8.0]
 def axe(a,b,tex,rot=True):
  e=box(a,b,'hatchet_'+tex,uv=[0,0,16,16])
  if rot:e['rotation']={'origin':pivot,'axis':'z','angle':22.5}
  return e
 # Steel cutting edge digs below the 11-unit stump surface. The handle is a thin,
 # slightly tilted solid wooden shaft, not an item billboard or OBJ.
 pieces=[
  axe((8.05,12.45,7.57),(8.88,20.15,8.43),'handle'),
  axe((7.96,19.65,7.51),(8.97,20.75,8.49),'grip'),
  axe((8.00,20.75,7.55),(8.93,20.95,8.45),'handle'),
  axe((7.55,11.98,7.30),(9.30,13.58,8.70),'head'),
  axe((6.10,11.78,7.48),(7.55,13.83,8.52),'head'),
  axe((5.28,11.56,7.56),(6.10,14.05,8.44),'edge'),
  axe((4.92,11.43,7.69),(5.28,14.14,8.31),'edge'),
  axe((9.30,12.06,7.44),(9.68,13.48,8.56),'head')]
 for name in z.namelist():
  if name.startswith(BLOCK+'stump_combined_') and name.endswith('_axe.json'):
   m=json.loads(z.read(name.replace('_axe.json','_empty.json')));m['render_type']='minecraft:cutout'
   m['textures'].update({f'hatchet_{k}':NS+'block/v58_hatchet_'+k for k in ('handle','head','edge','grip')});m['elements']+=copy.deepcopy(pieces);changes[name]=enc(m)
  if name.startswith(A+'blockstates/chopping_stump_') and name.endswith('.json'):
   species=Path(name).stem.removeprefix('chopping_stump_')
   states=json.loads(z.read(name))
   for key in states['variants']:
    if dict(v.split('=') for v in key.split(','))['count']=='5':
     states['variants'][key]={'model':NS+'block/stump_combined_'+species+'_axe'}
   changes[name]=enc(states)
  if (name.startswith(BLOCK+('stumpaxe_bb_')) or name.startswith(BLOCK+'embedded_axe_') or name.startswith(BLOCK+'embedded_pixel_axe_') or name in (TEX+'stumpaxe_original.png',TEX+'embedded_chopping_axe.png') or (name.startswith(BLOCK+'stump_combined_') and '_axe_facing_' in name)):removed.add(name)
def main(src,dest,classes):
 assert hashlib.sha256(Path(src).read_bytes()).hexdigest()==BASE_SHA
 changes={};removed=set();models=0
 with zipfile.ZipFile(src) as z:
  names=set(z.namelist())
  for n,s in [('low',.48),('medium',.87),('high',1.22)]:
   changes[TEX+'v58_coals_'+n+'.png']=coalsheet(s)
   changes[TEX+'v58_coals_'+n+'.png.mcmeta']=enc({'animation':{'frametime':3,'interpolate':True}})
  for f in z.namelist():
   if not f.startswith(BLOCK) or not f.endswith('.json'):continue
   p=parse(Path(f).stem)
   if not p:continue
   n,part,mask,op,stage,wood,v=p
   changes[f]=enc(firebox(json.loads(z.read(f)),n,part,mask,stage,wood,v));models+=1
  item_models(z,changes);recipe_updates(z,changes);stump_models(z,changes,removed)
  for f in Path(classes).rglob('*.class'):
   n=f.relative_to(classes).as_posix();assert n in names;changes[n]=f.read_bytes()
  meta='META-INF/mods.toml';changes[meta]=z.read(meta).replace(b'version = "1.0.57"',b'version = "1.0.58"',1);assert changes[meta]!=z.read(meta)
  with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=7) as new:
   for info in z.infolist():
    if info.filename not in removed:new.writestr(info,changes.get(info.filename,z.read(info.filename)))
   for n,b in changes.items():
    if n not in names:new.writestr(n,b)
 with zipfile.ZipFile(dest) as z:
  assert z.testzip() is None;names=set(z.namelist());assert len(names)==len(z.namelist())
  assert not removed&names
  assert all(b'stumpaxe_bb_' not in z.read(n) and b'_axe_facing_' not in z.read(n) and b'embedded_axe_exact' not in z.read(n) for n in names if n.startswith(A) and n.endswith('.json'))
  for n in changes:
   if not n.endswith('.json'):continue
   q=json.loads(z.read(n))
   if n.startswith(BLOCK) or n.startswith(ITEM):
    for e in q.get('elements',[]):
     assert all(-16<=a<=b<=32 for a,b in zip(e['from'],e['to'])),(n,e)
     for f in e['faces'].values():
      t=q['textures'][f['texture'][1:]]
      if t.startswith(NS):assert A+'textures/'+t.split(':')[1]+'.png' in names,(n,t)
      if n.startswith(ITEM):assert all(0<=a<=16 for a in f['uv']),(n,f)
    if n.startswith(ITEM):assert all(0<=a<=b<=16 for e in q['elements'] for a,b in zip(e['from'],e['to'])),n
   if 'stump_combined_' in n and n.endswith('_axe.json'):assert 'loader' not in q and len(q['elements'])>8
  # The complete coal bed is only present in lit, fueled models.
  for n in changes:
   if not n.startswith(BLOCK) or not n.endswith('.json'):continue
   p=parse(Path(n).stem)
   if not p:continue
   m=json.loads(z.read(n));coal=[e for e in m['elements'] if '#v58_coals' in tag(e)];assert len(coal)==int(bool(p[4] and p[5])),n
   for e in m['elements']:
    if '#v58_coals' in tag(e):assert e['to'][0]-e['from'][0]>5 and e['to'][2]-e['from'][2]>7
 print('Validated',models,'firebox models;',len(changes),'changes;',len(removed),'obsolete axe assets removed.')
 print('JAR',Path(dest).stat().st_size,hashlib.sha256(Path(dest).read_bytes()).hexdigest())
if __name__=='__main__':main(*sys.argv[1:])
