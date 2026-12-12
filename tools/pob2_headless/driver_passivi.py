import json,subprocess,sys,os
XML=sys.argv[1]; FROM=int(sys.argv[2]); TO=int(sys.argv[3]); OUT=sys.argv[4]
env=dict(os.environ,LUA_PATH="../runtime/lua/?.lua;../runtime/lua/?/init.lua;;")
p=subprocess.Popen(['/home/user/lj/src/luajit','/home/user/work/passivi.lua',XML,str(FROM),str(TO)],cwd='/home/user/pob2src/src',env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,bufsize=1)
CAP=75
def score(c,b):
    n=len(c['path'])
    dv=(c['vita']+c['es'])-(b['vita']+b['es'])
    dres=sum(min(c[k],CAP)-min(b[k],CAP) for k in ('res_fuoco','res_freddo','res_fulmine'))+0.5*(min(c['res_caos'],CAP)-min(b['res_caos'],CAP))
    d=dv/(b['vita']+b['es'])+dres/(3*CAP)+0.3*(c['armatura']-b['armatura'])/max(b['armatura'],1)
    s=(c['spark']-b['spark'])/b['spark'] if b['spark'] else 0
    m=(c['minion']-b['minion'])/b['minion'] if b['minion'] else 0
    return {'difesa':d/n,'danno':s/n,'servitori':m/n,'totale':(d+0.3*s+0.3*m)/n}
res=[]
for lvl in range(FROM,TO+1):
    line=''
    while not line.startswith('LEVEL'):
        line=p.stdout.readline()
        if not line: break
    if not line: break
    d=json.loads(line.split(' ',2)[2]); b=d['base']
    for c in d['candidati']: c['score']=score(c,b)
    cs=[c for c in d['candidati'] if c['score']['totale']>0]
    best=max(cs,key=lambda c:(c['score']['totale'],c['score']['difesa'])) if cs else None
    def top(k):
        l=[c for c in d['candidati'] if c['score'][k]>0]
        return max(l,key=lambda c:(c['score'][k],-len(c['path']))) if l else None
    alts={k:top(k) for k in ('difesa','danno','servitori')}
    top=sorted(cs,key=lambda c:-c['score']['totale'])[:6]
    nomi={c['id']:c['nome'] for c in d['candidati']}
    res.append({'livello':lvl,'base':b,'consigliato':best,'alternative':alts,'migliori':top,'nomi':nomi})
    pick=str(best['path'][-1]) if best else ''
    p.stdin.write(pick+'\n'); p.stdin.flush()
    print(lvl, best and best['nome'], best and len(best['path']), {k:(v and v['nome']) for k,v in alts.items()}, flush=True)
p.stdin.close(); p.wait(timeout=60)
json.dump(res,open(OUT,'w'),ensure_ascii=False,indent=1)
