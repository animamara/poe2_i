"""Crea il file unico offline dell'app (dati e sfondi incorporati) e la copia della versione.
Uso: python3 tools/salva_versione.py AAAAMMGG  -> /mnt/project-files/app/versioni/v2_<data>/ e /home/user/Eliha_Infernalist_v2_<data>.html
Poi: copia su PC (device_commit_files in C:\\progetti\\POE2_I\\app_v2_<data>\\), Drive (cartella "POE2 Infernalist"), commit nel repo, publish_files."""
import json,base64,os,shutil,sys
R=os.path.join(os.path.dirname(__file__),'..'); d=sys.argv[1]
out=f'/mnt/project-files/app/versioni/v2_{d}/'; os.makedirs(out+'data',exist_ok=True); os.makedirs(out+'img',exist_ok=True)
s=open(R+'/app/index.html').read()
D={n:json.load(open(f'{R}/data/{n}.json')) for n in ['stato','upgrade','piano','equipaggiamento','fonti','servitori','gemme','passivi','pob2_gemme','storico_livelli','motore','backup_info','versione','spettri','debolezze','spirito_catalogo','gemme_catalogo','priorita','ruoli','consulta_guide','consulta_pob2','crafting','recupero','filtro','mana','gradi'] if os.path.exists(f'{R}/data/{n}.json')}
# icone gemme e passivi incorporate nel file unico
def _uri(p): return f"data:image/{'webp' if p.endswith('.webp') else 'png'};base64,"+base64.b64encode(open(f'{R}/app/'+p,'rb').read()).decode()
for g in (D.get('pob2_gemme') or {}).get('gemme',{}).values():
    if g.get('icona'): g['icona']=_uri(g['icona'])
for grp in (D.get('passivi') or {}).get('gruppi',[]):
    for n in grp['nodi']:
        if n.get('icona'): n['icona']=_uri(n['icona'])
for c in (D.get('passivi') or {}).get('consigliati',[]):
    for n in c['nodi']:
        if n.get('icona'): n['icona']=_uri(n['icona'])
for k,p in (D.get('crafting') or {}).get('img',{}).items(): D['crafting']['img'][k]=_uri(p)
old="const get=async n=>{try{const r=await fetch('data/'+n+'.json');return r.ok?await r.json():null}catch(e){return null}};"
assert old in s
s=s.replace(old,"const EMB="+json.dumps(D,ensure_ascii=False).replace('</','<\\/')+";const get=async n=>EMB[n]??null;",1)
for n in ['bg_notebook','bg_phone']:
    s=s.replace(f'url(img/{n}.jpg)','url(data:image/jpeg;base64,'+base64.b64encode(open(f'{R}/app/img/{n}.jpg','rb').read()).decode()+')')
name=f'Eliha_Infernalist_v2_{d}.html'
open(out+name,'w').write(s); shutil.copy(out+name,'/home/user/'+name)
shutil.copy(R+'/app/index.html',out); [shutil.copy(f'{R}/app/img/{n}.jpg',out+'img/') for n in ['bg_notebook','bg_phone']]
[shutil.copy(f'{R}/data/{n}.json',out+'data/') for n in D]
for sub in ['gemme','passivi','pezzi']:
    if os.path.isdir(f'{R}/app/img/{sub}'): shutil.copytree(f'{R}/app/img/{sub}',out+'img/'+sub,dirs_exist_ok=True)
print(out+name)
