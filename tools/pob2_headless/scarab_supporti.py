"""Adorned Scarab come secondo spettro: un XML per combinazione di supporti (gemma Spectre liv. 7).
Uso: scarab_supporti.py build.xml outdir "Sup A,Sup B;Sup C,..." """
import re,sys
X=open(sys.argv[1]).read(); OUT=sys.argv[2]
GEMS=open('/home/user/PathOfBuilding-PoE2/src/Data/Gems.lua').read()
SC='Metadata/Monsters/EtchedBeetles/MediumEtchedBeetleArmouredTuskWide'
def G(name,l=1):
    e=re.search(r'name = "'+re.escape(name)+r'",\s*gameId = "([^"]+)",\s*variantId = "([^"]+)",\s*grantedEffectId = "([^"]+)"',GEMS)
    return f'<Gem count="1" enableGlobal1="true" enableGlobal2="true" enabled="true" gemId="{e.group(1)}" level="{l}" nameSpec="{name}" quality="0" skillId="{e.group(3)}" variantId="{e.group(2)}"/>'
SP=f'<Gem count="1" enableGlobal1="true" enableGlobal2="true" enabled="true" gemId="Metadata/Items/Gems/SkillGemSummonSpectre" level="7" nameSpec="Spectre: Adorned Scarab" quality="0" skillId="SummonSpectrePlayer" skillMinion="{SC}" skillMinionCalcs="{SC}" skillMinionSkill="1" skillMinionSkillCalcs="1" variantId="SummonSpectre"/>'
base=X.replace('<Spectre id="Metadata/Monsters/PlagueBringer/PlagueBringer"/>','<Spectre id="Metadata/Monsters/PlagueBringer/PlagueBringer"/><Spectre id="'+SC+'"/>',1)
assert base!=X
for i,combo in enumerate(['']+sys.argv[3].split(';')):
    sups=[s for s in combo.split(',') if s]
    sk='<Skill enabled="true" includeInFullDPS="nil" label="Scarab" mainActiveSkill="1" mainActiveSkillCalcs="nil" set1="true" set2="true" set3="true">'+SP+''.join(G(s) for s in sups)+'</Skill>'
    x=re.sub(r'(</Skill>)(?![\s\S]*</Skill>)',r'\1'+sk.replace('\\','\\\\'),base,count=1)
    open(f'{OUT}/{i:02d}.xml','w').write(x); open(f'{OUT}/{i:02d}.txt','w').write(combo or 'nessun supporto')
