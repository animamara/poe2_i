/* ===== Consulta (Giuseppe 23/12): cerco un incantesimo, un servitore, uno spettro o un supporto e vedo cosa dicono le 4 guide per livello, accanto al calcolo PoB2 ===== */
let cnQ='',cnSel=null,cnFas=null,cnIdx=null;
const cnGruppi=[['incantesimi','Incantesimi'],['servitori','Servitori'],['spiriti','Spettri e gemme Spirito']];
const cnLiv=()=>CFG.liv??D.stato?.personaggio?.livello??1;
const cnSup=id=>D.cpSup?.[id]||null;
/* livello del personaggio richiesto dai livelli 1-14 della gemma (PoB2) */
const CNREQ=[0,0,3,6,10,14,18,22,26,31,36,41,46,52,58];
const cnGemMax=liv=>{let g=1;CNREQ.forEach((r,i)=>{if(i&&r<=liv)g=i});return g};
function cnIndice(){if(cnIdx)return cnIdx;const M=new Map(),sp=D.spe?.spettri||[];
 const metti=(key,x)=>{const o=M.get(key);if(o)Object.assign(o,x);else M.set(key,{key,...x})};
 gwCat().forEach(g=>g.sup?metti('u:'+g.id,{nome:g.nome,tipo:'supporto',cat:g}):metti('g:'+g.nome,{nome:g.nome,tipo:/^Skeletal |^Raise Zombie|^Raging Spirits|^Ravenous Swarm/.test(g.nome)||g.servitore?'servitore':TAGIT[g.tipo]||'abilità',cat:g}));
 sp.forEach(r=>metti('s:'+r.id,{nome:r.nome,tipo:'spettro',sp:r}));
 (D.cg?.voci||[]).forEach(v=>metti(v.k||'v:'+v.nome,{nome:v.nome,v,...(M.has(v.k)?{}:{tipo:v.gruppo==='servitori'?'servitore':'incantesimo'})}));
 for(const k in D.cp?.voci||{})if(!M.has(k))metti(k,{nome:k.slice(2),tipo:'servitore'});
 for(const o of M.values()){o.p=D.cp?.voci?.[o.key]||null;o.t=spNorm([o.nome,o.v?.alias||'',o.tipo,o.v?.ruolo.testo||'',...(o.cat?gwTag(o.cat):[]),...(o.sp?[...o.sp.dove.map(spDove),tipoSp(o.sp)]:[])].join(' | '))}
 return cnIdx=M}
/* verdetto delle guide a un certo livello; «non consigliato» solo se lo scrive una guida */
function cnVerd(o,liv){if(o.tipo==='supporto')return'';const R=o.v?.righe;if(!R?.length){const n=o.sp&&cnNota(o).some(x=>x.v==='lascia');return n?'<span class="chip c-bad">Non consigliato</span>':'<span class="chip c-off">Non citato dalle guide</span>'}
 const Q=R.filter(r=>r.da<=liv&&liv<=r.a),u=Q.some(r=>r.v==='usa'),l=Q.some(r=>r.v==='lascia');
 if(u&&l)return'<span class="chip c-verif">Guide divise</span>';if(u)return'<span class="chip c-ok">Consigliato al tuo livello</span>';if(l)return'<span class="chip c-bad">Non consigliato al tuo livello</span>';
 const fut=R.filter(r=>r.v==='usa'&&r.da>liv).map(r=>r.da),pas=R.filter(r=>r.v==='usa'&&r.a<liv).map(r=>r.a);
 return fut.length?`<span class="chip c-guida">Più avanti, dal liv. ${Math.min(...fut)}</span>`:pas.length?`<span class="chip c-off">Solo fino al liv. ${Math.max(...pas)}</span>`:'<span class="chip c-off">Citato, senza consiglio</span>'}
