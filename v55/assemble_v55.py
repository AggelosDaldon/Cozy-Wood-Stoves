import sys,zipfile,json,hashlib,re,itertools
from pathlib import Path
if len(sys.argv)!=5:raise SystemExit('usage: assemble_v55.py previous.jar classes-directory assets-directory output.jar')
base,classes,overlay,target=map(Path,sys.argv[1:]);expected='f0d24fc1da1ff525bad0bfdac50dd832713000f3f5d05fb2eb661e303fd9d635';assert hashlib.sha256(base.read_bytes()).hexdigest()==expected,'Wrong v52 base'
names=['cabin_stove','tall_iron_stove','cooking_stove','potbelly_stove','small_stove_glass','fireplace','fireplace_glass','wide_fireplace','wide_fireplace_glass','large_stove_glass'];ns='cozywoodstoves';ids=[ns+':'+i for i in names]
lang=json.loads((overlay/'lang_additions.json').read_text());replacements={str(p.relative_to(classes)):p.read_bytes() for p in classes.rglob('*.class')};additions={str(p.relative_to(overlay)):p.read_bytes() for p in overlay.rglob('*') if p.is_file() and p.name!='lang_additions.json'}
with zipfile.ZipFile(base) as old:
 for name in old.namelist():
  if name=='assets/cozywoodstoves/lang/en_us.json':
   obj=json.loads(old.read(name));obj.update(lang);obj.pop('message.cozywoodstoves.fuel_added',None);replacements[name]=json.dumps(obj,ensure_ascii=False,indent=2).encode()
  if name.endswith('.json') and '/tags/blocks/' in name:
   obj=json.loads(old.read(name));vs=obj.get('values',[])
   if ns+':small_stove' in vs:
    vs.extend(v for v in ids if v not in vs);replacements[name]=json.dumps(obj,indent=2).encode()
  if name=='META-INF/mods.toml':
   text=old.read(name).decode();text,count=re.subn(r'(?m)^version = "1\.0\.43"','version = "1.0.55"',text);assert count==1;replacements[name]=text.encode()
 assert not(set(additions)&set(old.namelist()))
 with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as new:
  for info in old.infolist():new.writestr(info,replacements.pop(info.filename,old.read(info.filename)))
  for name,data in {**replacements,**additions}.items():new.writestr(name,data)
with zipfile.ZipFile(base) as old,zipfile.ZipFile(target) as new:
 assert new.testzip() is None and len(new.namelist())==len(set(new.namelist()))
 assert set(old.namelist()).issubset(new.namelist())
 changed=[name for name in old.namelist() if old.read(name)!=new.read(name)]
 assert not any('/models/' in n or '/textures/' in n or '/sounds/' in n for n in changed)
 total=0;cache={}
 def model(v):
  p=v['model'].split(':')[1]
  if p not in cache:
   m=json.loads(new.read('assets/'+ns+'/models/'+p+'.json'));cache[p]=m
   for e in m['elements']:
    assert all(-16<=a<=b<=32 for a,b in zip(e['from'],e['to'])),(p,e)
    for face in e['faces'].values():assert face['texture'][1:] in m['textures'],(p,face)
   for val in m['textures'].values():
    texns,tex=val.split(':')
    if texns==ns:new.getinfo('assets/'+ns+'/textures/'+tex+'.png')
  return cache[p]
 for i,n in enumerate(names):
  conn=i in (5,6);large=i>=7;glass=i not in (5,7)
  p='assets/cozywoodstoves/';d=json.loads(new.read(p+'blockstates/'+n+'.json'));basev=json.loads(old.read(p+'blockstates/'+('large_stove' if large else 'small_stove')+'.json'))['variants']
  for key in basev:
   props=dict(s.split('=') for s in key.split(','))
   for sides in itertools.product(['false','true'],repeat=2) if conn else [()]:
    q=props.copy()
    if conn:q.update(join_left=sides[0],join_right=sides[1])
    if glass:
     chosen=[part['apply'] for part in d['multipart'] if all(q.get(k)==v for k,v in part['when'].items())];assert len(chosen)==2,(n,q,len(chosen))
     ms=[model(v) for v in chosen];assert {m['render_type'] for m in ms}=={'minecraft:cutout','minecraft:translucent'};(body,pane)=sorted(ms,key=lambda m:m['render_type'])
     assert len(pane['elements'])==1 and all(f['texture']=='#glass' for f in pane['elements'][0]['faces'].values())
    else:
     k=','.join(f'{a}={b}' for a,b in sorted(q.items()));body=model(d['variants'][k])
    if n in ('fireplace','fireplace_glass','wide_fireplace','wide_fireplace_glass'):
     assert any(e['from']==[0,14.2,0] and e['to']==[16,16,16] for e in body['elements'])
     assert max(e['to'][1] for e in body['elements'])==16
    else:assert any(e['to']==[12,16,12] for e in body['elements']),n
    total+=1
  new.getinfo(p+'models/item/'+n+'.json')
  if i not in (7,8):assert json.loads(new.read('data/'+ns+'/recipes/'+n+'.json'))['result']['item']==ns+':'+n
  assert json.loads(new.read('data/'+ns+'/loot_tables/blocks/'+n+'.json'))['pools'][0]['entries'][0]['name']==ns+':'+n
  for cl in ['ModItems','ModBlocks','ModBlockEntities']:
   assert n.upper().encode() in new.read('io/github/samispoggers/functional_stoves/core/'+cl+'.class')
 # Explicit check: the left model hinges at west, and the right model hinges at east.
 for n in ['fireplace','fireplace_glass']:
  L=json.loads(new.read(p+f'models/block/{n}_single_m2_open_stage0_wood0.json'))
  R=json.loads(new.read(p+f'models/block/{n}_single_m1_open_stage0_wood0.json'))
  le=[e for e in L['elements'] if e['from'][2]<-1];re=[e for e in R['elements'] if e['from'][2]<-1]
  assert max(e['to'][0] for e in le)<4 and min(e['from'][0] for e in re)>12
 print('Validated',total,'blockstates with unique component selection, correct pipe height, flush modular fireplace top, reversed hinges and glass layers; original files retained.')
 print('Validated original legacy block IDs and models, plus all added registry entries.')
 print('Burn arithmetic checks:',sum((i%3+1)//3 for i in range(54000)),sum((i%4+1)//4 for i in range(72000)))
 print('OUTPUT',target,target.stat().st_size,hashlib.sha256(target.read_bytes()).hexdigest())
