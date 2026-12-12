"""Genera gli scenari PoB2 per le opzioni di upgrade per fascia di livelli (ognuna rispetto al build attuale)."""
import re,sys,json
X=open(sys.argv[1]).read(); OUT=sys.argv[2]
def cfg(x,name,val):
    line=f'<Input number="{val}" name="{name}"/>' if not isinstance(val,bool) else f'<Input boolean="{str(val).lower()}" name="{name}"/>'
    return x.replace('<ConfigSet id="1">','<ConfigSet id="1">\n\t\t\t'+line,1)
G=lambda gid,name,lvl: f'<Gem count="1" enableGlobal1="true" enableGlobal2="true" enabled="true" gemId="Metadata/Items/Gems/{gid}" level="{lvl}" nameSpec="{name}" quality="0"/>'
def add(x,*gems): return x.replace('</SkillSet>','<Skill enabled="true" includeInFullDPS="nil" label="" mainActiveSkill="1" set1="true" set2="true" set3="true">'+''.join(gems)+'</Skill>\n\t\t</SkillSet>',1)
def lvl(x,name,l):
    return re.sub(r'<Gem [^>]*/>',lambda m: re.sub(r'level="\d+"',f'level="{l}"',m.group(0)) if f'nameSpec="{name}"' in m.group(0) else m.group(0),x)
def nodes(x,ids):
    return re.sub(r'(<Spec [^>]*nodes=")([^"]*)"',lambda m:m.group(1)+m.group(2)+''.join(','+str(i) for i in ids)+'"',x,1)
base=X
ARS=lambda l:G('SkillGemSkeletalArsonist','Skeletal Arsonist',l)
INC=lambda l:G('SkillGemIncinerate','Incinerate',l)
EW=lambda l:G('SkillGemElementalWeakness','Elemental Weakness',l)
S={'attuale':base,
 'spark3':lvl(base,'Spark',3),'flame3':lvl(base,'Flame Wall',3),'unearth3':lvl(base,'Unearth',3),
 'ew3':add(base,EW(3)),'ars3':add(base,ARS(3)),'p-pure':nodes(base,[2254]),'p-smd':nodes(base,[18845]),
 'spark4':lvl(base,'Spark',4),'inc4':add(base,INC(4)),'ars4ea':add(base,ARS(4),G('SkillGemElementalArmamentSupport','Elemental Armament I',1)),
 'ew4hc':add(base,EW(4),G('SkillGemCurseEffectSupport','Heightened Curse',1)),'p-practiced':nodes(base,[2254,47307,36302]),'p-living':nodes(base,[2254,4748,17973]),
 'spark5':lvl(base,'Spark',5),'inc5':add(base,INC(5)),'ars5':add(base,ARS(5)),'p-dampening':nodes(base,[2254,14666,9642]),
 'spark6':lvl(base,'Spark',6),'inc6':add(base,INC(6)),'ars6':add(base,ARS(6)),
}
for k,v in S.items(): open(f'{OUT}/{k}.xml','w').write(v)
print(' '.join(S))
