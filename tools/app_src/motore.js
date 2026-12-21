/* ===== Motore dell'app (v4): DPS stimato da livello gemme e passivi presi, tarato su PoB2 (data/motore.json) ===== */
const ORIG={};
const CAT=[[/Minions deal (\d+)% increased Damage/i,'minion',1],[/Minions have (\d+)% increased Attack and Cast Speed/i,'minion_speed',1],[/(\d+)% increased Spell Damage/i,'spell',1],
 [/(\d+)% increased Fire Damage/i,'fire',1],[/(\d+)% increased Lightning Damage/i,'lightning',1],[/(\d+)% increased Cold Damage/i,'cold',1],[/(\d+)% increased Elemental Damage/i,'elemental',1],
 [/(\d+)% increased Physical Damage/i,'physical',1],[/^(\d+)% increased Damage/i,'damage',1],[/(\d+)% increased Cast Speed/i,'cast',1],[/(\d+)% reduced Cast Speed/i,'cast',-1]];
function statsCat(stats){const o={};for(const s of stats||[])for(const [re,k,sg] of CAT){const m=String(s).match(re);if(m){o[k]=(o[k]||0)+sg*Number(m[1])/100;break}}return o}
function presiNodi(ids){const P=D.pas?.consigliati||[];return (ids||[]).flatMap(id=>(P.find(c=>c.opzione===id)?.nodi)||[])}
/* fattore per l'abilità n: livelli gemme (lv) rispetto a rif, passivi presi in più rispetto a rif */
function fattore(n,lv,rif,presi,presiRif){const M=D.mot;if(!M)return 1;let f=1;
 for(const [g,tab] of Object.entries(M.per_livello||{})){const a=lv[g],r=rif[g];if(a==null||r==null||a===r)continue;const A=tab[String(a)]?.[n],R=tab[String(r)]?.[n];if(A==null||R==null||!R)return null;f*=A/R}
 const nuovi=(presi||[]).filter(x=>!(presiRif||[]).includes(x));if(nuovi.length){const X=statsCat(presiNodi(nuovi).flatMap(x=>x.stats));const pools={};
  for(const [k,x] of Object.entries(X)){const I=M.pool?.[n]?.[k];if(I==null){const s=M.aumenti?.[k]?.[n];if(s&&Math.abs(s)>0.002)f*=1+s*x/0.1;continue}const key=(k==='cast'||k==='minion_speed'?'v':'d')+I.toFixed(2);(pools[key]=pools[key]||{I,x:0}).x+=x}
  for(const p of Object.values(pools))f*=(1+p.I+p.x)/(1+p.I)}
 return f}
function livelliCorrenti(){const o={};gemList().forEach(g=>o[g.nome]=g.liv);return o}
function livelliExport(){const o={};gemList().forEach(g=>o[g.nome]=g.liv_export);return o}
/* valore «oggi» di ogni abilità con la sua origine */
function dpsOggi(){const lv=livelliCorrenti(),out={};
 for(const g of gemList()){const k='dps:'+g.nome,c=CFG.gemme?.[g.id]||{};
  if(c.dps!=null){const f=fattore(g.nome,lv,c.rif?.liv||lv,CFG.presi,c.rif?.presi||CFG.presi);out[k]=f==null?{v:c.dps,o:'gioco',nota:'oltre la tabella del motore'}:Math.abs(f-1)<0.001?{v:c.dps,o:'gioco'}:{v:c.dps*f,o:'app',da:'gioco',f}}
  else if(g.pob!=null){const f=fattore(g.nome,lv,livelliExport(),CFG.presi,[]);out[k]=f==null?{v:g.pob,o:'pob2',nota:'livello oltre la tabella del motore: serve un export'}:Math.abs(f-1)<0.001?{v:g.pob,o:'pob2'}:{v:g.pob*f,o:'app',da:'pob2',f}}}
 return out}
const ORIGC={gioco:['IN GIOCO','o-g'],pob2:['PoB2','o-p'],app:['APP','o-a']};
const origChip=k=>{const o=ORIG[k];if(!o)return '';const [t,c]=ORIGC[o.o];return ` <span class="ochip ${c}" title="${esc(o.o==='app'?`Stima del motore dell'app (×${fmt(o.f,3)} su ${o.da==='gioco'?'valore in gioco':'PoB2'}): DA VERIFICARE`:o.nota||t)}">${t}</span>`};
function setPreso(id,on){const s=new Set(CFG.presi||[]);on?s.add(id):s.delete(id);CFG.presi=[...s];saveCfg();refreshAll()}
