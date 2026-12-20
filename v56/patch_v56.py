"""Visual maintenance update for the authorized v55 JAR. No gameplay or registry changes."""
import sys, io, json, zipfile, hashlib
from pathlib import Path
from PIL import Image
BASE_SHA='bedb8c5abce2c156087f78f141b777621226f0852f2187a66a5d657066bce147'
PREFIX='assets/cozywoodstoves/'
FACES=('north','south','east','west','up','down')
def box(a,b,t='iron',extra=None):
 return {'from':list(a),'to':list(b),'faces':{**{f:{'texture':'#'+t} for f in FACES},**(extra or {})}}
def near(a,b):return abs(a-b)<1e-5
def same(a,b):return all(near(x,y) for x,y in zip(a,b))
def cabin(m):
 old=m['elements']
 # Remove protruding addon panels. Avoid coincident exterior wall faces at floor/top seams.
 new=[]
 for e in old:
  a,b=e['from'],e['to']
  if same(a,[14.39,5.25,4.3]) or same(a,[1.35,5.25,4.3]):continue
  if near(a[1],3.25) and near(b[1],13.8) and (near(a[0],1.6) or near(a[0],13.0) or near(a[2],12.85)):
   a[1]=3.35;b[1]=13.55
  new.append(e)
 assert len(old)-len(new)==2
 m['elements']=new
 return m
def potbelly(m):
 old=m['elements']
 assert same(old[5]['from'],[3.1,2.75,4.2]) and same(old[26]['from'],[11.9,4.42,2.55])
 # Tight union of iron surfaces. The narrower top steps are solid instead of hollow
 # side shells to prevent holes/light leakage above the glass pane.
 shell=[
  box((3.1,2.75,3.1),(12.9,4,12.9)),
  box((2.1,4,3.7),(3.6,10.65,13.4)),
  box((12.4,4,3.7),(13.9,10.65,13.4)),
  box((3.6,4,11.7),(12.4,10.65,13.4),'inner',{'south':{'texture':'#iron'}}),
  box((3.6,4,3.7),(12.4,4.42,11.7),'inner'),
  box((2.1,4,2.55),(4.1,10.65,3.7)),
  box((11.9,4,2.55),(13.9,10.65,3.7)),
  box((4.1,4,2.55),(11.9,4.42,3.7)),
  box((2.1,10.65,2.55),(13.9,10.8,13.4)),
  box((2.6,10.8,3.1),(13.4,12.5,12.9)),
  box((3.4,12.5,3.9),(12.6,13.8,12.1)),
  # Separate thin trim bands abut the barrel, rather than intersecting its outer faces.
  box((1.8,4.1,4.2),(2.1,4.65,11.8),'trim'),
  box((13.9,4.1,4.2),(14.2,4.65,11.8),'trim'),
  box((1.85,10.25,4),(2.1,10.65,12),'trim'),
  box((13.9,10.25,4),(14.15,10.65,12),'trim'),
 ]
 m['elements']=old[:5]+shell+old[27:]
 return m
def clean_frame(m,name):
 # At the two rail/stile intersections there must not be coplanar overlapping geometry.
 # Apply to just the Cabin/Potbelly models, including inventory item models.
 x,X,y,Y,z=(3.1,12.9,4.,12.95,2.) if name=='cabin' else (4.1,11.9,4.42,10.65,2.55)
 zn=z-.45;w=X-x
 for e in m['elements']:
  a,b=e['from'],e['to']
  if not (near(a[1],y) and near(b[1],Y)):continue
  if near(a[2],zn) and near(b[2],zn+.65) and (near(a[0],x) or near(a[0],X-.6)):
   a[1]=y+.65;b[1]=Y-.65
  elif near(a[0],x-.3) and near(b[0],x+.3) and (near(a[2],zn-w) or near(a[2],zn-.55)):
   a[1]=y+.65;b[1]=Y-.65
 return m
