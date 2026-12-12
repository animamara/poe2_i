"""Scenari PoB2 per fasce di livello a partire dal build attuale (export pulito). Uso: scenari_upgrade_v2.py build.xml outdir"""
import re,sys
X=open(sys.argv[1]).read(); OUT=sys.argv[2]
G=lambda gid,name,l: f'<Gem count="1" enableGlobal1="true" enableGlobal2="true" enabled="true" gemId="Metadata/Items/Gems/{gid}" level="{l}" nameSpec="{name}" quality="0"/>'
def add(x,*gems): return x.replace('</SkillSet>','<Skill enabled="true" includeInFullDPS="nil" label="" mainActiveSkill="1" set1="true" set2="true" set3="true">'+''.join(gems)+'</Skill>\n\t\t</SkillSet>',1)
def lvl(x,name,l): return re.sub(r'<Gem [^>]*/>',lambda m: re.sub(r'level="\d+"',f'level="{l}"',m.group(0)) if f'nameSpec="{name}"' in m.group(0) else m.group(0),x)
RS=lambda l:G('SkillGemRagingSpirits','Raging Spirits',l)
S={'attuale':X}
for L in (5,6,7):
    for n in ['Spark','Fireball','Flame Wall','Skeletal Arsonist','Unearth']: S[f'{n.split()[-1].lower()}{L}']=lvl(X,n,L)
    S[f'rs{L}']=add(X,RS(L))
S['rs4']=add(X,RS(4))
for k,v in S.items(): open(f'{OUT}/{k}.xml','w').write(v)
print(len(S))
