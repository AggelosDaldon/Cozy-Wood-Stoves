from pathlib import Path
import copy, hashlib, json, re, sys, zipfile
src,out=sys.argv[1:]
assert hashlib.sha256(Path(src).read_bytes()).hexdigest()=='df3535d8524b830a83dc407a8d2b4c2f62480e79956658a6b838ee1a12ecf999', 'Expected original v60 JAR'
asset='assets/cozywoodstoves/'
def dump(m):return json.dumps(m,separators=(',',':'),ensure_ascii=False).encode()
def box(x,y,z,X,Y,Z,t):
 return {'from':[x,y,z],'to':[X,Y,Z],'faces':{d:{'texture':'#'+t} for d in ('north','east','south','west','up','down')}}
def uv_for(face,e,base):
 x,y,z=e['from'];X,Y,Z=e['to'];y-=base;Y-=base
 return {
  'north':[16-X,16-Y,16-x,16-y],
  'south':[x,16-Y,X,16-y],
  'west':[z,16-Y,Z,16-y],
  'east':[16-Z,16-Y,16-z,16-y],
  'up':[x,z,X,Z],
  'down':[x,16-Z,X,16-z]
 }[face]
def structural(e):
 # Only cuboid structural parts. Divide at y=16 so every UV is a crop of
 # a standard block texture, not the same image stretched over 24 pixels.
 a,b=e['from'],e['to'];chunks=[]
 p=a[1]
 while p<b[1]-1e-8:
  base=16*(int((p+1e-8)//16))
  q=min(b[1],base+16)
  t=copy.deepcopy(e);t['from'][1]=p;t['to'][1]=q
  if p>a[1]:t['faces'].pop('down',None)
  if q<b[1]:t['faces'].pop('up',None)
  for face,info in t['faces'].items():
   info.pop('rotation',None);info['uv']=[round(max(0,min(16,x)),5) for x in uv_for(face,t,base)]
  chunks.append(t);p=q
 return chunks

def remodel(m,glass):
 es=m['elements']
 assert len(es)>=6 and es[-5]['from']==[0,16,-2] and es[-1]['to']==[14.1,21.8,-1.92]
 es=es[:-5] # eliminate the old decorative false mantel
 rebuilt=[]
 for e in es:
  x,y,z=e['from'];X,Y,Z=e['to']
  if y==13 or y==14.2 or y==12.25:
   e['from'][1]+=8;e['to'][1]+=8
   rebuilt+=structural(e)
  elif y==2.2 and Y==13:
   e['to'][1]=21;rebuilt+=structural(e)
  elif y==0 or (y==1.1 and Y==2.2):
   rebuilt+=structural(e)
  elif glass and y==3.6 and Y==11.5 and all(f['texture']=='#glass' for f in e['faces'].values()):
   e['to'][1]+=8;rebuilt.append(e)
  elif glass and '#iron' in [f['texture'] for f in e['faces'].values()] and Y==12.15:
   # Extend the actual door frame. Door orientation and front opening remain unchanged.
   if y==11.5:e['from'][1]+=8
   e['to'][1]+=8;rebuilt.append(e)
  elif glass and y>10 and y<11 and 11<Y<12 and '#trim' in [f['texture'] for f in e['faces'].values()]:
   e['from'][1]+=8;e['to'][1]+=8;rebuilt.append(e)
  elif glass and 6.8<y<7.1 and 8<Y<8.3 and all(f['texture']=='#rail' for f in e['faces'].values()):
   e['from'][1]+=4;e['to'][1]+=4;rebuilt.append(e)
  else:rebuilt.append(e)
 m['elements']=rebuilt
 return m

files={p.relative_to('work/classes').as_posix():p.read_bytes() for p in Path('work/classes').rglob('*.class')}
assert len(files)>=7
changed=0
with zipfile.ZipFile(src) as z:
 for f in z.namelist():
  if f in files:continue
  data=z.read(f)
  if f=='META-INF/mods.toml':
   assert b'1.0.60' in data;data=data.replace(b'1.0.60',b'1.0.61')
  if (f.startswith(asset+'models/block/tall_fireplace') or f in (asset+'models/item/tall_fireplace.json',asset+'models/item/tall_fireplace_glass.json')) and f.endswith('.json'):
   m=remodel(json.loads(data),'glass' in f);data=dump(m)
   changed+=1
  if f==asset+'models/block/fireplace_frame.json':
   m=json.loads(data)
   parts=[box(0,0,10,16,2.2,16,'trim'),box(0,2.2,10,2,21,16,'iron'),box(14,2.2,10,16,21,16,'iron'),box(0,21,10,16,22.2,16,'trim'),box(0,22.2,10,16,24,16,'iron')]
   m['elements']=[p for e in parts for p in structural(e)]
   data=dump(m)
  files[f]=data
assert changed>500,changed
dest=Path(out);dest.parent.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
 for f,b in files.items():z.writestr(f,b)
print(f'Reworked {changed} tall fireplace models; written {dest.name}')
