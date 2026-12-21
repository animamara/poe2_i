"""Applica la v3 (configurazione, passivi, storico, guide, equipaggiamento) ad app/index.html. Da eseguire una volta."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
P = ROOT / 'app' / 'index.html'
SRC = Path(__file__).resolve().parent
s = P.read_text(encoding='utf-8')

def rep(a, b):
    global s
    if s.count(a) != 1:
        sys.exit(f'trovato {s.count(a)} volte: {a[:90]}')
    s = s.replace(a, b)

# CSS
rep('</style>', (SRC / 'v3.css').read_text(encoding='utf-8') + '</style>')
# HTML: viste e sezioni
rep(''' <nav class="box tl" id="tl"''', ''' <div class="views" role="tablist" aria-label="Vista"><button type="button" class="vtab" role="tab" data-v="piano">Piano</button><button type="button" class="vtab" role="tab" data-v="conf">Configurazione</button><button type="button" class="vtab" role="tab" data-v="storico">Storico per livello</button></div>
 <nav class="box tl" id="tl"''')
rep('''   <section class="box" id="upgrade" aria-labelledby="upH"></section>
   <section class="box" id="gemme"></section>
   <section class="box" id="serv"></section>
   <section class="box" id="atti"></section>
   <section class="box" id="equip"></section>''', '''   <section class="box v-piano" id="upgrade" aria-labelledby="upH"></section>
   <section class="box v-piano" id="passivi" aria-labelledby="pasH"></section>
   <section class="box v-piano" id="gemme"></section>
   <section class="box v-piano" id="serv"></section>
   <section class="box v-piano" id="atti"></section>
   <section class="box v-piano" id="equip"></section>
   <section class="box v-conf" id="config" aria-labelledby="cfgH"></section>
   <section class="box v-storico" id="storico"></section>''')

# opzione selezionata: in tutte le fasce, oppure l'oggetto incollato
rep("function opt(){const f=D.up?.fasce[fascia];return f&&f.opzioni.find(o=>o.id===sel)||null}",
    "function opt(){if(sel==='__item')return itemOpt();for(const f of D.up?.fasce||[]){const o=f.opzioni.find(o=>o.id===sel);if(o)return o}return null}")
# riquadro: nota dell'opzione
rep("""${o?`<div class="cap">Con «${esc(o.titolo)}»</div><div class="small mut" style="margin:2px 0 10px">prima · dopo · differenza</div>`""",
    """${o?`<div class="cap">Con «${esc(o.titolo)}»</div><div class="small mut" style="margin:2px 0 10px">prima · dopo · differenza</div>${o.id==='__item'?`<div class="small" style="color:var(--warn);margin-bottom:8px">${esc(o.nota)}</div>`:''}`""")
# Spirito libero: ora calcolato
rep("""<span class="b mut" style="font-weight:500">${k==='spirito_libero'?'manca: serve screenshot':'non nel build'}</span>""",
    """<span class="b mut" style="font-weight:500">${k==='spirito_libero'?'manca lo Spirito totale':'non nel build'}</span>""")

# Cosa migliorare: fasce dell'atto scelto + togli/aggiungi
rep(""" const f=U.fasce[fascia]||U.fasce[0];
 $('#upgrade').innerHTML=`<div class="sec-h"><h2 id="upH">Cosa migliorare</h2><span class="small mut">Dal tuo build attuale: gemme, supporti, passivi</span></div>
 <div class="tabs" role="tablist">${U.fasce.map((x,i)=>`<button class="tab" role="tab" aria-selected="${i===fascia}" data-f="${i}">Liv. ${esc(x.livelli)}</button>`).join('')}</div>""",
""" const ids=U.fasce.map((x,i)=>i).filter(i=>U.fasce[i].atto==null||U.fasce[i].atto===attoSel);
 const nomeAtto=(D.piano?.fasi||[])[attoSel-1]?.nome||'';
 if(!ids.length){$('#upgrade').innerHTML=`<div class="sec-h"><h2 id="upH">Cosa migliorare</h2><span class="small mut">${esc(nomeAtto)}</span></div><p class="mut">Nessuna fascia di livello calcolata per ${esc(nomeAtto)}: la preparo quando ci arrivi, con un nuovo export PoB2.</p>`;renderPanel();return}
 if(!ids.includes(fascia))fascia=ids[0];
 const f=U.fasce[fascia];
 const scambio=(x,cls)=>{const o=x.opzione?opt2(x.opzione):null;const g=o?gain(o):null;return `<button type="button" class="it"${o?` data-o="${esc(o.id)}" aria-pressed="${o.id===sel}"`:' disabled style="cursor:default"'}>${gemIcon(x.gemma,40)}<b>${esc(x.titolo)}</b><span class="s">${esc(x.testo)}</span><span class="${g?'g':'w'}">${esc(g||'Effetto non ancora calcolato con PoB2')}</span><span class="s" style="grid-column:2">${srcLine(x.fonti)} <span class="chip ${affChip(x.affidabilita)}">${esc(x.affidabilita)}</span>${x.pre_1_0?' <span class="chip c-pre">PRE_1.0</span>':''}</span></button>`};
 $('#upgrade').innerHTML=`<div class="sec-h"><h2 id="upH">Cosa migliorare</h2><span class="small mut">${esc(nomeAtto)} · dal tuo build attuale</span></div>
 <div class="tabs" role="tablist">${ids.map(i=>`<button class="tab" role="tab" aria-selected="${i===fascia}" data-f="${i}">Liv. ${esc(U.fasce[i].livelli)}</button>`).join('')}</div>
 ${U.atto_nota?`<p class="small mut" style="margin:-4px 0 10px">${esc(U.atto_nota)}</p>`:''}
 <div class="swap"><div class="col out"><h3>Gemme da togliere o sostituire <span class="chip c-bad">${(f.togli||[]).length}</span></h3>${(f.togli||[]).map(scambio).join('')||'<p class="small mut" style="margin:0">Niente da togliere in questa fascia.</p>'}</div>
 <div class="col in"><h3>Gemme da aggiungere <span class="chip c-ok">${(f.aggiungi||[]).length}</span></h3>${(f.aggiungi||[]).map(scambio).join('')||'<p class="small mut" style="margin:0">Le guide validate non aggiungono gemme in questa fascia.</p>'}</div></div>""")
rep("function opt(){", "function opt2(id){for(const f of D.up?.fasce||[]){const o=f.opzioni.find(o=>o.id===id);if(o)return o}return null}\nfunction opt(){")

# Consigli per atto: apri l'atto scelto, filtro per guida
rep(""" $('#atti').innerHTML=`<div class="sec-h"><h2>Consigli per atto</h2><span class="small mut">Dalle guide validate</span></div>
 ${P.fasi.map(f=>`<details class="fase" id="fase-${esc(f.id)}" ${f.stato==='corrente'?'open':''}>""",
""" const fsel=P.fasi[attoSel-1];const usate=[...new Set((fsel?.passi||[]).flatMap(p=>p.fonti||[]))];
 const sname=id=>{const f=D.fonti?.[id];return f?(f.autore&&!/^non /.test(f.autore)?f.autore:f.sito):id};
 $('#atti').innerHTML=`<div class="sec-h"><h2>Consigli per atto</h2><span class="small mut">Dalle guide validate</span></div>
 ${usate.length>1?`<div class="gf" aria-label="Evidenzia i consigli di una guida"><span class="small mut" style="align-self:center">Evidenzia:</span><button type="button" aria-pressed="${!gfil}" data-gf="">Tutte</button>${usate.map(id=>`<button type="button" aria-pressed="${gfil===id}" data-gf="${esc(id)}">${esc(sname(id))}</button>`).join('')}</div>`:''}
 ${P.fasi.map((f,fi)=>`<details class="fase" id="fase-${esc(f.id)}" ${fi===attoSel-1?'open':''}>""")
rep("""${f.passi.map(p=>`<div class="step"><div class="t">""", """${f.passi.map(p=>`<div class="step${fi===attoSel-1&&gfil?((p.fonti||[]).includes(gfil)?' hit':' dim'):''}"><div class="t">""")

# Linea atti: «sei qui» dalla configurazione, atto scelto evidenziato
rep(""" const ci=Math.max(0,fasi.findIndex(f=>f.stato==='corrente'));""", """ const ci=CFG.atto>=1&&CFG.atto<=fasi.length?CFG.atto-1:Math.max(0,fasi.findIndex(f=>f.stato==='corrente'));""")
rep("""class="${c}"${i===ci?' aria-current="step"':''}>""", """class="${c}${i===attoSel-1?' sel':''}"${i===ci?' aria-current="step"':''} aria-pressed="${i===attoSel-1}">""")

# Nuove funzioni
rep("function renderAll(){", (SRC / 'nuovo.js').read_text(encoding='utf-8') + "\nfunction renderAll(){")
rep(""" renderTl();renderUp();renderGemme();renderServ();renderAtti();renderEquip();""",
    """ renderTl();renderUp();renderPas();renderGemme();renderServ();renderAtti();renderEquip();renderCfg();renderSto();renderView();""")
rep("""$('#title').innerHTML=`${esc(p.nome||'Eliha')} <span>· ${esc(p.classe||'')} liv. ${esc(p.livello??'?')}${pos.atto!=null?' · Atto '+esc(pos.atto):''}</span>`;""",
    """const lv=CFG.liv??p.livello, at=CFG.atto??pos.atto;$('#title').innerHTML=`${esc(p.nome||'Eliha')} <span>· ${esc(p.classe||'')} liv. ${esc(lv??'?')}${at!=null?' · Atto '+esc(at):''}</span>`;""")

# Clic: atti, viste, passivi, guide, equipaggiamento, configurazione
rep("""document.addEventListener('click',ev=>{const a=ev.target.closest('a[data-fase]');""",
"""document.addEventListener('click',ev=>{const q=x=>ev.target.closest(x);let x;
 if(x=q('.vtab')){view=x.dataset.v;renderView();scrollTo({top:0});return}
 if(x=q('[data-st]')){const i=$('#'+x.dataset.st);i.value=(num(i.value)??num(i.placeholder)??0)+Number(x.dataset.d);readField(i.id);return}
 if(x=q('[data-pt]')){ptab=x.dataset.pt;renderPas();return}
 if(x=q('[data-gf]')){gfil=x.dataset.gf||null;renderAtti();return}
 if(x=q('[data-gv]')){decidi(x.dataset.gv,'VALIDATA');return}
 if(x=q('[data-gr]')){decidi(x.dataset.gr,'RIFIUTATA');return}
 if(x=q('[data-copy]')){const t=x.dataset.copy;navigator.clipboard?.writeText(t).then(()=>x.textContent='Copiato',()=>x.textContent='Seleziona e copia');return}
 if(x=q('[data-slot]')){slotSel=x.dataset.slot;ls.set('slotSel',slotSel);renderEquip();if(sel==='__item')renderPanel();return}
 if(q('#bExp')){const j=cfgJson();$('#ioBox').innerHTML=`<p class="small mut">Copiato negli appunti: incollalo in chat o tienilo come file.</p><textarea readonly>${esc(j)}</textarea>`;navigator.clipboard?.writeText(j).catch(()=>{});return}
 if(q('#bImp')){$('#ioBox').innerHTML=`<p class="small mut">Incolla una configurazione esportata, oppure scegli il file.</p><textarea id="impTxt" placeholder='{"schema":"config/v1", …}'></textarea><div class="io" style="margin-top:6px"><input type="file" id="impFile" accept=".json,.txt" aria-label="File da importare"><button type="button" class="btn" id="bImpOk">Importa</button></div><p class="small" id="impMsg"></p>`;return}
 if(q('#bImpOk')){try{const c=JSON.parse($('#impTxt').value);if(c.schema!=='config/v1')throw 0;delete c.schema;delete c.esportato;CFG=c;saveCfg();renderCfg();refreshAll();renderAtti();$('#ioBox').innerHTML='<p class="small" style="color:var(--okt)">Configurazione importata.</p>'}catch(e){$('#impMsg').textContent='Formato non riconosciuto: serve un testo esportato da qui.';$('#impMsg').style.color='var(--badt)'}return}
 if(q('#bReset')){$('#ioBox').innerHTML=`<div class="note" style="background:#4a1d1a;color:#ffd6d2">Riporto tutti i campi ai valori dell'ultimo export PoB2? Lo storico resta. <button type="button" class="btn" id="bResetOk" style="min-height:36px">Sì, reset</button><button type="button" class="btn" id="bResetNo" style="min-height:36px">Annulla</button></div>`;return}
 if(q('#bResetNo')){$('#ioBox').innerHTML='';return}
 if(q('#bResetOk')){CFG={};saveCfg();renderCfg();refreshAll();renderAtti();$('#ioBox').innerHTML='<p class="small" style="color:var(--okt)">Fatto: valori dell\\'ultimo export PoB2.</p>';return}
 const a=ev.target.closest('a[data-fase]');""")
# clic su un atto: lo sceglie (fasce + consigli)
rep(""" if(a){ev.preventDefault();if($('#atti').classList.contains('collapsed'))setColl($('#atti'),false);""",
    """ if(a){ev.preventDefault();attoSel=(D.piano?.fasi||[]).findIndex(f=>f.id===a.dataset.fase)+1;gfil=null;sel=null;renderTl();renderUp();renderAtti();renderPanel();return}
 if(false){""")
# clic su un'opzione: aggiorna anche passivi ed equipaggiamento
rep("""  document.querySelectorAll('.opt').forEach(b=>b.setAttribute('aria-pressed',b.dataset.o===sel));renderPanel();""",
    """  document.querySelectorAll('.opt,.it[data-o]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.o===sel));renderPanel();renderPas();renderEquip();""")
rep(""" else if(t.dataset.clr){sel=null;ls.set('sel',null);document.querySelectorAll('.opt').forEach(b=>b.setAttribute('aria-pressed','false'));renderPanel()}""",
    """ else if(t.dataset.clr){sel=null;ls.set('sel',null);document.querySelectorAll('.opt,.it[data-o]').forEach(b=>b.setAttribute('aria-pressed','false'));renderPanel();renderPas();renderEquip()}""")
rep("if(sel&&matchMedia('(max-width:760px)').matches)$('#inl')","if(sel&&t.closest('#upgrade')&&matchMedia('(max-width:760px)').matches)$('#inl')")
rep("i.classList.toggle('on',!!opt())}}","i.classList.toggle('on',!!opt()&&!!D.up?.fasce[fascia]?.opzioni.some(o=>o.id===sel))}}")
rep("const i=$('#inl');if(i){i.innerHTML=opt()?panelHtml():'';","const i=$('#inl');if(i){i.innerHTML=opt()&&D.up?.fasce[fascia]?.opzioni.some(o=>o.id===sel)?panelHtml():'';")
# input dei campi
rep("""function setBg(on){""", """document.addEventListener('input',ev=>{const t=ev.target;if(t.closest('#config')&&t.id&&/^(c_|r_|gl_|gd_)/.test(t.id))readField(t.id);
 if(t.id==='itxt'){itemTxt=t.value;ls.set('itemTxt',itemTxt);const io=itemOpt();$('#itLetto').innerHTML=io?tagsOf(io.nv):'<span class="z">incolla un oggetto</span>';const b=$('#equip [data-o="__item"]');if(b)b.disabled=!io;if(sel==='__item')renderPanel()}});
document.addEventListener('change',ev=>{const t=ev.target;if(t.id==='islot'){slotSel=t.value;ls.set('slotSel',slotSel);renderEquip();if(sel==='__item')renderPanel()}
 if(t.id==='impFile'&&t.files?.[0]){t.files[0].text().then(x=>{$('#impTxt').value=x})}});
document.addEventListener('submit',async ev=>{if(ev.target.id!=='addg')return;ev.preventDefault();const n=$('#ng_nome').value.trim(),l=$('#ng_link').value.trim();if(!n)return;
 const g={id:'nuova-'+Date.now(),nome:n,link:/^https:\\/\\//.test(l)?l:'',data:new Date().toISOString()};guideNuove.push(g);$('#ng_nome').value='';$('#ng_link').value='';renderGuide();
 if(DB){try{await DB.doc('guide_nuove/'+g.id).set(g)}catch(e){}}});
function setBg(on){""")
# caricamento dati
rep(""" const [st,up,pi,eq,fo,sv,ge]=await Promise.all(['stato','upgrade','piano','equipaggiamento','fonti','servitori','gemme'].map(get));D.serv=sv;D.gemme=ge;""",
    """ const [st,up,pi,eq,fo,sv,ge,pa,pg,sl]=await Promise.all(['stato','upgrade','piano','equipaggiamento','fonti','servitori','gemme','passivi','pob2_gemme','storico_livelli'].map(get));D.serv=sv;D.gemme=ge;D.pas=pa;D.pg=pg;D.sl=sl;
 D.up0=up?JSON.parse(JSON.stringify(up)):null;""")
rep(""" if(up&&fascia>=up.fasce.length)fascia=0;
 renderAll();""", """ if(up&&fascia>=up.fasce.length)fascia=0;
 attoSel=CFG.atto??st?.posizione?.atto??Math.max(1,(pi?.fasi||[]).findIndex(f=>f.stato==='corrente')+1);
 applyCfg();renderAll();initDb();""")

P.write_text(s, encoding='utf-8')
print('ok', len(s))
