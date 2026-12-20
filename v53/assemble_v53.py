import sys,zipfile,json,hashlib,re
from pathlib import Path
if len(sys.argv)!=5:raise SystemExit('usage: assemble_v53.py previous.jar classes-directory assets-directory output.jar')
base,classes,overlay,target=map(Path,sys.argv[1:]);expected='f0d24fc1da1ff525bad0bfdac50dd832713000f3f5d05fb2eb661e303fd9d635';assert hashlib.sha256(base.read_bytes()).hexdigest()==expected,'Wrong v52 base'
names=['cabin_stove','tall_iron_stove','cooking_stove','potbelly_stove','fireplace'];ids=['cozywoodstoves:'+i for i in names];lang=json.loads((overlay/'lang_additions.json').read_text());replacements={str(p.relative_to(classes)):p.read_bytes() for p in classes.rglob('*.class')};additions={str(p.relative_to(overlay)):p.read_bytes() for p in overlay.rglob('*') if p.is_file() and p.name!='lang_additions.json'}
assert set(replacements.keys())=={'io/github/samispoggers/functional_stoves/block/AbstractStoveBlock.class','io/github/samispoggers/functional_stoves/block/LargeStoveBlock.class','io/github/samispoggers/functional_stoves/core/ModBlocks.class','io/github/samispoggers/functional_stoves/core/ModItems.class','io/github/samispoggers/functional_stoves/core/ModBlockEntities.class','io/github/samispoggers/functional_stoves/client/ClientSetup.class','com/daldon/cozywoodstoves/stoves/DecorativeStoveBlock.class'}
with zipfile.ZipFile(base) as old:
 for name in old.namelist():
  if name=='assets/cozywoodstoves/lang/en_us.json':
   obj=json.loads(old.read(name));obj.update(lang);replacements[name]=json.dumps(obj,ensure_ascii=False,indent=2).encode()
  if name.endswith('.json') and '/tags/blocks/' in name:
   obj=json.loads(old.read(name));vs=obj.get('values',[])
   if 'cozywoodstoves:small_stove' in vs:
    vs.extend(v for v in ids if v not in vs);replacements[name]=json.dumps(obj,indent=2).encode()
  if name=='META-INF/mods.toml':
   text=old.read(name).decode();text,count=re.subn(r'(?m)^version = "1\.0\.43"', 'version = "1.0.53"',text);assert count==1;replacements[name]=text.encode()
 assert not (set(additions)&set(old.namelist())), 'Overlay overwrites original models'
 with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as new:
  for info in old.infolist():new.writestr(info,replacements.pop(info.filename,old.read(info.filename)))
  for name,data in {**replacements,**additions}.items():new.writestr(name,data)
with zipfile.ZipFile(base) as old,zipfile.ZipFile(target) as new:
 assert new.testzip() is None
 assert len(new.namelist())==len(set(new.namelist()))
 assert set(old.namelist()).issubset(new.namelist())
 changed=[name for name in old.namelist() if old.read(name)!=new.read(name)];print('Changed original entries:',*changed,sep='\n')
 assert not any('/models/' in n or '/textures/' in n or '/sounds/' in n for n in changed)
 assert all(old.read(n)==new.read(n) for n in old.namelist() if '/block/entity/' in n and n.endswith('.class'))
 for n in names:
  p='assets/cozywoodstoves/';variants=json.loads(new.read(p+'blockstates/'+n+'.json'))['variants'];oldv=json.loads(old.read(p+'blockstates/small_stove.json'))['variants'];assert set(variants)==set(oldv)
  for variant in variants.values():
   m=json.loads(new.read(p+'models/'+variant['model'].split(':')[1]+'.json'))
   for e in m['elements']:
    assert all(-16<=a<=b<=32 for a,b in zip(e['from'],e['to']))
    for face in e['faces'].values():assert face['texture'][1:] in m['textures']
   for v in m['textures'].values():
    if v.startswith('cozywoodstoves:'):new.getinfo(p+'textures/'+v.split(':')[1]+'.png')
  new.getinfo(p+'models/item/'+n+'.json');assert json.loads(new.read('data/cozywoodstoves/recipes/'+n+'.json'))['result']['item']=='cozywoodstoves:'+n
  assert json.loads(new.read('data/cozywoodstoves/loot_tables/blocks/'+n+'.json'))['pools'][0]['entries'][0]['name']=='cozywoodstoves:'+n
  for cl in ['ModItems','ModBlocks','ModBlockEntities']:
   assert n.upper().encode() in new.read('io/github/samispoggers/functional_stoves/core/'+cl+'.class')
 print('Preserved all v52 entries, both burn-time classes byte-for-byte, all old textures, audio, models and registry IDs. Validated',sum(len(json.loads(new.read('assets/cozywoodstoves/blockstates/'+n+'.json'))['variants']) for n in names),'new states.')
 print('OUTPUT',target,target.stat().st_size,hashlib.sha256(target.read_bytes()).hexdigest())