const cnNota=o=>!o.sp?[]:(D.cg?.note_spettri||[]).filter(n=>n.se?o.sp.ruolo.includes(n.se):n.nome===o.sp.nome&&n.tranne!==o.sp.id);
const cnBtn=(key,t)=>`<button type="button" class="ap-link cnn" data-cn="${esc(key)}">${esc(t)}</button>`;
const cnPct=(v,b)=>{if(!b||v==null)return'';const p=(v/b-1)*100;return Math.abs(p)<.5?'':`<b class="${p>0?'up':'dn'}">${p>0?'+':'−'}${esc(fmt(Math.abs(p),0))}%</b>`};
/* effetto di un supporto, da solo, sul DPS della voce */
const cnEff=(p,id)=>{const s=p?.sup.find(x=>x[0]===id);return s?cnPct(s[1]??0,p.dps0):''};
const cnIdSup=n=>D.cpNome?.[n]||null;
const cnChipG=(n,p)=>{const id=cnIdSup(n),e=p?.dps0&&id?cnEff(p,id):'';return `<span>${id?`<button type="button" data-cn="u:${esc(id)}">${esc(n)}</button>`:esc(n)}${e?` ${e}`:''}</span>`};
const cnChipP=id=>{const g=cnSup(id);if(!g)return'';const A=gwAttr(g),piena=A.some(([,k])=>{const [u,m]=capV(k);return u>=m});return `<span${piena?' class="pn"':''}><button type="button" data-cn="u:${esc(id)}">${esc(g.nome)}</button> <small>${esc(A.map(x=>x[0]).join('/'))} · tier ${esc(g.tier)}</small></span>`};
const cnTappa=r=>`${esc(r.tappa)}${/liv\. \d|livello/.test(r.tappa)?'':` <span class="mut">(circa liv. ${esc(r.da)}${r.a>=100?'+':'-'+esc(r.a)})</span>`}`;
const cnRiga=(r,p,on)=>`<div class="cnr${on?' on':''}${r.v==='lascia'?' no':''}"><div>${srcLine([r.g]).replace('Da: ','')} <span class="small">${cnTappa(r)}</span>${on?' <span class="chip c-ctx">ora</span>':''}${r.v==='lascia'?' <span class="chip c-bad">da lasciare</span>':''}</div>${r.sup.length?`<div class="supg">${r.sup.map(n=>cnChipG(n,p)).join('')}</div>`:''}${r.nota?`<div class="small mut">${esc(r.nota)}</div>`:''}</div>`;
const cnRuolo=v=>v?`<p class="small" style="margin:0 0 8px"><b>Ruolo:</b> ${esc(v.ruolo.testo)} <span class="chip ${v.ruolo.origine==='guida'?'c-guida':'c-off'}">${v.ruolo.origine==='guida'?esc((v.ruolo.da||[]).map(sitoDi).join(' e ')):'dedotto da me'}</span></p>`:'';
const cnPerTe=v=>v?(D.piano?.fasi||[]).flatMap(f=>f.passi).filter(p=>p.consulta===v.nome&&p.nota).map(p=>`<p class="small" style="margin:6px 0 0"><b>Per te:</b> ${esc(p.nota)}</p>`).join(''):'';
function cnMontati(o){const n=o.sp?'Spectre: '+o.sp.nome:o.key.slice(2);return gemList().find(g=>g.nome===n&&(!o.sp||montato(o.sp)))}
/* colonna PoB2 */
function cnCombo(p,c,t,liv){if(!c)return'';const costi=[...c.sup,...(c.terzo?[c.terzo]:[])].map(id=>[id,D.cp.costi?.[id]]).filter(x=>x[1]);
 return `<div class="cnc"><span class="lab">${t}</span><div class="supg">${c.sup.map(cnChipP).join('')}</div><div class="small">DPS ${esc(fmt(p.dps0,0))} → <b style="color:var(--fire2);font-size:17px">${esc(fmt(c.dps,0))}</b> ${cnPct(c.dps,p.dps0)}${c.mana!=null?` <span class="mut">· mana ${esc(fmt(c.mana,0))}/s, ne rigeneri ${esc(fmt(p.regen,0))}</span>`:''}${p.ehp0&&c.ehp&&Math.abs(c.ehp/p.ehp0-1)>.01?` <span class="mut">· vita effettiva</span> ${cnPct(c.ehp,p.ehp0)}`:''}</div>
 ${c.terzo?`<div class="small">${p===D.cp.voci['g:Summon Infernal Hound']?'Quando salendo di livello si sblocca il 3° castone (non si aggiunge con gli orb)':'Con il 3° castone'}: <button type="button" class="ap-link" data-cn="u:${esc(c.terzo)}">${esc(cnSup(c.terzo)?.nome||'')}</button>, ${esc(fmt(c.dps3,0))} DPS</div>`:''}
 ${costi.length?`<ul class="small cnk">${costi.map(([id,x])=>`<li><b>${esc(cnSup(id).nome)}</b>: ${esc(x)}</li>`).join('')}</ul>`:''}</div>`}
