/* ===== Configurazione, passivi, equipaggiamento, guide, storico (v3, 20/12) ===== */
const GID={'Spark':'spark','Fireball':'fireball','Flame Wall':'flamewall','Unearth':'unearth','Skeletal Arsonist':'arson','Skeletal Warrior':'warrior','Raging Spirits':'rs','Skeletal Cleric':'cleric'};
const RK=[['fuoco','Fuoco'],['freddo','Freddo'],['fulmine','Fulmine'],['caos','Caos']];
let CFG=ls.get('cfg',null)||{}; let DB=null; let view=ls.get('view','piano'); let attoSel=null; let gfil=null; let ptab='cons'; let slotSel=ls.get('slotSel','Ring 2'); let itemTxt=ls.get('itemTxt','');
const num=v=>v===''||v==null||isNaN(Number(String(v).replace(',','.')))?null:Number(String(v).replace(',','.'));
const gemIcon=(gid,sz=48)=>{const i=D.pg?.gemme?.[gid]?.icona;return i?`<img src="${esc(i)}" alt="" width="${sz}" height="${sz}" style="border-radius:8px;border:1px solid #2f5b9c;flex:none">`:`<span style="width:${sz}px;height:${sz}px;border-radius:8px;border:1px solid var(--line);background:#1d2740;flex:none;display:inline-block"></span>`};
/* gemme del build: dall'export, con i valori della configurazione sopra */
function gemList(){return (D.stato?.gruppi_abilita||[]).map(g=>{const m=g.gemme.find(x=>!x.supporto);if(!m||!GID[m.nome])return null;const id=GID[m.nome];const c=CFG.gemme?.[id]||{};
 return {id,nome:m.nome,liv_export:m.livello,liv:c.liv??m.livello,dps:c.dps??null,sup:g.gemme.filter(x=>x.supporto).map(x=>x.nome),pob:D.up0?.attuale?.['dps:'+m.nome]??null}}).filter(Boolean)}
function spiritoLibero(){const tot=CFG.spTot??D.stato?.spirito?.totale;if(tot==null)return {tot:null,usato:null,libero:null,voci:[]};
 const voci=gemList().map(g=>{const p=D.pg?.gemme?.[g.id];const c=p?.spirito_per_livello?.[String(g.liv)];return c?{nome:g.nome,costo:c*(p.servitori||1)}:null}).filter(Boolean);
 const usato=voci.reduce((s,v)=>s+v.costo,0);return {tot,usato,libero:tot-usato,voci}}
/* applica la configurazione ai valori «oggi» e «dopo» del riquadro */
function applyCfg(){if(!D.up0)return;const a0=D.up0.attuale,a={...a0};
 for(const [k,ck] of [['vita','vita'],['es','es']])if(CFG[ck]!=null)a[k]=CFG[ck];
 for(const [k] of RK)if(CFG.res?.[k]!=null)a['res_'+k]=CFG.res[k];
 const sp=spiritoLibero();a.spirito_libero=sp.libero;
 const g={...(D.up0.gioco||{})};gemList().forEach(x=>{if(x.dps!=null)g['dps:'+x.nome]=x.dps});
 D.up.attuale=a;D.up.gioco=g;
 const shift=d=>{const o={...d};for(const k of ['vita','es','res_fuoco','res_freddo','res_fulmine','res_caos'])if(o[k]!=null&&a0[k]!=null)o[k]=o[k]-a0[k]+a[k];o.spirito_libero=a.spirito_libero;return o};
 D.up.fasce.forEach((f,i)=>f.opzioni.forEach((o,j)=>o.dopo=shift(D.up0.fasce[i].opzioni[j].dopo)))}
