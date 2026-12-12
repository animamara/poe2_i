import re,sys
import sys
X=open(sys.argv[1] if len(sys.argv)>1 else 'build.xml').read()
OUT=sys.argv[2] if len(sys.argv)>2 else 'sc'
def cfg(x,name,val):
    if val in (True,False):
        line=f'<Input boolean="{str(val).lower()}" name="{name}"/>'
    else: line=f'<Input number="{val}" name="{name}"/>'
    x=re.sub(r'<Input [^>]*name="'+re.escape(name)+r'"/>\s*','',x)
    return x.replace('<ConfigSet id="1">','<ConfigSet id="1">\n\t\t\t'+line,1)
def gem(gid,name,lvl=2): return f'<Gem count="1" enableGlobal1="true" enableGlobal2="true" enabled="true" gemId="{gid}" level="{lvl}" nameSpec="{name}" quality="0"/>'
def skill(*gems): return '<Skill enabled="true" includeInFullDPS="nil" label="" mainActiveSkill="1" set1="true" set2="true" set3="true">'+''.join(gems)+'</Skill>\n\t\t</SkillSet>'
def add(x,*gems): return x.replace('</SkillSet>',skill(*gems),1)
base=cfg(X,'resistancePenalty',0)
ARS=gem("Metadata/Items/Gems/SkillGemSkeletalArsonist","Skeletal Arsonist")
S={'attuale':base,
 'clearfell':cfg(base,'questAct 1ClearfellBeira',True),
 'freythorn':add(cfg(base,'questAct 1FreythornKing In The Mists',True),ARS),
 'arsonist-subito':add(base,ARS),
 'unearth':base,
 'flamewall-supporti':base.replace('nameSpec="Prolonged Duration I" quality="0" skillId="ProlongedDurationSupportPlayer" variantId="ProlongedDurationSupport"/>','nameSpec="Prolonged Duration I" quality="0" skillId="ProlongedDurationSupportPlayer" variantId="ProlongedDurationSupport"/>'+gem("Metadata/Items/Gems/SkillGemWallFortress","Fortress I",1),1),
 'incinerate':add(base,gem("Metadata/Items/Gems/SkillGemIncinerate","Incinerate")),
 'elemental-weakness':add(base,gem("Metadata/Items/Gems/SkillGemElementalWeakness","Elemental Weakness")),
}
for k,v in S.items(): open(f'{OUT}/{k}.xml','w').write(v)
print(list(S))