function cnPob(o){const p=o.p,g=cnMontati(o),L=D.spe?.livelli||[];
 const mont=g?`<p class="small" style="margin:0 0 8px"><b>Ora hai:</b> ${esc(g.sup.join(' + ')||'nessun supporto')} · gemma liv. ${esc(g.liv)}${D.pg?.gemme?.[g.id]?.servitori&&g.srv===0?' · ora spento':''}</p>`:'';
 const strip=(lv,T,on)=>`<div class="lvs cnl">${lv.map((l,i)=>`<div class="${l===on?'on':''}"><span>liv. ${esc(l)}</span>${T.map(x=>x[i]).filter(Boolean).map((v,j)=>j?`<small>${esc(fmt(v,0))} vita</small>`:`<b>${esc(fmt(v,0))}</b>`).join('')}</div>`).join('')}</div>`;
 if(!p){if(o.sp?.dps)return mont+`<p class="small">Con ${esc(D.spe.set_supporti[o.sp.sup])}: <b style="color:var(--fire2)">${esc(fmt(spAt(o.sp,'d',spLiv()),0))}</b> DPS a gemma liv. ${esc(spLiv())}, ${esc(spirR(o.sp))} Spirito.</p>${o.sp.l?strip(L,[o.sp.l.d,o.sp.l.v],spLiv()):''}<p class="small mut">Provato solo con le due coppie di supporti che usi. Se ti interessa, chiedimi di cercare i supporti migliori.</p>`;
  const d=o.cat&&gwDps(o.cat,gwMin(o.cat));return mont+(d?`<p class="small">Senza supporti: <b style="color:var(--fire2)">${esc(fmt(d,0))}</b> DPS a gemma liv. ${esc(gwMin(o.cat))}. Supporti non provati.</p>`:'<p class="small mut">PoB2 non calcola un DPS per questa voce: serve ad altro (cura, potenzia, maledice) oppure manca nei suoi dati.</p>')}
 if(!p.dps0)return mont+'<p class="small mut">PoB2 non calcola il DPS di questa abilità, quindi non posso ordinare i supporti. Dato mancante.</p>';
 const liv=g?.liv??(o.sp?spLiv():cnGemMax(cnLiv())),on=p.l.lv.includes(liv)?liv:p.liv;
 const dif=p.servitore?[...p.sup].filter(s=>s[2]&&(cnSup(s[0])?.tier||9)<=2).sort((a,b)=>b[2]-a[2])[0]:null;
 return mont+cnCombo(p,p.ora,'Supporti che trovi adesso (tier 1-2)')+(dif&&dif[2]>p.ehp0*1.02?`<div class="cnc"><span class="lab">Se deve resistere</span><div class="supg">${cnChipP(dif[0])}</div><div class="small">Vita effettiva ${cnPct(dif[2],p.ehp0)} <span class="mut">· DPS</span> ${cnPct(dif[1]??0,p.dps0)||'uguale'}</div></div>`:'')
 +(p.poi&&p.poi.sup.join()!==p.ora?.sup.join()?`<details class="fase"><summary><span class="ap-link">Più avanti, con i tier 3-5</span></summary>${cnCombo(p,p.poi,'Coppia migliore')}</details>`:'')
 +`<span class="lab" style="margin-top:10px">DPS${p.servitore?' e vita':''} per livello della gemma${p.ora?', con i supporti di adesso':''}</span>${strip(p.l.lv,p.servitore?[p.ora?p.l.d:p.l.d0,p.l.v]:[p.ora?p.l.d:p.l.d0],on)}
 <p class="small mut" style="margin:6px 0 0">${p.abilita?`Abilità contata: ${esc(p.abilita)}${o.sp?', la più forte del mostro. In gioco ne alterna più di una, quindi il danno reale può essere più basso':''}. ${/Death/.test(p.abilita)?'Attenzione: esplode solo quando muore, non è un danno continuo. ':''}`:''}${o.sp?`${esc(spirR(o.sp))} Spirito. `:''}${g?`I consigli su quella che hai montato, con ruolo e castoni, sono in ${eServ(g)?'Servitori':'Gemme'}.`:''}</p>`}
