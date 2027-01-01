"""Gradi dei supporti montati (richiesta di Giuseppe 31/12): per ogni supporto, il grado superiore della stessa famiglia
(PoB2 Data/Gems.lua: gemFamily + Tier = grado della gemma grezza di supporto), DPS ed EHP PoB2 prima/dopo, e il miglior
supporto dello stesso attributo da mettere al suo posto (scambio_slot.lua). Da rifare a ogni export.
Uso: python3 -I tools/genera_gradi.py build.xml <PathOfBuilding-PoE2/src> <luajit> data/gradi.json <data export> [grado max trovato]
Variabile ATTO come per ricalcola (4 = Atto 4)."""
import re,sys,json,os,subprocess,tempfile
from concurrent.futures import ThreadPoolExecutor
B,SRC,LJ,OUT,DATA=sys.argv[1:6]; B=os.path.abspath(B); OUT=os.path.abspath(OUT); GMAX=int(sys.argv[6]) if len(sys.argv)>6 else 4
TOOLS=os.path.dirname(os.path.abspath(__file__))+'/pob2_headless'
X=open(B).read(); GEMS=open(SRC+'/Data/Gems.lua').read()
env=dict(os.environ,LUA_PATH="../runtime/lua/?.lua;../runtime/lua/?/init.lua;;"); env.setdefault('ATTO','4')
ROM={'I','II','III','IV','V'}
def parole(n): return {w for w in n.split() if w not in ROM}
SUP={}
for k,b in re.findall(r'\["([^"]+)"\] = \{(.*?)\n\t\},',GEMS,re.S):
    g=lambda f:(re.search(f+r' = "?([^",\n]*)"?,',b) or [None,None])[1]
    if g('gemType')!='Support': continue
    a='For' if int(g('reqStr') or 0) else 'Des' if int(g('reqDex') or 0) else 'Int' if int(g('reqInt') or 0) else '-'
    SUP[g('name')]=dict(fam=g('gemFamily'),t=int(g('Tier') or 0),attr=a,gid=g('gameId'),var=g('variantId'),eff=g('grantedEffectId'))
# regole di Giuseppe e di progetto: supporti mai proposti
ESCLUSI={'Minion Pact I':'prosciuga la vita dei servitori','Minion Pact II':'prosciuga la vita dei servitori','Ambrosia I':'consuma le cariche della fiasca mana','Ambrosia II':'consuma le cariche della fiasca mana','Cold Attunement':'toglie danno da fuoco','Controlled Destruction':'toglie i critici o vale solo per incantesimi','Chaos Attunement':'toglie il danno da fuoco (build a fuoco, e l\'ignite dell\'aura del segugio)'}
# supporti ammessi solo su certe gemme: Hulking Minions alza lo Spirito (libero 0), solo il segugio costa 0 in gioco
SOLO_SU={'Hulking Minions':{'Summon Infernal Hound'}}
# gemme che contano per il bonus che danno ad altre abilità (il muro a Spark e Fireball): niente alternative calcolate sul proprio DPS
BUFF={'Flameblast':'PoB2 0.28 non calcola le cariche di Flameblast: il confronto tra supporti non è affidabile, provali in gioco.','Flame Wall':'Sul muro conta il bonus a Spark e Fireball che lo attraversano, e PoB2 non lo cambia con i supporti del muro: area e durata più grandi rendono più facile farci passare i proiettili.'}
TANK={'Summon Infernal Hound','Spectre: Plague Harvester','Spectre: Adorned Miscreation','Skeletal Warrior'}  # prima linea: niente Feeding Frenzy
NOTE={('Skeletal Warrior',None):'Gli Skeletal Warrior li tieni ai 2 gratis dello scettro (e col Clasped Sceptre spariscono): non conviene investirci.',
 ('Summon Infernal Hound','Hulking Minions'):'Hulking Minions fa costare di più in Spirito i servitori supportati: il segugio in gioco costa 0, verifica in gioco che resti a 0 (Spirito libero 0).',
 ('Spark','Elemental Focus'):'Con Elemental Focus Spark non infligge più shock né altre alterazioni elementali.',
 ('Spark','Deliberation'):'Deliberation ti rallenta mentre lanci Spark.',
 ('Raging Spirits','Feeding Frenzy II'):'Gli spiriti subiscono il 30% di danno in più (prima 20%): durano poco, va bene.'}