let saveT=null;
function saveCfg(){CFG.ts=new Date().toISOString();ls.set('cfg',CFG);applyCfg();
 clearTimeout(saveT);saveT=setTimeout(async()=>{const el=$('#cfgSaved');if(!DB){if(el)el.textContent='Salvato su questo dispositivo';return}
  try{await DB.doc('config/attuale').set(JSON.parse(JSON.stringify(CFG)));
   const liv=CFG.liv??D.stato?.personaggio?.livello;if(liv!=null){const gl=gemList();await DB.doc('livelli/'+liv).set({livello:liv,data:new Date().toISOString().slice(0,10),origine:'configurazione',dps:Object.fromEntries(gl.filter(x=>x.dps!=null).map(x=>[x.nome,x.dps])),vita:D.up.attuale.vita,es:D.up.attuale.es,res:Object.fromEntries(RK.map(([k])=>[k,D.up.attuale['res_'+k]])),ts:CFG.ts})}
   if(el)el.textContent='Salvato · '+new Date().toLocaleTimeString('it-IT',{hour:'2-digit',minute:'2-digit'})}catch(e){if(el)el.textContent='Non salvato online: riprova'}},700)}
function refreshAll(){applyCfg();renderPanel();renderUp();renderGemme();renderServ();renderPas();renderEquip();renderTl()}

/* ---------- Configurazione ---------- */
const stepper=(id,v,ph,dec)=>`<div class="num"><button type="button" data-st="${id}" data-d="-1" aria-label="meno">−</button><input id="${id}" inputmode="${dec?'decimal':'numeric'}" value="${v??''}" placeholder="${esc(ph??'')}"><button type="button" data-st="${id}" data-d="1" aria-label="più">+</button></div>`;
function renderCfg(){const st=D.stato||{},p=st.personaggio||{},d=st.difese_effettive||{},sp=spiritoLibero();const rm=resMax();
 const fld=(id,l,v,ph,note)=>`<div class="fld"><label for="${id}">${l}</label>${stepper(id,v,ph)}<span class="pob">${note||'&nbsp;'}</span></div>`;
 $('#config').innerHTML=`<div class="sec-h"><h2 id="cfgH">Configurazione</h2><span class="saved" id="cfgSaved">${CFG.ts?'Salvato · '+esc(new Date(CFG.ts).toLocaleString('it-IT',{day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'})):'Valori dell\'ultimo export PoB2'}</span></div>
 <p class="small mut" style="margin:-6px 0 14px">Copia i numeri dal gioco (pannello personaggio e pannello gemme). Si salvano da soli: li leggo anche io, senza screenshot. Un campo vuoto usa il valore di PoB2, scritto in grigio.</p>
 <div class="cfg-top">${fld('c_liv','Livello',CFG.liv,p.livello,`Export: ${esc(p.livello??'–')}`)}${fld('c_atto','Atto',CFG.atto,st.posizione?.atto,'Cambia fasce e consigli')}${fld('c_vita','Vita',CFG.vita,d.vita,`PoB2 ${esc(d.vita??'–')}`)}${fld('c_es','Energy Shield',CFG.es,d.scudo_energia,`PoB2 ${esc(d.scudo_energia??'–')}`)}${fld('c_sptot','Spirito totale',CFG.spTot,st.spirito?.totale,`PoB2 ${esc(st.spirito?.totale??'–')}`)}${fld('c_punti','Punti passivi liberi',CFG.punti,'','')}
 <div class="fld"><span class="lab">Spirito libero</span><div class="spl" id="spLib" style="color:${sp.libero==null?'var(--mut)':sp.libero<0?'var(--badt)':'var(--okt)'}">${sp.libero??'–'}</div><span class="pob" id="spVoci">${sp.voci.map(v=>`${esc(v.nome)} ${v.costo}`).join(' · ')||'manca il totale'}</span></div></div>
 <h3 style="margin-bottom:8px">Resistenze <span class="cap">· limite ${esc(rm)}%, valori con la penalità dell'atto</span></h3>
 <div class="resg">${RK.map(([k,l])=>{const v=CFG.res?.[k]??d['res_'+k];const ok=v>=rm;return `<div class="fld resf ${ok?'ok':''}" id="rf_${k}"><label for="r_${k}">${l} %</label>${stepper('r_'+k,CFG.res?.[k],d['res_'+k])}<span class="st">${v==null?'':ok?'al limite':`mancano ${rm-v}%`}</span></div>`}).join('')}</div>
 <h3 style="margin-bottom:8px">Gemme <span class="cap">· livello e DPS dal pannello gemme</span></h3>
 <div class="gems">${gemList().map(g=>`<div class="gem">${gemIcon(g.id,56)}<div><div class="nm">${esc(g.nome)}</div><div class="sup">${esc(g.sup.join(' · '))}</div></div>
  <div class="ins"><div><label for="gl_${g.id}">Livello gemma</label>${stepper('gl_'+g.id,CFG.gemme?.[g.id]?.liv,g.liv_export)}</div><div><label for="gd_${g.id}">DPS in gioco</label><div class="num"><input id="gd_${g.id}" inputmode="decimal" placeholder="scrivi qui" value="${g.dps??''}"></div></div></div>
  <div class="dps2"><span>PoB2 <b>${esc(fmt(g.pob))}</b></span><span>In gioco <b id="gv_${g.id}">${g.dps!=null?esc(fmt(g.dps)):'–'}</b></span><span id="gs_${g.id}">${g.dps!=null&&g.pob?'in gioco = PoB2 ×'+esc(fmt(g.dps/g.pob,2)):'vuoto: uso PoB2'}</span></div></div>`).join('')}</div>
 <h3 class="sub">Salva, sposta, riparti</h3>
 <div class="io"><button type="button" class="btn" id="bExp">Esporta (copia)</button><button type="button" class="btn" id="bImp">Importa</button><button type="button" class="btn" id="bReset">Reset ai valori PoB2</button></div><div id="ioBox"></div>
 <h3 class="sub">Guide <span class="cap">· solo le validate alimentano il piano</span></h3><div class="glist" id="glist"></div>
 <form class="addg" id="addg"><input id="ng_nome" placeholder="Nome della guida" aria-label="Nome della guida"><input id="ng_link" placeholder="Link (https://…)" aria-label="Link della guida"><button class="btn">Aggiungi</button></form>
 <p class="small mut" style="margin:6px 0 0">Una guida aggiunta entra IN ATTESA: la leggo al prossimo giro dell'attività pianificata (o quando me lo chiedi) e scrivo il riassunto.</p>`;
 renderGuide()}
