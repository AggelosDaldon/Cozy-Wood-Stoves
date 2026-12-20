"""Cozy Wood Stoves v57 visual and interaction polish. Requires exact user v56 jar."""
import sys,io,json,zipfile,hashlib,copy,re,math,random
from pathlib import Path
from PIL import Image
BASE_SHA='b148e4162effe340af67a4d173e1bac0c72d1cee46fb31f0c4657a28458473b8'
A='assets/cozywoodstoves/'; BLOCK=A+'models/block/'; ITEM=A+'models/item/'; TEX=A+'textures/block/'
F=('north','south','east','west','up','down')
LOG={'#logs','#log','#bark','#end','#oak_bark','#oak_end','#pine_bark','#pine_end','#split'}
DYNAMIC=LOG|{'#embers','#fire'}
NEW=re.compile(r'^(.*)_(single|left|right)_m([0-3])_(open|closed)_stage([0-2])_wood([0-5])$')
OLD=re.compile(r'^(small_stove|large_stove)(?:_(left|right))?_(open|closed)_(unlit|lit_dim|lit_bright)_wood_([0-5])$')
def enc(m):return (json.dumps(m,separators=(',',':'))+'\n').encode()
def box(a,b,t='iron',faces=None,uv=None):
 return {'from':[round(x,4) for x in a],'to':[round(x,4) for x in b],
  'faces':{f:{'texture':'#'+t,**({'uv':uv} if uv else {})} for f in (faces or F)}}
def tags(e):return {f['texture'] for f in e['faces'].values()}
def static(e):return not tags(e)&DYNAMIC
def fender(m,mask):
 # Structural surround and andirons precede the old movable door.
 count=12+2*int(not(mask&1))+2*int(not(mask&2))
 e=[q for q in m['elements'] if static(q)][:count]
 assert len(e)==count and e[-1]['from'][1]==2.75
 xa=0 if mask&1 else 2.15;xb=16 if mask&2 else 13.85
 # Exact boundary-to-boundary rails. No duplicate hinges, handles or central stiles.
 for y in (2.95,6.6):
  rail=box((xa,y,.7),(xb,y+.65,1.35),'iron')
  # Map the same coordinate system across the joins; no edge seam in the UV.
  for face in ('north','south'):rail['faces'][face]['uv']=[xa,5,xb,6]
  if mask&1:rail['faces'].pop('west')
  if mask&2:rail['faces'].pop('east')
  e.append(rail)
 for x in (1,3,5,7,9,11,13,15):
  if xa+.3<x<xb-.3:e.append(box((x-.19,3.6,.81),(x+.19,6.6,1.24),'iron'))
 m['elements']=e;return m
def tall_y(y):
 if y<=.8:return 2.4+y*.8125
 if y<=1.5:return 3.05+(y-.8)*(.55/.7)
 if y<14:return 3.6+(y-1.5)*(14-3.6)/(14-1.5)
 return y
def tall(m,pane=False):
 e=[]
 for q in m['elements']:
  a,b=q['from'],q['to']
  if a[1]==4.5 and b[1]==12.5 and a[0] in (3.0,12.8) and tags(q)=={'#panel'}:continue
  # Correct old side/trim coplanar areas and keep all top and pipe geometry unchanged.
  if a[1]==1.5 and a[0] in (3,11.7) and b[1]==14.25:b[1]=14
  if a[1]==1.5 and a[2]==11.7 and b[1]==14.25:b[1]=14
  q['from'][1]=round(tall_y(a[1]),4);q['to'][1]=round(tall_y(b[1]),4)
  if 'rotation' in q:q['rotation']['origin'][1]=round(tall_y(q['rotation']['origin'][1]),4)
  e.append(q)
 if not pane:
  for x in (3,11.4):
   for z in (3,11.4):
    e.append(box((x,0,z),(x+1.6,2.4,z+1.6),'iron'))
 m['elements']=e;return m
