#!/usr/bin/env python3
"""Decodifica un codice build Path of Building PoE2 e stampa lo stato in JSON (schema stato/v1).
Uso: python3 decode_pob2.py <file_codice> [output.json]
I valori vengono solo letti dall'export PoB2: nessuna stima. Cio' che manca resta null."""
import base64, zlib, json, sys, re, datetime
import xml.etree.ElementTree as ET

def decode(code):
    code = re.sub(r"\s+", "", code)
    code += "=" * (-len(code) % 4)
    return zlib.decompress(base64.urlsafe_b64decode(code)).decode("utf-8")

def parse(xml, source=None):
    r = ET.fromstring(xml)
    b = r.find("Build")
    stats = {s.get("stat"): float(s.get("value")) for s in b.findall("PlayerStat")}
    g = lambda k: stats.get(k)
    skills = []
    for ss in r.iter("SkillSet"):
        for sk in ss.findall("Skill"):
            gems = [{"nome": gm.get("nameSpec"), "livello": int(gm.get("level") or 0),
                     "qualita": int(gm.get("quality") or 0), "attiva": gm.get("enabled") == "true",
                     "supporto": "Support" in (gm.get("gemId") or "") or "Support" in (gm.get("skillId") or "")}
                    for gm in sk.findall("Gem")]
            skills.append({"etichetta": sk.get("label"), "slot": sk.get("slot"),
                           "attivo": sk.get("enabled") == "true", "gemme": gems})
    items = {}
    for it in r.iter("Item"):
        lines = [l.strip() for l in (it.text or "").strip().splitlines() if l.strip()]
        items[it.get("id")] = lines
    gear = {}
    iset = r.find("Items/ItemSet")
    if iset is not None:
        for sl in iset.findall("Slot"):
            if sl.get("itemId") not in (None, "0"):
                gear[sl.get("name")] = items.get(sl.get("itemId"))
    spec = r.find("Tree/Spec")
    nodes = [n for n in (spec.get("nodes") or "").split(",") if n] if spec is not None else []
    main = int(b.get("mainSocketGroup") or 1)
    return {
        "schema": "stato/v1",
        "fonte": source, "decodificato_il": datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None).isoformat() + "Z",
        "personaggio": {"classe": b.get("className"), "ascendenza": b.get("ascendClassName"),
                        "livello": int(b.get("level") or 0), "versione_albero": spec.get("treeVersion") if spec is not None else None},
        "abilita_principale": skills[main - 1] if 0 < main <= len(skills) else None,
        "dps_abilita_principale": {"TotalDPS": g("TotalDPS"), "CombinedDPS": g("CombinedDPS"), "FullDPS": g("FullDPS")},
        "difese": {"vita": g("Life"), "scudo_energia": g("EnergyShield"), "mana": g("Mana"),
                   "armatura": g("Armour"), "evasione": g("Evasion"),
                   "res_fuoco": g("FireResist"), "res_freddo": g("ColdResist"),
                   "res_fulmine": g("LightningResist"), "res_caos": g("ChaosResist"),
                   "ehp_totale": g("TotalEHP")},
        "spirito": {"totale": g("Spirit"), "libero": g("SpiritUnreserved")},
        "attributi": {"for": g("Str"), "des": g("Dex"), "int": g("Int")},
        "gruppi_abilita": skills, "equipaggiamento": gear,
        "passivi": {"numero_nodi": len(nodes), "nodi": nodes},
        "stats_grezze": stats,
    }

if __name__ == "__main__":
    src = sys.argv[1]
    st = parse(decode(open(src).read()), src)
    out = json.dumps(st, ensure_ascii=False, indent=2)
    (open(sys.argv[2], "w").write(out) if len(sys.argv) > 2 else print(out))