function updCfgLive(){const d=D.stato?.difese_effettive||{},rm=resMax();
 for(const [k] of RK){const v=CFG.res?.[k]??d['res_'+k],ok=v>=rm,el=$('#rf_'+k);if(!el)continue;el.classList.toggle('ok',ok);el.querySelector('.st').textContent=v==null?'':ok?'al limite':`mancano ${rm-v}%`}
 gemList().forEach(g=>{const v=$('#gv_'+g.id),s=$('#gs_'+g.id);if(v)v.textContent=g.dps!=null?fmt(g.dps):'–';if(s)s.textContent=g.dps!=null&&g.pob?'in gioco = PoB2 ×'+fmt(g.dps/g.pob,2):'vuoto: uso PoB2'});
 const sp=spiritoLibero(),e=$('#spLib');if(e){e.textContent=sp.libero??'–';e.style.color=sp.libero==null?'var(--mut)':sp.libero<0?'var(--badt)':'var(--okt)';$('#spVoci').textContent=sp.voci.map(v=>`${v.nome} ${v.costo}`).join(' · ')}}
function readField(id){const v=num($('#'+id)?.value);
 if(id==='c_liv')CFG.liv=v;else if(id==='c_atto'){CFG.atto=v;if(v>=1&&v<=6){attoSel=v;renderTl();renderUp();renderAtti()}}else if(id==='c_vita')CFG.vita=v;else if(id==='c_es')CFG.es=v;else if(id==='c_sptot')CFG.spTot=v;else if(id==='c_punti')CFG.punti=v;
 else if(id.startsWith('r_')){CFG.res={...CFG.res,[id.slice(2)]:v}}
 else if(id.startsWith('gl_')||id.startsWith('gd_')){const g=id.slice(3);CFG.gemme={...CFG.gemme,[g]:{...(CFG.gemme?.[g]||{}),[id.startsWith('gl_')?'liv':'dps']:v}}}
 saveCfg();updCfgLive();renderPanel();renderEquip()}