def bounds(n,p,mask):
 if n=='cabin_stove':return 3.1,4,3.45,12.9,12.7,12.3,8
 if n=='tall_iron_stove':return 4.5,4.25,4.05,11.5,12.6,11.5,8
 if n=='cooking_stove':return 2.25,4,2.8,8.25,12.65,13,5.25
 if n=='potbelly_stove':return 4.2,4.42,4,11.8,10.5,11.7,8
 if 'fireplace' in n:
  if p!='single':mask=2 if p=='left' else 1
  x=.65 if mask&1 else 2.8;X=15.35 if mask&2 else 13.2
  return x,3.35,4,X,12,12.7,(12.1 if mask==2 else 3.9 if mask==1 else 8)
 if 'large_stove' in n:
  return (3.25,4.2,3.8,15.7,13.4,12.8,12.0) if p=='left' else (.3,4.2,3.8,12.75,13.4,12.8,4.0)
 return 3.25,4.2,3.8,12.75,13.4,12.8,8
def log_element(m,xx,yy,zz,length,t,axis,angle,species,char):
 # Explicit full-size end grain and lengthwise bark from the original firewood model.
 width,depth=(t,length) if axis=='z' else (length,t)
 b=box((xx-width/2,yy,zz-depth/2),(xx+width/2,yy+t,zz+depth/2),'iron')
 if angle:b['rotation']={'origin':[round(xx,4),round(yy+t/2,4),round(zz,4)],'axis':'y','angle':angle}
 for side,f in b['faces'].items():
  end=side in (('north','south') if axis=='z' else ('west','east'))
  typ='end' if end else 'bark';key=f'v57_{species}_{typ}_{char}'
  m['textures'][key]='cozywoodstoves:block/'+(f'v57_char_{char}_{species}_{typ}' if char else f'firewood_{species}_{typ}')
  f.update(texture='#'+key,uv=[0,0,16,16])
  if not end and axis=='x' and side in ('north','south','up','down'):f['rotation']=90
 return b
def woodpile(m,n,p,mask,wood,stage,variant):
 x,y,z,X,Y,Z,cx=bounds(n,p,mask)
 # Use enough room for angled, crossed logs, including just beside the joined seam.
 L=min(6.7,(X-x)*.80,(Z-z)*.73,2*(min(cx-x,X-cx)-.25)/.98)
 # Cooking's smaller firebox still receives the exact mini-firelog proportions.
 L=max(3.4,L);L*=1-(.058*(5-wood) if stage else 0)
 t=L/3.814
 cz=(z+Z)/2;species=('spruce','oak','pine')
 # Stable layouts, chosen with Minecraft's position seed. Cross-stacked upper layers.
 # Count order remains stable as fuel falls from 5 to 0.
 patterns=[
  [(0,0,-.12,'z',0),(-1.06,0,.25,'z',0),(1.06,0,-.26,'z',0),(0,1.0,-.72,'x',22.5),(.12,1.0,1.02,'x',0)],
  [(.1,0,0,'x',0),(-.12,0,-1.07,'x',0),(.05,0,1.07,'x',0),(-.57,1.0,0,'z',-22.5),(1.12,1.0,.07,'z',0)],
  [(0,0,.02,'z',0),(1.07,0,.27,'z',0),(-1.07,0,-.28,'z',0),(.20,1.0,-.82,'x',-22.5),(-.19,1.0,.98,'x',0)]]
 es=m['elements']
 for i,(dx,dy,dz,axis,ang) in enumerate(patterns[variant][:wood]):
  length=L*(1.0,.94,.97,.88,.92)[i]
  # Guarantee each rotated element stays in bounds, including the joined-block interior.
  theta=math.radians(ang);a=(t if axis=='z' else length)/2;b=(length if axis=='z' else t)/2
  rx=abs(a*math.cos(theta))+abs(b*math.sin(theta));rz=abs(a*math.sin(theta))+abs(b*math.cos(theta))
  xx=max(x+rx+.03,min(X-rx-.03,cx+dx*t));zz=max(z+rz+.03,min(Z-rz-.03,cz+dz*t))
  char=0 if not stage else min(5,max(1,6-wood+(1 if i==0 and wood<5 else 0)))
  es.append(log_element(m,xx,y+.12+dy*t,zz,length,t,axis,ang,species[(i+variant)%3],char))
 if stage and wood:
  # Narrow glowing coal strips below each bottom log; no large glowing floor.
  # As wood is consumed, the glowing footprint also becomes smaller.
  for e in [e for e in es if any(f['texture'].startswith('#v57_') for f in e['faces'].values()) and abs(e['from'][1]-(y+.12))<.001]:
   a=e['from'];b=e['to'];margin=.10
   lo=(max(x,a[0]-margin),y+.015,max(z,a[2]-margin));hi=(min(X,b[0]+margin),y+.085,min(Z,b[2]+margin))
   es.append(box(lo,hi,'embers',uv=[3,3,12,11]))
 if stage and wood:
  # Translucent vanilla-style fire sprites behind/in between the wood, not an oversized wall of fire.
  flameh=min(Y-y-.4,((2.3 if stage==1 else 3.5)+wood*.37))
  fw=L*(.34 if stage==1 else .43)
  for off,depth,scale in [(-.60,-.65,.72),(.67,.37,1.0),(-.15,1.17,.82)][:max(1,min(3,wood))]:
   xx=max(x+fw/2,min(X-fw/2,cx+off*t));zz=max(z+.2,min(Z-.2,cz+depth*t))
   obj=box((xx-fw/2,y+.2,zz),(xx+fw/2,y+.2+flameh*scale,zz+.01),'fire',('north','south'),[0,0,16,16]);obj['shade']=False;es.append(obj)
 return m
