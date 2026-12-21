"""v4: motore dell'app (DPS da livello gemme e passivi presi), etichette IN GIOCO/PoB2/APP, riquadro backup. Da eseguire una volta dopo patch_v3."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
P = ROOT / 'app' / 'index.html'
SRC = Path(__file__).resolve().parent
s = P.read_text(encoding='utf-8')

def rep(a, b, n=1):
    global s
    if s.count(a) != n:
        sys.exit(f'trovato {s.count(a)} volte (attese {n}): {a[:100]}')
    s = s.replace(a, b)

rep('</style>', '''.ochip{display:inline-block;margin-left:4px;padding:1px 6px;border-radius:8px;font-size:10px;font-weight:700;letter-spacing:.02em;vertical-align:1px}
.o-g{background:#1f3a26;color:var(--okt)}.o-p{background:#2a2825;color:var(--mut)}.o-a{background:#4a2410;color:#ffb27a;border:1px dashed #ff8a3d}
.callout{border:1px solid #3a5a80;border-left:4px solid var(--blue);border-radius:10px;padding:12px 14px;background:rgba(22,38,58,.55);font-size:14px;margin:6px 0 10px}
.callout b{font-family:'Space Grotesk',sans-serif}.callout ol{margin:6px 0 6px 18px;padding:0}.callout li{margin:3px 0}
.presoRow{display:flex;justify-content:flex-end;margin:-4px 0 4px}
.presoRow button{min-height:40px;padding:0 14px;border-radius:8px;border:1px solid var(--line);background:#221f1c;font-size:13px;color:var(--ink)}
.presoRow button[aria-pressed=true]{border-color:var(--ok);color:var(--okt)}
</style>''')

# motore
rep("function renderAll(){", (SRC / 'motore.js').read_text(encoding='utf-8') + "\nfunction renderAll(){")
rep("const g={...(D.up0.gioco||{})};gemList().forEach(x=>{if(x.dps!=null)g['dps:'+x.nome]=x.dps});",
    "const g={...(D.up0.gioco||{})};const O=dpsOggi();for(const k in ORIG)delete ORIG[k];for(const [k,v] of Object.entries(O)){ORIG[k]=v;if(v.o!=='pob2')g[k]=v.v}")
# riferimento del valore in gioco: livelli e passivi al momento in cui lo scrivi
rep("else if(id.startsWith('gl_')||id.startsWith('gd_')){const g=id.slice(3);CFG.gemme={...CFG.gemme,[g]:{...(CFG.gemme?.[g]||{}),[id.startsWith('gl_')?'liv':'dps']:v}}}",
    "else if(id.startsWith('gl_')||id.startsWith('gd_')){const g=id.slice(3);CFG.gemme={...CFG.gemme,[g]:{...(CFG.gemme?.[g]||{}),[id.startsWith('gl_')?'liv':'dps']:v}};if(id.startsWith('gd_'))CFG.gemme[g].rif={liv:livelliCorrenti(),presi:[...(CFG.presi||[])]}}")
# etichette di origine nelle righe DPS del riquadro
rep("<span>${esc(l)}</span>", "<span>${esc(l)}${list===DPS?origChip(k):''}</span>", 4)
# testo sotto ogni gemma in Configurazione
rep("""<span id="gs_${g.id}">${g.dps!=null&&g.pob?'in gioco = PoB2 ×'+esc(fmt(g.dps/g.pob,2)):'vuoto: uso PoB2'}</span>""", """<span id="gs_${g.id}">${esc(gsText(g))}</span>""")
rep("""if(s)s.textContent=g.dps!=null&&g.pob?'in gioco = PoB2 ×'+fmt(g.dps/g.pob,2):'vuoto: uso PoB2'""", """if(s)s.textContent=gsText(g)""")
rep("function updCfgLive(){", """function gsText(g){const o=ORIG['dps:'+g.nome];if(o?.o==='app')return `APP ≈ ${fmt(o.v,1)} a liv. ${g.liv} (stima, da ${o.da==='gioco'?'valore in gioco':'PoB2'})`;if(o?.nota)return o.nota;return g.dps!=null&&g.pob?'in gioco = PoB2 ×'+fmt(g.dps/g.pob,2):'vuoto: uso PoB2'}
function updCfgLive(){""")
# riquadro backup in Configurazione
rep("""<div id="ioBox"></div>""", """<div id="ioBox"></div>
 <div class="callout" role="note"><b>Come non perdere i dati</b><ol>
 <li><b>Copia principale</b>: il database di questa pagina, sui server di claude.ai e legato al tuo account. Resta quando aggiorno l'app e la vedi da PC e telefono.</li>
 <li><b>Copia sul dispositivo</b>: la memoria del browser, solo per quando manca la rete. Non è un backup.</li>
 <li><b>Backup automatico</b>: a ogni giro dell'attività pianificata e a ogni aggiornamento dell'app copio configurazione, storico per livello e decisioni sulle guide nel repo (cartella backup) e su Drive (POE2 Infernalist), insieme alla versione dell'app.</li>
 <li><b>Tu</b>: «Esporta» prima dei cambi grossi (nuova ascendenza, nuovo export). Il testo si può incollare in chat.</li></ol>
 <span class="small">Ultimo backup: <b>${esc(D.bk?.ultimo?new Date(D.bk.ultimo).toLocaleString('it-IT',{day:'2-digit',month:'2-digit',year:'numeric',hour:'2-digit',minute:'2-digit'}):'nessuno ancora')}</b>${D.bk?.dove?' · '+esc(D.bk.dove.join(', ')):''}</span></div>""")
rep("""<span class="saved" id="cfgSaved">""", """<span class="saved" id="cfgSaved" title="${esc(D.bk?.ultimo?'Ultimo backup '+new Date(D.bk.ultimo).toLocaleDateString('it-IT'):'')}">""")
# passivi: segna come preso
rep("""<span class="gain ${g?'':'z'}">${esc(g||'nessun effetto su DPS e difese misurate')}</span></button>${sel===c.opzione?'<div class="box pp" style="padding:12px"></div>':''}`}""",
    """<span class="gain ${g?'':'z'}">${esc(g||'nessun effetto su DPS e difese misurate')}</span></button><div class="presoRow"><button type="button" data-preso="${esc(c.opzione)}" aria-pressed="${(CFG.presi||[]).includes(c.opzione)}">${(CFG.presi||[]).includes(c.opzione)?'Preso in gioco ✓ (tocca per togliere)':'Segna come preso'}</button></div>${sel===c.opzione?'<div class="box pp" style="padding:12px"></div>':''}`}""")
rep(""":`<p class="small mut" style="margin:0 0 6px">Raggruppati per effetto, con il totale del gruppo. Bordo spesso = Notable, verde = ricompensa missione.</p>${""",
    """:`<p class="small mut" style="margin:0 0 6px">Raggruppati per effetto, con il totale del gruppo. Bordo spesso = Notable, verde = ricompensa missione.</p>${(CFG.presi||[]).length?`<details class="grp" open><summary>${nodeImg(presiNodi(CFG.presi).slice(-1)[0],30)}Presi in gioco, non ancora nell'export <span class="chip o-a">${presiNodi(CFG.presi).length}</span><span class="tot">il motore dell'app li conta nei DPS (APP)</span></summary>${presiNodi(CFG.presi).map(n=>`<div class="prow">${nodeImg(n,34)}<span class="t"><b>${esc(n.nome)}</b><span>${esc(n.stats.join(' · '))}</span></span><span class="chip o-a">APP</span></div>`).join('')}</details>`:''}${""")
rep(""" if(x=q('[data-pt]')){ptab=x.dataset.pt;renderPas();return}""", """ if(x=q('[data-pt]')){ptab=x.dataset.pt;renderPas();return}
 if(x=q('[data-preso]')){const id=x.dataset.preso;setPreso(id,!(CFG.presi||[]).includes(id));return}""")
# didascalia DPS del riquadro
rep("""<h3 style="font-size:15px;margin-top:4px">DPS <span class="cap">·""", """<h3 style="font-size:15px;margin-top:4px">DPS <span class="cap" title="IN GIOCO = scritto da te · PoB2 = calcolo sull'export · APP = stima del motore dell'app, DA VERIFICARE">ⓘ ·""")
rep("""<span class="mut">DPS Spark ${D.up?.gioco?.['dps:Spark']!=null?'in gioco':'(PoB2)'}""", """<span class="mut">DPS Spark${origChip('dps:Spark')}""")
# dati
rep("""'passivi','pob2_gemme','storico_livelli'].map(get));D.serv=sv;D.gemme=ge;D.pas=pa;D.pg=pg;D.sl=sl;""",
    """'passivi','pob2_gemme','storico_livelli','motore','backup_info'].map(get));D.serv=sv;D.gemme=ge;D.pas=pa;D.pg=pg;D.sl=sl;D.mot=mo;D.bk=bk;""")
rep("""const [st,up,pi,eq,fo,sv,ge,pa,pg,sl]=""", """const [st,up,pi,eq,fo,sv,ge,pa,pg,sl,mo,bk]=""")
P.write_text(s, encoding='utf-8')
print('ok', len(s))
