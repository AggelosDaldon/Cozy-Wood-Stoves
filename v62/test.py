import sys,zipfile,json,struct
before,after=sys.argv[1:]
with zipfile.ZipFile(before) as a,zipfile.ZipFile(after) as z:
 assert z.testzip() is None
 names=set(z.namelist());assert len(names)==len(z.namelist())
 assert set(a.namelist())<=names
 assert b'1.0.62' in z.read('META-INF/mods.toml')
 for f in a.namelist():
  if not (f.endswith('.class') or f in ('META-INF/mods.toml','assets/cozywoodstoves/lang/en_us.json','assets/cozywoodstoves/lang/el_gr.json','data/minecraft/tags/blocks/mineable/pickaxe.json')):assert a.read(f)==z.read(f),f
 assert not any(n.startswith('net/minecraft/') or n.startswith('net/minecraftforge/') or n.startswith('work/') for n in names)
 for n in names:
  if n.endswith('.class'):assert struct.unpack('>H',z.read(n)[6:8])[0]<=61,n
  if n.startswith('assets/cozywoodstoves/blockstates/') and n.endswith('.json'):
   m=json.loads(z.read(n)); entries=list(m.get('variants',{}).values())+[x['apply'] for x in m.get('multipart',[])]
   for e in entries:
    for v in (e if isinstance(e,list) else [e]):
     ns,path=v['model'].split(':')
     if ns=='cozywoodstoves':assert f'assets/{ns}/models/{path}.json' in names,(n,v)
 f='assets/cozywoodstoves/blockstates/fireplace_mantel.json';m=json.loads(z.read(f))
 assert len(m['variants'])==16
 for k,v in m['variants'].items():
  model=json.loads(z.read('assets/cozywoodstoves/models/'+v['model'].split(':')[1]+'.json'))
  e=model['elements'][0];y=8 if 'tall=true' in k else 0;d=10 if 'frame=true' in k else 0
  assert e['from']==[0,y,d] and e['to']==[16,y+3,16]
 for n in ('ModBlocks','ModItems','ModBlockEntities'):
  b=z.read(f'io/github/samispoggers/functional_stoves/core/{n}.class')
  assert b'fireplace_mantel' in b
 for n in ('MantelBlock','MantelItem','MantelEntity','MantelRenderer','Smoke','FacingRenderer','Hearth'):
  b=z.read('com/daldon/cozywoodstoves/v60/'+n+'.class')
  if n in ('MantelRenderer','FacingRenderer'):
   assert b'm_6299_' in b and b'getBuffer' not in b
 print('ZIP, 16 mantel blockstates, models, registries, Java 17 and SRG getBuffer mapping verified; all previous model/texture/audio assets unchanged.')
