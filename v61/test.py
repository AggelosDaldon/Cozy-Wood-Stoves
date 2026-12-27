import sys,zipfile,json,collections,struct,hashlib
old,new=sys.argv[1:]
with zipfile.ZipFile(old) as a,zipfile.ZipFile(new) as z:
 assert z.testzip() is None
 names=set(z.namelist()); assert len(names)==len(z.namelist())
 assert set(a.namelist())<=names
 assert b'1.0.61' in z.read('META-INF/mods.toml')
 assert b'1.0.60' not in z.read('META-INF/mods.toml')
 changes=[n for n in a.namelist() if a.read(n)!=z.read(n)]
 assert all(n.endswith('.class') or 'tall_fireplace' in n or n.endswith('fireplace_frame.json') or n=='META-INF/mods.toml' for n in changes)
 assert not any(n.startswith('net/minecraft/') or n.startswith('net/minecraftforge/') or n.startswith('work/') for n in names)
 for n in names:
  if n.endswith('.class'):assert struct.unpack('>H',z.read(n)[6:8])[0]<=61,n
  if n.endswith('.json') and n.startswith('assets/cozywoodstoves/blockstates/'):
   m=json.loads(z.read(n)); entries=list(m.get('variants',{}).values())+[x['apply'] for x in m.get('multipart',[])]
   for e in entries:
    for v in (e if isinstance(e,list) else [e]):
     ns,path=v['model'].split(':')
     if ns=='cozywoodstoves':assert f'assets/{ns}/models/{path}.json' in names,(n,v)
 tall=[n for n in names if 'models/block/tall_fireplace' in n and n.endswith('.json')]
 for n in tall:
  m=json.loads(z.read(n));es=m['elements']
  if '_pane.json' in n:
   assert len(es)==1 and es[0]['to'][1]==19.5,n
  else:
   assert max(e['to'][1] for e in es)==24,n
   roof=[e for e in es if e['from'][0]==0 and e['to'][0]==16 and e['from'][2]==0 and e['to'][2]==16]
   assert [(e['from'][1],e['to'][1]) for e in roof]==[(0,1.1),(1.1,2.2),(21,22.2),(22.2,24)],(n,roof)
   assert any(e['from'][2]==13.8 and e['to'][1]==21 for e in es),n
   # Compare every original firewood/fire/coal element, unchanged.
   def fuel(e):return any(any(x in f['texture'] for x in ('#v57_','#v58_coals','#v59_wide_fire','#fire','#embers','#logs')) for f in e['faces'].values())
   assert [e for e in es if fuel(e)]==[e for e in json.loads(a.read(n))['elements'] if fuel(e)],n
  for e in es:
   assert all(-16<=v<=32 for p in (e['from'],e['to']) for v in p),n
   assert all(e['from'][i]<=e['to'][i] for i in range(3)),n
   for f in e['faces'].values():assert f['texture'][1:] in m['textures'],(n,f)
 print(f'ZIP OK; {len(names)} entries; {len(tall)} tall block models checked; {len(changes)} changed existing entries; all original unrelated assets preserved.')