/* ---------- Guide ---------- */
const GSTATO={VALIDATA:'c-ok','IN ATTESA':'c-wait',RIFIUTATA:'c-bad',SCADUTA:'c-verif'};
let decisioniApp={}, guideNuove=[], notaGuida=null;
function guideElenco(){const F=Object.values(D.fonti||{}).filter(f=>/guida|video|tier/i.test(f.tipo||''));
 return F.map(f=>({...f,stato:decisioniApp[f.id]?.stato||f.stato})).concat(guideNuove.map(g=>({id:g.id,titolo:g.nome,autore:'',link:g.link,stato:'IN ATTESA',sintesi:'Aggiunta da te: riassunto in arrivo.'})))}
function renderGuide(){const L=guideElenco().sort((a,b)=>({VALIDATA:0,'IN ATTESA':1,SCADUTA:2,RIFIUTATA:3}[a.stato]??4)-({VALIDATA:0,'IN ATTESA':1,SCADUTA:2,RIFIUTATA:3}[b.stato]??4));const el=$('#glist');if(!el)return;
 el.innerHTML=L.map(g=>`<div class="gd"><div><b>${/^https:\/\//.test(g.link||'')?`<a href="${esc(g.link)}" target="_blank" rel="noopener">${esc(g.titolo)}</a>`:esc(g.titolo)}</b> <span class="small mut">· ${esc(g.autore&&!/^non /.test(g.autore)?g.autore:g.sito||'')}</span> <span class="chip ${GSTATO[g.stato]||'c-off'}">${esc(g.stato)}</span>${g.uso==='alternativa'?' <span class="chip c-alt">alternativa</span>':''}</div>
 <div class="act">${g.stato!=='VALIDATA'?`<button type="button" class="ok" data-gv="${esc(g.id)}">Valida</button>`:''}${g.stato!=='RIFIUTATA'?`<button type="button" class="no" data-gr="${esc(g.id)}">Rifiuta</button>`:''}</div>
 <div class="sum">${esc((g.sintesi||'').slice(0,170))}${(g.sintesi||'').length>170?'…':''}</div>
 ${notaGuida===g.id?`<div class="note">Validata. Per farla entrare nel piano scrivimi in chat: <b>«aggiorna il piano con ${esc(g.titolo)}»</b> <button type="button" class="btn" data-copy="aggiorna il piano con ${esc(g.titolo)}" style="min-height:36px">Copia</button></div>`:''}</div>`).join('')}
async function decidi(id,stato){const ts=Date.now();decisioniApp[id]={stato,ts};notaGuida=stato==='VALIDATA'?id:null;renderGuide();
 if(DB){try{await DB.doc(`decisioni/${ts}-${id}`).set({id_fonte:id,stato,motivo:'Deciso dall\'app',data:new Date().toISOString(),canale:'app',ts})}catch(e){}}}

