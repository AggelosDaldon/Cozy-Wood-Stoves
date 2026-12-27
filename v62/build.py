from pathlib import Path
import hashlib,sys,zipfile,json,itertools
src,out=sys.argv[1:]
assert hashlib.sha256(Path(src).read_bytes()).hexdigest()=='10a7f0f0ea7d95a8a832974d020ce4b099d8198820db68b86d914f34e027678b'
ns='cozywoodstoves:';a='assets/cozywoodstoves/';d='data/cozywoodstoves/'
def dump(j):return json.dumps(j,separators=(',',':'),ensure_ascii=False).encode()
files={p.relative_to('work/classes').as_posix():p.read_bytes() for p in Path('work/classes').rglob('*.class')}
with zipfile.ZipFile(src) as z:
 for f in z.namelist():
  if f in files:continue
  data=z.read(f)
  if f=='META-INF/mods.toml':
   assert b'1.0.61' in data;data=data.replace(b'1.0.61',b'1.0.62')
  if f in (a+'lang/en_us.json',a+'lang/el_gr.json'):
   m=json.loads(data);m['block.cozywoodstoves.fireplace_mantel']='Fireplace Mantel' if 'en_us' in f else 'Γείσο τζακιού';data=dump(m)
  if f=='data/minecraft/tags/blocks/mineable/pickaxe.json':
   m=json.loads(data);m['values'].append(ns+'fireplace_mantel');data=dump(m)
  files[f]=data
mantel='fireplace_mantel'
textures={'material':'minecraft:block/stone_bricks','particle':'#material'}
def model(y,z):
 e={'from':[0,y,z],'to':[16,y+3,16],'faces':{face:{'texture':'#material'} for face in ['north','south','east','west','up','down']}}
 # Native pixel UVs in item model and block particles; visible world faces use the BER.
 return {'parent':'minecraft:block/block','textures':textures,'elements':[e]}
variants={}
for facing,tall,frame in itertools.product(['north','east','south','west'],[False,True],[False,True]):
 variant=f'{mantel}_{"tall" if tall else "low"}_{"frame" if frame else "body"}'
 files[a+'models/block/'+variant+'.json']=dump(model(8 if tall else 0,10 if frame else 0))
 variants[f'facing={facing},frame={str(frame).lower()},tall={str(tall).lower()}']={'model':ns+'block/'+variant,'y':90*['north','east','south','west'].index(facing)}
files[a+'blockstates/'+mantel+'.json']=dump({'variants':variants})
files[a+'models/item/'+mantel+'.json']=dump({'parent':ns+'block/'+mantel+'_low_body','display':{'gui':{'rotation':[30,225,0],'translation':[0,2,0],'scale':[.8,.8,.8]}}})
files[d+'recipes/'+mantel+'.json']=dump({'type':'minecraft:crafting_shaped','pattern':['SSS'],'key':{'S':{'item':'minecraft:stone_brick_slab'}},'result':{'item':ns+mantel,'count':3}})
files[d+'loot_tables/blocks/'+mantel+'.json']=dump({'type':'minecraft:block','pools':[{'rolls':1,'conditions':[{'condition':'minecraft:survives_explosion'}],'entries':[{'type':'minecraft:item','name':ns+mantel}]}]})
dest=Path(out)
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
 for f,b in files.items():z.writestr(f,b)
print('Built',dest,'with',len(files),'entries')
