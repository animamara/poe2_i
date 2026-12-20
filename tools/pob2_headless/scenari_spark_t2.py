"""Spark: sostituzione di un supporto (Rapid Casting I o Minion Pact I) con i supporti tier II offerti a Giuseppe il 20/12.
Uso: scenari_spark_t2.py build.xml outdir Gems.lua"""
import re,sys
sys.argv=[sys.argv[0]]+sys.argv[1:]
exec(open(__file__.replace('scenari_spark_t2.py','scenari_liv24.py')).read().split('S={')[0])
NEW=['Considered Casting','Living Lightning I','Elemental Penetration']
S={'attuale':X}
for old,k in [('Rapid Casting I','rc'),('Minion Pact I','mp')]:
    b=rm(X,'Spark',old)
    S[f'senza_{k}']=b
    for n in NEW: S[f'{k}_to_{n.split()[0].lower()}{"1" if n.endswith(" I") else ""}']=ad(b,'Spark',n)
for k,v in S.items(): open(f'{OUT}/{k}.xml','w').write(v)
print(' '.join(S))