/* ---------- Passivi ---------- */
const nodeImg=(n,sz)=>n?.icona?`<img src="${esc(n.icona)}" alt="" width="${sz}" height="${sz}" style="border-radius:50%;border:${n.tipo==='Notable'?3:2}px solid ${n.tipo==='missione'?'#7fd18b':'#b08550'};flex:none">`:`<span style="width:${sz}px;height:${sz}px;border-radius:50%;border:2px solid ${n?.tipo==='missione'?'#7fd18b':'#b08550'};background:#1a1714;display:inline-block;flex:none"></span>`;
function renderPas(){const P=D.pas;const el=$('#passivi');if(!P){el.hidden=true;return}
 const opzById=id=>{for(const f of D.up?.fasce||[])for(const o of f.opzioni)if(o.id===id)return o;return null};
 const body=ptab==='cons'?`<p class="small mut" style="margin:0 0 12px">Per i prossimi punti, calcolati con PoB2 sul tuo albero. Tocca una scheda per il prima → dopo. <span class="chip c-verif">DA VERIFICARE</span></p><div class="plist">${P.consigliati.map(c=>{const o=opzById(c.opzione);const g=o?gain(o):null;const last=c.nodi[c.nodi.length-1];
  return `<button type="button" class="pcard" aria-pressed="${sel===c.opzione}" data-o="${esc(c.opzione)}">${nodeImg(last,52)}<b>${esc(c.titolo)}</b><span class="side"><span class="small mut">${c.punti?esc(c.punti)+' punt'+(c.punti>1?'i':'o'):''}</span></span><span class="stats">${esc((last?.stats||[]).join(' · ')||c.descrizione)}${c.nodi.length>1?`<br><span class="mut">Percorso: ${esc(c.nodi.map(n=>n.nome).join(' → '))}</span>`:''}</span><span class="gain ${g?'':'z'}">${esc(g||'nessun effetto su DPS e difese misurate')}</span></button>${sel===c.opzione?'<div class="box pp" style="padding:12px"></div>':''}`}).join('')}</div>`
 :`<p class="small mut" style="margin:0 0 6px">Raggruppati per effetto, con il totale del gruppo. Bordo spesso = Notable, verde = ricompensa missione.</p>${P.gruppi.map((g,i)=>`<details class="grp"${i<2?' open':''}><summary>${nodeImg(g.nodi[0],30)}${esc(g.nome)} <span class="chip c-off">${g.nodi.length}</span><span class="tot">${esc(g.totale.join(' · '))}</span></summary>${g.nodi.map(n=>`<div class="prow">${nodeImg(n,34)}<span class="t"><b>${esc(n.nome)}</b><span>${esc(n.stats.join(' · '))}</span></span>${n.tipo==='Notable'?'<span class="chip c-fire">Notable</span>':n.tipo==='missione'?'<span class="chip c-ok">missione</span>':''}</div>`).join('')}</details>`).join('')}`;
 el.innerHTML=`<div class="sec-h"><h2 id="pasH">Passivi</h2><span class="small mut">${esc(P.presi)} presi${CFG.punti!=null?` · ${esc(CFG.punti)} da spendere`:''}</span></div>
 <div class="tabs" role="tablist"><button type="button" class="tab" role="tab" aria-selected="${ptab==='cons'}" data-pt="cons">Consigliati</button><button type="button" class="tab" role="tab" aria-selected="${ptab==='presi'}" data-pt="presi">Presi (${esc(P.presi)})</button></div>${body}
 <p class="small mut" style="margin:10px 0 0">${esc(P.origine)}</p>`;
 const pp=el.querySelector('.pp');if(pp)pp.innerHTML=panelHtml()}

/* ---------- Storico per livello ---------- */
let livelliDb={};
function renderSto(){const base=(D.sl?.righe||[]);const m=new Map(base.map(r=>[r.livello,r]));Object.values(livelliDb).forEach(r=>m.set(r.livello,r));
 const R=[...m.values()].sort((a,b)=>b.livello-a.livello);const rm=resMax();const COL=['Spark','Fireball','Flame Wall','Unearth'];
 const dp=(r,k)=>r.dps?.[k]!=null?esc(fmt(r.dps[k],1)):r.dps_pob2?.[k]!=null?`<span class="mut">PoB2 ${esc(fmt(r.dps_pob2[k],1))}</span>`:'<span class="mut">–</span>';
 const rc=v=>v==null?'<span class="mut">–</span>':`<span style="color:${v>=rm?'var(--okt)':'var(--badt)'}">${esc(v)}</span>`;
 $('#storico').innerHTML=`<div class="sec-h"><h2>Storico per livello</h2><span class="small mut">una riga per livello, salvata quando cambi la configurazione</span></div>
 <table class="stack"><thead><tr><th scope="col">Liv.</th><th scope="col">Data</th>${COL.map(c=>`<th scope="col">${c}</th>`).join('')}<th scope="col">Vita</th><th scope="col">ES</th><th scope="col">Res F/C/L/Caos</th><th scope="col">Da</th></tr></thead><tbody>
 ${R.map(r=>`<tr><th scope="row" data-l="Liv.">${esc(r.livello)}</th><td data-l="Data">${esc((r.data||'').split('-').reverse().slice(0,2).join('/'))}</td>${COL.map(c=>`<td data-l="${c}">${dp(r,c)}</td>`).join('')}<td data-l="Vita">${esc(r.vita??'–')}</td><td data-l="ES">${esc(r.es??'–')}</td><td data-l="Res F/C/L/Caos">${RK.map(([k])=>rc(r.res?.[k])).join(' / ')}</td><td data-l="Da" class="small mut">${esc(r.origine||'')}</td></tr>`).join('')}</tbody></table>
 <p class="small mut" style="margin:10px 0 0">${esc(D.sl?.nota||'')} In grigio i DPS solo PoB2.</p>`}