def darken(data,factor):
 im=Image.open(io.BytesIO(data)).convert('RGBA')
 r,g,b,a=im.split();curve=[round(v*factor) for v in range(256)]
 result=Image.merge('RGBA',(r.point(curve),g.point(curve),b.point(curve),a))
 out=io.BytesIO();result.save(out,format='PNG');return out.getvalue()
def main(src,dest):
 assert hashlib.sha256(Path(src).read_bytes()).hexdigest()==BASE_SHA,'Unexpected v55 input; do not patch a different version.'
 updates={}
 # Original iron and new collection; keep alpha, fire, logs and glass unchanged.
 iron_names={k+'.png':.87 for k in ('v55_iron','v55_top','v55_trim','v55_flat','v55_panel','v55_plate','stove_iron','stove_iron_top','chimney_iron')}
 iron_names['stove_rail.png']=.92
 with zipfile.ZipFile(src) as old:
  for fname in old.namelist():
   if fname=='META-INF/mods.toml':
    s=old.read(fname).decode();assert 'version = "1.0.55"' in s;updates[fname]=s.replace('version = "1.0.55"','version = "1.0.56"',1).encode()
   if fname.startswith(PREFIX+'textures/block/') and fname.split('/')[-1] in iron_names:
    updates[fname]=darken(old.read(fname),iron_names[fname.split('/')[-1]])
   for name,fix in [('cabin',cabin),('potbelly',potbelly)]:
    is_body=fname.startswith(PREFIX+'models/block/'+name+'_stove_single_m0_') and '_pane.json' not in fname and fname.endswith('.json')
    is_item=fname==PREFIX+'models/item/'+name+'_stove.json'
    if is_body or is_item:
     m=fix(json.loads(old.read(fname)));m=clean_frame(m,name)
     for e in m['elements']:
      assert all(-16<=a<=b<=32 for a,b in zip(e['from'],e['to'])),(fname,e)
     updates[fname]=(json.dumps(m,separators=(',',':'))+'\n').encode()
  assert len([n for n in updates if '/models/block/cabin_' in n])==36
  assert len([n for n in updates if '/models/block/potbelly_' in n])==36
  assert len([n for n in updates if '/textures/' in n])==len(iron_names)
  with zipfile.ZipFile(dest,'w') as new:
   for info in old.infolist():new.writestr(info,updates.get(info.filename,old.read(info.filename)))
 with zipfile.ZipFile(src) as old,zipfile.ZipFile(dest) as new:
  assert new.testzip() is None
  assert old.namelist()==new.namelist()
  changed={n for n in old.namelist() if old.read(n)!=new.read(n)}
  assert changed==set(updates)
  assert all(new.read(n)==old.read(n) for n in old.namelist() if n.endswith('.class') or '/blockstates/' in n or n.endswith('.ogg') or '/recipes/' in n)
  # All 36 body variants share identical fixed structural geometry, irrespective of fuel and fire state.
  for op in ('open','closed'):
   for n in ('cabin','potbelly'):
    for stage in range(3):
     for wood in range(6):
      path=PREFIX+f'models/block/{n}_stove_single_m0_{op}_stage{stage}_wood{wood}.json'
      model=json.loads(new.read(path));els=model['elements']
      assert not any(same(e['from'],[14.39,5.25,4.3]) or same(e['from'],[1.35,5.25,4.3]) for e in els)
      if n=='potbelly':
       assert any(same(e['from'],[2.1,10.65,2.55]) and same(e['to'],[13.9,10.8,13.4]) for e in els)
      assert any(e['to']==[12,16,12] for e in els)
  print(f'Validated {len(changed)} exact changes; all bytecode, blockstates, recipes and audio are byte-for-byte identical to v55.')
  print('v56 sha256',hashlib.sha256(Path(dest).read_bytes()).hexdigest(), 'size',Path(dest).stat().st_size)
if __name__=='__main__':main(*sys.argv[1:])