def gruppi(x):
    for m in re.finditer(r'<Skill [^>]*>(.*?)</Skill>',x,re.S):
        if 'enabled="false"' in m.group(0)[:60]: continue
        gs=[(re.search(r'nameSpec="([^"]*)"',g).group(1)) for g in re.findall(r'<Gem [^>]*enabled="true"[^>]*/>',m.group(1))]
        if gs: yield m,gs
def tag(n): s=SUP[n]; return f'<Gem count="1" enableGlobal1="true" enableGlobal2="true" enabled="true" gemId="{s["gid"]}" level="1" nameSpec="{n}" quality="0" skillId="{s["eff"]}" variantId="{s["var"]}"/>'
tmp=tempfile.mkdtemp(); voci=[]; _visti=set()
for m,gs in gruppi(X):
    if tuple(gs) in _visti: continue  # gruppo doppio (2 Vaal Guard): una riga sola
    _visti.add(tuple(gs))
    main=gs[0]
    if main=='Demon Magus': continue
    for s in gs[1:]:
        if s not in SUP or SUP[s]['t']==0: continue
        c=SUP[s]; sup=[n for n,d in SUP.items() if d['fam']==c['fam'] and d['t']>c['t'] and parole(n)&parole(s)]
        v=dict(gemma=main,supporto=s,grado=c['t'],attr=c['attr'],salti=[])
        for n in sorted(sup,key=lambda n:SUP[n]['t']):
            body=re.sub(r'<Gem [^>]*nameSpec="'+re.escape(s)+r'"[^>]*/>',tag(n),m.group(0),count=1)
            f=f'{tmp}/{len(os.listdir(tmp))}.xml'; open(f,'w').write(X.replace(m.group(0),body,1))
            v['salti'].append(dict(a=n,grado=SUP[n]['t'],xml=f))
        voci.append(v)
def mis(x,g):
    r=subprocess.run([LJ,TOOLS+'/misura_gruppo.lua',x,g],cwd=SRC,capture_output=True,text=True,env=env).stdout
    return json.loads([l for l in r.splitlines() if l.startswith('MIS ')][0][4:])
def alt(v):
    r=subprocess.run([LJ,TOOLS+'/scambio_slot.lua',B,v['gemma'],v['supporto']],cwd=SRC,capture_output=True,text=True,env=dict(env,MAXT=str(GMAX))).stdout
    return [l.split('\t') for l in r.splitlines() if l.startswith('ALT')]
base={}
with ThreadPoolExecutor(os.cpu_count() or 4) as ex:
    for g in {v['gemma'] for v in voci}: base[g]=ex.submit(mis,B,g)
    for v in voci:
        for s in v['salti']: s['f']=ex.submit(mis,s['xml'],v['gemma'])
        if v['gemma'] not in BUFF and any(s['grado']<=GMAX for s in v['salti']): v['fa']=ex.submit(alt,v)
def val(r): return r['min_dps'] if r['min_dps'] is not None else (r['dps'] or r['dot'])
def r1(x): return None if x is None else round(x,1)
for v in voci:
    b=base[v['gemma']].result() if not isinstance(base[v['gemma']],dict) else base[v['gemma']]; base[v['gemma']]=b
    v['prima']=dict(dps=r1(val(b)),ehp=r1(b['min_ehp']),area=b['area'],durata=b['durata'],mana_sec=r1(b['mana_sec']))
    for s in v['salti']:
        d=s.pop('f').result(); os.remove(s.pop('xml'))
        s.update(dps=r1(val(d)),ehp=r1(d['min_ehp']),area=d['area'],durata=d['durata'],mana_sec=r1(d['mana_sec']),pierce=d['pierce'])
        alt_mis=[]
        if d['area']!=b['area'] and d['area'] and b['area']: alt_mis.append(f"area +{(b['area']-1)*100:.0f}% → +{(d['area']-1)*100:.0f}%")
        if d['durata']!=b['durata'] and d['durata'] and b['durata']: alt_mis.append(f"durata {b['durata']:.1f} → {d['durata']:.1f} s".replace(".",","))
        if d['pierce']!=b['pierce'] and d['pierce']: alt_mis.append("trapassa tutti i bersagli" if d['pierce']>=100 else f"trapassa {d['pierce']:.0f}")
        s['altro']=alt_mis
    if 'fa' in v:
        A=[dict(nome=a[1],grado=int(a[2]),dps=float(a[3]),ehp=float(a[4]) or None) for a in v.pop('fa').result()]
        A=[a for a in A if a['nome'] not in ESCLUSI and v['gemma'] in SOLO_SU.get(a['nome'],{v['gemma']}) and not (v['gemma'] in TANK and a['nome'].startswith('Feeding Frenzy'))]
        p=v['prima']; ok=[a for a in A if not (p['ehp'] and a['ehp'] and a['ehp']<p['ehp']*0.97)]
        ok.sort(key=lambda a:-(a['dps']/(p['dps'] or 1)+((a['ehp'] or 0)/(p['ehp'] or 1) if p['ehp'] else 0)))
        v['alternativa']=next((a for a in ok if a['nome'] not in [s['a'] for s in v['salti']]),None)