/* ---------- Equipaggiamento ---------- */
function parseItem(t){const v={};const add=(k,n)=>v[k]=(v[k]||0)+n;
 for(const line of String(t).split('\n')){let m;
  if(m=line.match(/([+-]\d+)% to all Elemental Resistances/i))['fuoco','freddo','fulmine'].forEach(k=>add(k,+m[1]));
  else if(m=line.match(/([+-]\d+)% to (Fire|Cold|Lightning|Chaos) Resistance/i))add({fire:'fuoco',cold:'freddo',lightning:'fulmine',chaos:'caos'}[m[2].toLowerCase()],+m[1]);
  else if(m=line.match(/([+-]\d+) to maximum Life/i))add('vita',+m[1]);
  else if(m=line.match(/([+-]\d+) to maximum Energy Shield/i))add('es',+m[1]);
  else if(m=line.match(/^Energy Shield: (\d+)/i))add('es_base',+m[1]);
  else if(m=line.match(/([+-]\d+) to Spirit/i))add('spirito',+m[1])}
 return v}
function itemOpt(){const s=(D.eq?.slot||[]).find(x=>x.k===slotSel);if(!s||!itemTxt.trim())return null;const nv=parseItem(itemTxt),a=D.up.attuale,o=s.valori;const dopo={...a};
 RK.forEach(([k])=>{if(a['res_'+k]!=null)dopo['res_'+k]=a['res_'+k]-(o[k]||0)+(nv[k]||0)});
 if(a.vita!=null)dopo.vita=a.vita-(o.vita||0)+(nv.vita||0);if(a.es!=null)dopo.es=a.es-(o.es||0)+(nv.es||0);
 return {id:'__item',titolo:`Oggetto incollato al posto di ${s.slot}`,dopo,nv,nota:'ES solo dai valori piatti: l\'ES base del pezzo cambia con le % del tuo albero.'}}