function cnSblocco(o){const t=o.cat&&!o.cat.sup?o.cat.tier:null;return t?`<span class="chip ${CNREQ[t]>cnLiv()?'c-verif':'c-off'}">dalla gemma liv. ${esc(t)} (personaggio ${esc(CNREQ[t]||1)})</span>`:o.sp?`<span class="chip c-off">${esc(doveSp(o.sp))}</span>`:''}
function cnCarta(o){const liv=cnLiv();if(o.tipo==='supporto')return cnCartaSup(o);const R=[...(o.v?.righe||[])].sort((a,b)=>a.da-b.da),N=cnNota(o),armi=o.cat?.armi&&!o.cat.armi.some(x=>/Sceptre|None/.test(x));
 return `<div class="cn" id="cnCard"><div class="cnh"><h3 tabindex="-1">${esc(o.nome)}</h3> <span class="small mut">${esc(o.sp?'spettro · '+tipoSp(o.sp):o.tipo)}</span> ${cnVerd(o,liv)} ${cnSblocco(o)}${armi?` <span class="chip c-bad">serve ${esc(o.cat.armi.join(' / '))}</span>`:''}</div>
 <div class="cng"><div><h4>Dalle guide</h4>${cnRuolo(o.v)}${R.map(r=>cnRiga(r,o.p,r.da<=liv&&liv<=r.a&&r.v!=='cita')).join('')||'<p class="small">Nessuna delle 4 guide ne parla. Non vuol dire che sia da evitare.</p>'}${N.map(n=>`<p class="small" style="color:var(--warn)">${esc(n.testo)}</p>`).join('')}${o.v?.avviso?`<p class="small" style="color:var(--warn)">${esc(o.v.avviso)}</p>`:''}${cnPerTe(o.v)}${o.p?.dps0&&R.some(r=>r.sup.length)?'<p class="small mut" style="margin:8px 0 0">La percentuale accanto a un supporto è il suo effetto sul DPS in PoB2, da solo. Se manca, PoB2 non vede effetti sul danno.</p>':''}${o.p?.dps0&&R.some(r=>r.sup.some(x=>/^Multishot/.test(x)))?'<p class="small" style="margin:6px 0 0;color:var(--warn)">Multishot: PoB2 conta un solo colpo a segno, quindi il segno meno inganna. Se ne colpiscono di più, in gioco può convenire.</p>':''}</div>
 <div><h4>Calcolo PoB2 <span class="chip c-verif">DA VERIFICARE</span></h4>${cnPob(o)}</div></div></div>`}
function cnCartaSup(o){const g=o.cat,U=(D.cg?.voci||[]).map(v=>[v,v.righe.filter(r=>r.sup.includes(g.nome))]).filter(x=>x[1].length);
 const E=Object.entries(D.cp?.voci||{}).map(([k,p])=>{const s=p.sup.find(x=>x[0]===g.id);return s&&p.dps0?[k,((s[1]??0)/p.dps0-1)*100]:null}).filter(x=>x&&Math.abs(x[1])>=.5).sort((a,b)=>b[1]-a[1]);
 const nm=k=>cnIndice().get(k)?.nome||k.slice(2),mt=k=>{const x=cnIndice().get(k);return x&&cnMontati(x)},mie=E.filter(x=>mt(x[0])),alt=E.filter(x=>!mt(x[0])).slice(0,8),riga=([k,p])=>`<li>${cnBtn(k,nm(k))} <b class="${p>0?'up':'dn'}">${p>0?'+':'−'}${esc(fmt(Math.abs(p),0))}%</b></li>`;
 return `<div class="cn" id="cnCard"><div class="cnh"><h3 tabindex="-1">${esc(g.nome)}</h3> ${gwLimiti(g)}</div>${g.desc?`<p class="small">${esc(g.desc)}</p>`:''}${D.cp?.costi?.[g.id]?`<p class="small" style="color:var(--warn)">Attenzione: ${esc(D.cp.costi[g.id])}</p>`:''}
 <div class="cng"><div><h4>Dalle guide</h4>${U.length?U.map(([v,R])=>`<div class="cnr"><div>${cnBtn(v.k||'v:'+v.nome,v.nome)}</div>${R.map(r=>`<div class="small">${srcLine([r.g]).replace('Da: ','')} ${cnTappa(r)}</div>`).join('')}</div>`).join(''):'<p class="small">Nessuna delle 4 guide lo usa. Non vuol dire che sia da evitare.</p>'}</div>
 <div><h4>Calcolo PoB2 <span class="chip c-verif">DA VERIFICARE</span></h4>${E.length?`<p class="small mut" style="margin:0 0 6px">Effetto sul DPS, da solo.</p>${mie.length?`<span class="lab">Su ciò che hai</span><ul class="small cnk">${mie.map(riga).join('')}</ul>`:''}${alt.length?`<span class="lab">Dove rende di più tra le altre</span><ul class="small cnk">${alt.map(riga).join('')}</ul>`:''}`:'<p class="small mut">PoB2 non vede effetti sul DPS delle voci provate.</p>'}</div></div></div>`}