def char_texture(data,level,species,typ):
 im=Image.open(io.BytesIO(data)).convert('RGBA');out=im.copy()
 # Consistent speckled scorch pattern that grows, rather than randomizing at each step.
 rng=random.Random(1937+sum(map(ord,species+typ)))
 for j in range(im.height):
  for i in range(im.width):
   r,g,b,a=im.getpixel((i,j));luma=.299*r+.587*g+.114*b
   vein=(math.sin(i*.77+j*.36)+math.sin(j*.83-i*.31)+2)/4
   threshold=.55*vein+.45*rng.random()
   strength=min(.97,.13*level+(.32 if threshold<level/6 else .03))
   dark=9+luma*.155
   out.putpixel((i,j),(round(r*(1-strength)+(dark+2)*strength),round(g*(1-strength)+dark*strength),round(b*(1-strength)+(dark-1)*strength),a))
 bio=io.BytesIO();out.save(bio,format='PNG');return bio.getvalue()
def main(src,dest,classes):
 assert hashlib.sha256(Path(src).read_bytes()).hexdigest()==BASE_SHA
 changed={};alt=set();all_names=set();model_count=0
 with zipfile.ZipFile(src) as old:
  all_names=set(old.namelist())
  for species in ('spruce','oak','pine'):
   for typ in ('bark','end'):
    for c in range(1,6):changed[TEX+f'v57_char_{c}_{species}_{typ}.png']=char_texture(old.read(TEX+f'firewood_{species}_{typ}.png'),c,species,typ)
  for name in old.namelist():
   if not name.startswith(BLOCK) or not name.endswith('.json'):continue
   stem=Path(name).stem;match=NEW.match(stem);legacy=OLD.match(stem)
   if not(match or legacy):
    if stem.startswith('tall_iron_stove_') and stem.endswith('_pane'):changed[name]=enc(tall(json.loads(old.read(name)),True))
    continue
   if match:n,p,mask,op,stage,wood=match.groups();mask,stage,wood=map(int,(mask,stage,wood))
   else:n,p,op,stage,wood=legacy.groups();p=p or 'single';mask=0;stage={'unlit':0,'lit_dim':1,'lit_bright':2}[stage];wood=int(wood)
   m=json.loads(old.read(name));m['elements']=[e for e in m['elements'] if static(e)]
   if n in ('fireplace','wide_fireplace'):fender(m,mask if p=='single' else 2 if p=='left' else 1)
   for v in range(3 if wood else 1):
    q=woodpile(copy.deepcopy(m),n,p,mask,wood,stage,v)
    if n=='tall_iron_stove':tall(q)
    target=name if not v else name[:-5]+f'_v57_{v}.json'
    if v:alt.add(stem)
    changed[target]=enc(q);model_count+=1
  for n in ('fireplace','wide_fireplace','tall_iron_stove'):
   path=ITEM+n+'.json';m=json.loads(old.read(path))
   if n=='tall_iron_stove':tall(m)
   elif n=='fireplace':fender(m,0)
   else:
    m['elements']=[]
    for p,shift in [('left',-8),('right',8)]:
     srcname=BLOCK+f'wide_fireplace_{p}_m0_closed_stage0_wood0.json'
     for e in json.loads(changed[srcname])['elements']:
      e['from'][0]+=shift;e['to'][0]+=shift;m['elements'].append(e)
   changed[path]=enc(m)
  def vary(r):
   if isinstance(r,list):return [x for q in r for x in (vary(q) if isinstance(vary(q),list) else [vary(q)])]
   stem=r.get('model','').split('/')[-1]
   if stem not in alt:return r
   return [dict(r,weight=1)]+[{**r,'model':r['model']+f'_v57_{v}','weight':1} for v in (1,2)]
  for name in old.namelist():
   if not name.startswith(A+'blockstates/') or not name.endswith('.json'):continue
   m=json.loads(old.read(name));b=enc(m)
   if 'variants' in m:m['variants']={k:vary(v) for k,v in m['variants'].items()}
   if 'multipart' in m:
    for q in m['multipart']:q['apply']=vary(q['apply'])
   if enc(m)!=b:changed[name]=enc(m)
  for f in Path(classes).rglob('*.class'):
   name=f.relative_to(classes).as_posix();assert name in all_names;changed[name]=f.read_bytes()
  meta='META-INF/mods.toml';s=old.read(meta).decode();assert 'version = "1.0.56"' in s;changed[meta]=s.replace('version = "1.0.56"','version = "1.0.57"').encode()
  with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=7) as new:
   for info in old.infolist():new.writestr(info,changed.get(info.filename,old.read(info.filename)))
   for name,data in changed.items():
    if name not in all_names:new.writestr(name,data)
 with zipfile.ZipFile(dest) as new:
  assert new.testzip() is None
  names=set(new.namelist());assert len(names)==len(new.namelist())
  for n in changed:
   if n.startswith(BLOCK) and n.endswith('.json'):
    q=json.loads(new.read(n));assert all(-16<=a<=b<=32 for e in q['elements'] for a,b in zip(e['from'],e['to'])),n
    for e in q['elements']:
     for f in e['faces'].values():
      t=q['textures'][f['texture'][1:]]
      if t.startswith('cozywoodstoves:'):assert A+'textures/'+t.split(':')[1]+'.png' in names,(n,t)
   if n.startswith(A+'blockstates/'):
    q=json.loads(new.read(n));rs=list(q.get('variants',{}).values())+[r['apply'] for r in q.get('multipart',[])]
    for r in rs:
     for model in r if isinstance(r,list) else [r]:
      if model['model'].startswith('cozywoodstoves:'):assert A+'models/'+model['model'].split(':')[1]+'.json' in names,(n,model)
  for mask in range(4):
   for w in range(6):
    for st in range(3):
     a=BLOCK+f'fireplace_single_m{mask}_open_stage{st}_wood{w}.json';b=a.replace('_open_','_closed_')
     assert new.read(a)==new.read(b),(a,b)
  for n in ('fireplace','tall_iron_stove','large_stove_glass'):
   assert A+'blockstates/'+n+'.json' in changed
 print('Validated',model_count,'models,',len(alt),'states with three stable layouts,',len(changed),'updated/new resources')
 print('JAR',Path(dest).stat().st_size,hashlib.sha256(Path(dest).read_bytes()).hexdigest())
if __name__=='__main__':main(*sys.argv[1:])