const TAG=[['fuoco','f','F'],['freddo','c','C'],['fulmine','l','L'],['caos','x','Caos'],['vita','h','Vita'],['es','e','ES'],['es_base','e','ES base'],['spirito','s','Spirito']];
const tagsOf=v=>TAG.filter(([k])=>v?.[k]).map(([k,c,l])=>`<span class="${c}">${l} ${['fuoco','freddo','fulmine','caos'].includes(k)?v[k]+'%':'+'+v[k]}</span>`).join('')||'<span class="z">niente res, vita o ES</span>';
function renderEquip(){const E=D.eq;if(!E)return;const a=D.up?.attuale||{},rm=resMax();
 const cerca=s=>{const p=(E.per_slot||[]).find(x=>x.slot.toLowerCase().startsWith(s.slot.toLowerCase().replace(/ \d$/,'').slice(0,5)));return p?.cerca};
 const io=itemOpt();
 $('#equip').innerHTML=`<div class="sec-h"><h2>Equipaggiamento</h2><span class="small mut">cosa manca, da dove viene, valuta un oggetto</span></div>
 <h3 style="font-size:15px;margin-bottom:8px">Quanto manca al ${esc(rm)}%</h3>
 <div class="need">${RK.map(([k,n])=>{const v=a['res_'+k];const m=v==null?null:rm-v;return `<div><b style="color:${m==null?'var(--mut)':m>0?'var(--badt)':'var(--okt)'}">${m==null?'–':m>0?'−'+esc(m)+'%':'ok'}</b>${n} ${v!=null?`<span class="mut">(${esc(v)}%)</span>`:''}</div>`}).join('')}</div>
 <h3 style="font-size:15px;margin-bottom:8px">Da dove vengono <span class="cap">· dall'export PoB2, tocca uno slot per confrontare</span></h3>
 <div class="slots">${(E.slot||[]).map(s=>`<button type="button" class="slot ${s.k===slotSel?'sel':''}" data-slot="${esc(s.k)}"><b>${esc(s.slot)}</b><span class="nm">${esc(s.nome)}</span><span class="v">${tagsOf(s.valori)}</span>${cerca(s)?`<span class="cerca">Cerca: ${esc(cerca(s))}</span>`:''}</button>`).join('')}</div>
 <p class="small mut" style="margin:-4px 0 14px">${esc(E.slot_nota||'')}</p>
 <h3 style="font-size:15px;margin-bottom:8px">Valuta un oggetto</h3>
 <div class="val"><div><label class="small mut" for="itxt">Incolla il testo dell'oggetto (in gioco: passaci sopra e premi Ctrl+C)</label><textarea id="itxt" placeholder="Item Class: Rings&#10;Rarity: Rare&#10;…&#10;+34 to maximum Life&#10;+21% to Lightning Resistance">${esc(itemTxt)}</textarea></div>
 <div><label class="small mut" for="islot">Al posto di</label><select id="islot">${(E.slot||[]).map(s=>`<option value="${esc(s.k)}"${s.k===slotSel?' selected':''}>${esc(s.slot)} · ${esc(s.nome)}</option>`).join('')}</select>
 <div class="small" style="margin-top:10px">Letto: <span class="v" id="itLetto">${io?tagsOf(io.nv):'<span class="z">incolla un oggetto</span>'}</span></div>
 <button type="button" class="btn" data-o="__item" aria-pressed="${sel==='__item'}" style="margin-top:10px;width:100%"${io?'':' disabled'}>Mostra prima → dopo nel riquadro</button>
 ${sel==='__item'&&io?'<div class="box pp" style="padding:12px;margin-top:8px"></div>':''}</div></div>
 <h3 style="font-size:15px;margin:16px 0 4px">Priorità dalle guide</h3>
 ${E.priorita.map(p=>`<div class="step"><div class="t">${esc(p.testo)}<div class="small mut">${esc(p.perche)}</div><div>${srcLine(p.fonti)}</div></div><div class="tags">${tags(p)}</div></div>`).join('')}`;
 const pp=$('#equip .pp');if(pp)pp.innerHTML=panelHtml()}

/* ---------- Viste ---------- */
function renderView(){document.querySelectorAll('.vtab').forEach(t=>t.setAttribute('aria-selected',t.dataset.v===view));document.body.dataset.view=view;ls.set('view',view)}
function cfgJson(){return JSON.stringify({schema:'config/v1',esportato:new Date().toISOString(),...CFG},null,1)}

async function initDb(){try{if(!window.claude?.use)return;const db=await window.claude.use('db');if(!db)return;DB=db;
 const s=await db.doc('config/attuale').get();if(s.exists){const c=s.data();if(!CFG.ts||(c.ts&&c.ts>CFG.ts)){CFG=JSON.parse(JSON.stringify(c));ls.set('cfg',CFG);attoSel=CFG.atto??attoSel;renderCfg();refreshAll();renderAtti()}}
 else if(CFG.ts){db.doc('config/attuale').set(JSON.parse(JSON.stringify(CFG))).catch(()=>{})}
 const L=await db.collection('livelli').get();L.docs.forEach(d=>{const r=d.data();livelliDb[r.livello]=r});renderSto();
 const Dd=await db.collection('decisioni').get();Dd.docs.map(d=>d.data()).sort((a,b)=>(a.ts||0)-(b.ts||0)).forEach(d=>{decisioniApp[d.id_fonte]={stato:d.stato,ts:d.ts}});
 const G=await db.collection('guide_nuove').get();guideNuove=G.docs.map(d=>d.data());renderGuide();
}catch(e){}}