/* senza ricerca: cosa consigliano le guide nella fascia di livello scelta */
function cnFascia(){const F=D.cg?.fasce||[],liv=cnLiv(),ora=F.find(f=>f.da<=liv&&liv<=f.a)||F[0],f=F.find(x=>x.id===cnFas)||ora;if(!f)return'';const gl=Math.max(7,cnGemMax(f===ora?liv:f.a)),I=cnIndice(),lascia=[];
 const inF=r=>r.da<=f.a&&r.a>=f.da;
 const riga=v=>{const o=I.get(v.k||'v:'+v.nome),R=v.righe.filter(r=>inF(r)&&r.v==='usa'),p=o.p,i=p?.l?.lv.indexOf(gl),d=i>=0?p.l[p.ora?'d':'d0'][i]:null;
  return `<div class="cnf"><div>${cnBtn(o.key,v.nome)}<span class="small mut">${esc(v.ruolo.testo)}${v.ruolo.origine==='guida'?'':' <i>(dedotto)</i>'.replace(/<\/?i>/g,'')}</span></div>
  <div>${R.map(r=>`<div class="cnr1">${srcLine([r.g]).replace('Da: ','')} <span class="small">${r.sup.length?`<b>${esc(r.sup.join(', '))}</b>${/^letto il/.test(r.nota||'')?' <span class="mut">(lettura del 12/12)</span>':''}`:`<span class="mut">${esc(r.nota||'nessun supporto indicato')}</span>`}</span></div>`).join('')}</div>
  <div class="small">${p?.ora&&d?`${esc(p.ora.sup.map(x=>cnSup(x)?.nome).join(' + '))}<br><b style="color:var(--fire2)">${esc(fmt(d,0))}</b> DPS <span class="mut">gemma liv. ${esc(gl)}</span>`:d?`<b style="color:var(--fire2)">${esc(fmt(d,0))}</b> DPS`:`<span class="mut">${p?.dps0?`si calcola dalla gemma liv. ${esc(p.liv)}`:'PoB2 non calcola il DPS'}</span>`}</div></div>`};
 const blocco=([id,t])=>{const V=(D.cg.voci||[]).filter(v=>v.gruppo===id),S=V.filter(v=>v.righe.some(r=>inF(r)&&r.v==='usa'));V.forEach(v=>v.righe.filter(r=>inF(r)&&r.v==='lascia').forEach(r=>lascia.push([v,r])));
  return `<h3 class="cnt">${esc(t)}</h3>${S.length?`<div class="cnf cnfh"><span>Nome e ruolo</span><span>Supporti dalle guide</span><span>Supporti da PoB2 <span class="mut">(tier 1-2)</span></span></div>${S.map(riga).join('')}`:'<p class="small mut">Le guide non danno consigli per questa fascia.</p>'}`};
 const B=cnGruppi.map(blocco).join('');
 return `<div class="spf" role="group" aria-label="Fascia di livello"><span class="lab">Livello</span>${F.map(x=>`<button type="button" data-cnf="${esc(x.id)}" aria-pressed="${x===f}">${esc(x.nome)}${x===ora?' · ora':''}</button>`).join('')}</div>
 <p class="small mut" style="margin:0 0 4px">Livelli ${esc(f.nome)}, ${esc(f.tappa)}. ${esc(D.cg.nota)}</p>${B}
 ${lascia.length?`<details class="fase"><summary>Da lasciare in questa fascia <span class="chip c-bad">${lascia.length}</span></summary>${lascia.map(([v,r])=>`<div class="cnr no"><div>${cnBtn(v.k||'v:'+v.nome,v.nome)} ${srcLine([r.g]).replace('Da: ','')}</div><div class="small mut">${esc(r.nota||'')}</div></div>`).join('')}</details>`:''}
 <details class="fase"><summary><span class="ap-link">Limiti di questi dati</span></summary><ul class="small cnk">${D.cg.limiti.map(x=>`<li>${esc(x)}</li>`).join('')}<li>${esc(D.cp?.origine||'')}</li></ul></details>`}