def pct(a,b): return None if not a or b is None else round((b-a)/a*100,1)
for v in voci:
    p=v['prima']; ora=[s for s in v['salti'] if s['grado']<=GMAX]; poi=[s for s in v['salti'] if s['grado']>GMAX]
    s=ora[-1] if ora else None; al=v.get('alternativa')
    gd=pct(p['dps'],s['dps']) if s else None; ge=pct(p['ehp'],s['ehp']) if s and p['ehp'] else None
    ad=pct(p['dps'],al['dps']) if al else None; ae=pct(p['ehp'],al['ehp']) if al and p['ehp'] else None
    nota=BUFF.get(v['gemma']) or NOTE.get((v['gemma'],None)) or (NOTE.get((v['gemma'],s['a'])) if s else None)
    if not v['salti']: ver,cl='Grado massimo','max'
    elif not s: ver,cl=f"Grado {'V' if poi[0]['grado']==5 else poi[0]['grado']} più avanti",'poi'
    elif (v['gemma'],None) in NOTE: ver,cl='Non serve','no'
    elif al and (ad or 0)>=max(5,(gd or 0)+5) and (ae is None or ae>=-3): ver,cl=f"Meglio cambiare: {al['nome']}",'cambia'; nota=NOTE.get((v['gemma'],al['nome'])) or nota
    elif al and (ae or 0)>=max(10,(ge or 0)+10) and (ad or 0)>=-3: ver,cl=f"Meglio cambiare: {al['nome']}",'cambia'; nota=NOTE.get((v['gemma'],al['nome'])) or nota
    elif (gd or 0)>=3 or (ge or 0)>=5: ver,cl=f"Conviene: {s['a']}",'si'
    elif s['altro']: ver,cl=f"Solo {', '.join(s['altro'])}",'poco'
    elif s['dps']==p['dps'] and s['ehp']==p['ehp']: ver,cl=f"PoB2 non vede differenza: {s['a']} da provare in gioco",'nd'
    else: ver,cl='Non serve','no'
    v.update(verdetto=ver,classe=cl,guad_dps=gd,guad_ehp=ge,alt_dps=ad,alt_ehp=ae,nota=nota)
ORD={'cambia':0,'si':1,'poco':2,'nd':3,'no':4,'poi':5,'max':6}
def peso(v):
    if v['classe']=='cambia': return -max(v['alt_ehp'] or 0,0)*2-(v['alt_dps'] or 0)
    return -max(v['guad_ehp'] or 0,0)*2-(v['guad_dps'] or 0)
voci.sort(key=lambda v:(ORD[v['classe']],peso(v)))
json.dump(dict(schema='gradi/v1',aggiornato=DATA,grado_max=GMAX,origine=f'PoB2 0.28 headless sul build del {DATA}, nemico 0% res, Atto {env["ATTO"]}. Grado = livello della gemma grezza di supporto (Tier in PoB2). Alternative: stesso attributo del supporto tolto, gradi fino a {GMAX}.',
  esclusi=ESCLUSI,voci=voci),open(OUT,'w'),ensure_ascii=False,indent=1)
for v in voci: print(v['classe'],v['gemma'],v['supporto'],'→',[(s['a'],s['dps'],s['ehp'],s['altro']) for s in v['salti']],v.get('alternativa'),v['verdetto'])