function cnCerca(){const W=spNorm(cnQ).split(/\s+/).filter(Boolean),n0=spNorm(cnQ.trim()),I=[...cnIndice().values()];
 const pr=o=>{const n=spNorm(o.nome);return (n===n0?8:n.startsWith(n0)?4:n.includes(n0)?2:0)+(o.v?1.5:0)+(o.p?.5:0)-(o.tipo==='supporto'?.2:0)};
 return I.filter(o=>W.every(w=>o.t.includes(w))).map(o=>[o,pr(o)]).sort((a,b)=>b[1]-a[1]||(b[0].sp?.dps||0)-(a[0].sp?.dps||0)||a[0].nome.localeCompare(b[0].nome)).map(x=>x[0])}
function renderCnRis(){const el=$('#cnRis');if(!el)return;$('#cnClr').hidden=!cnQ&&!cnSel;const m=$('#cnMsg');
 if(cnSel){const o=cnIndice().get(cnSel);if(o){m.textContent='';el.innerHTML=`<button type="button" class="btn" id="cnBack">← ${cnQ.trim()?'Torna ai risultati':'Consigli per livello'}</button>${cnCarta(o)}`;return}cnSel=null}
 if(!cnQ.trim()){m.textContent='';el.innerHTML=cnFascia();return}
 const T=cnCerca(),n0=spNorm(cnQ.trim()),es=T.filter(o=>spNorm(o.nome)===n0),uno=T.length===1?T[0]:es.length===1?es[0]:null,liv=cnLiv(),altri=T.filter(o=>o!==uno);
 m.textContent=T.length?`${T.length} ${T.length===1?'risultato':'risultati'}`:'';
 const li=o=>`<div class="cnl1"><div>${cnBtn(o.key,o.nome)} <span class="small mut">${esc(o.sp?'spettro · '+(o.sp.abilita_top||'')+' · '+doveSp(o.sp):o.tipo)}</span></div><div>${o.tipo==='supporto'?`<span class="chip c-off">tier ${esc(o.cat.tier)}</span>`:cnVerd(o,liv)}</div></div>`;
 el.innerHTML=T.length?(uno?cnCarta(uno):'')+(altri.length?`${uno?'<h4 style="margin:14px 0 4px">Altri risultati</h4>':''}${altri.slice(0,uno?6:12).map(li).join('')}${altri.length>(uno?6:12)?`<p class="small mut">E altri ${altri.length-(uno?6:12)}: aggiungi una parola per restringere.</p>`:''}`:''):`<p class="small">Nessun risultato per «${esc(cnQ.trim())}»: non è nei dati delle guide né in PoB2. I nomi sono in inglese, come nel gioco.</p>`}
function renderConsulta(){const el=$('#consulta');if(!D.cg){el.hidden=true;return}cnIdx=null;
 el.innerHTML=`<div class="sec-h"><h2>Consulta</h2><span class="small mut">guide e PoB2 a confronto</span></div>
 <div class="spq" style="margin-top:4px"><input type="search" id="cnQ" value="${esc(cnQ)}" placeholder="Scrivi un incantesimo, un servitore, uno spettro o un supporto…" aria-label="Cerca un incantesimo, un servitore, uno spettro o un supporto" autocomplete="off" autocapitalize="off" spellcheck="false" enterkeyhint="search"><button type="button" id="cnClr" aria-label="Cancella la ricerca" hidden>✕</button></div>
 <p class="small spn" id="cnMsg" role="status"></p><div id="cnRis"></div>`;renderCnRis()}
/* apre una voce da qualsiasi punto dell'app */
function cnApri(key){cnSel=key;const sc=$('#consulta');if(sc.classList.contains('collapsed'))setColl(sc,false);renderCnRis();sc.scrollIntoView({behavior:'smooth',block:'start'});$('#cnCard h3')?.focus({preventScroll:true})}
const cnLink=g=>{const r=g.nome.startsWith('Spectre: ')?spByNome(g.nome.slice(9)):null,k=r?'s:'+r.id:'g:'+g.nome;return D.cg&&cnIndice().has(k)?`<button type="button" class="ap-link small" data-cn="${esc(k)}" aria-label="Guide e PoB2 su ${esc(nomeG(g))}">Consulta guide e PoB2</button>`:''};
