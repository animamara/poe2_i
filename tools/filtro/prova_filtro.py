#!/usr/bin/env python3
"""Controlla il filtro: sintassi, nomi degli oggetti e risultato su oggetti di prova.

Uso: python3 tools/filtro/prova_filtro.py <filtro> <base NeverSink> <base_items.json di repoe-fork>

Non sostituisce il gioco: simula solo le condizioni usate nei blocchi raggiunti dalle prove.
"""
import json
import operator
import re
import sys

OPS = {"": operator.eq, "=": operator.eq, "==": operator.eq, ">=": operator.ge, "<=": operator.le,
       ">": operator.gt, "<": operator.lt}
NUMERI = {"AreaLevel", "ItemLevel", "Quality", "Sockets", "Width", "Height", "StackSize", "GemLevel",
          "UnidentifiedItemTier", "BaseArmour", "BaseEvasion", "BaseEnergyShield", "WaystoneTier"}
BOOL = {"Corrupted", "Mirrored", "Identified", "TwiceCorrupted", "AnyEnchantment", "HasVaalUniqueMod",
        "IsVaalUnique", "AlwaysShow"}
AZIONI = {"SetFontSize", "SetTextColor", "SetBorderColor", "SetBackgroundColor", "PlayAlertSound",
          "PlayEffect", "MinimapIcon", "DisableDropSound", "Continue"}


def leggi(percorso):
    blocchi = []
    for riga in open(percorso, encoding="utf-8", newline=""):
        t = riga.strip()
        if not t or t.startswith("#"):
            continue
        if t.startswith(("Show", "Hide")):
            blocchi.append((t, []))
        else:
            m = re.match(r"(\w+)\s*(==|>=|<=|=|>|<)?\s*(.*)$", t)
            blocchi[-1][1].append((m[1], m[2] or "", m[3]))
    return blocchi


def valori(testo):
    return re.findall(r'"([^"]*)"', testo) or testo.split()


def vale(cond, o):
    k, op, v = cond
    if k in NUMERI:
        return OPS[op](o.get(k, 0), int(v))
    if k in BOOL:
        return o.get(k, False) == (v == "True")
    if k == "Rarity":
        return o.get("Rarity") in v.split()
    if k in ("Class", "BaseType"):
        return any(o[k] == x if op == "==" else x in o[k] for x in valori(v))
    if k == "HasExplicitMod":
        return False
    raise ValueError(k)


def esito(blocchi, o):
    for testa, righe in blocchi:
        if all(vale(r, o) for r in righe if r[0] not in AZIONI):
            if any(r[0] == "Continue" for r in righe):
                continue
            return testa
    return "NESSUNA REGOLA"


def main():
    filtro, base, oggetti = sys.argv[1:4]
    blocchi, originali = leggi(filtro), leggi(base)
    miei = [b for b in blocchi if "ELIHA" in b[0]]
    tutti = {v["name"] for v in json.load(open(oggetti, encoding="utf-8")).values()}
    classi = {x for _, rr in originali for k, _, v in rr if k == "Class" for x in valori(v)}
    errori = []
    for testa, righe in miei:
        for k, op, v in righe:
            if k not in NUMERI | BOOL | AZIONI | {"Rarity", "Class", "BaseType"}:
                errori.append(f"{testa}: parola sconosciuta {k}")
            for x in valori(v) if k in ("Class", "BaseType") else []:
                noto = x in classi if k == "Class" else (x in tutti if op == "==" else any(x in t for t in tutti))
                if not noto:
                    errori.append(f"{testa}: nome sconosciuto {k} {x}")
    if [b for b in blocchi if "ELIHA" not in b[0]] != originali:
        errori.append("la base NeverSink e stata alterata")

    def og(classe, nome, rarita="Normal", **k):
        d = dict(Class=classe, BaseType=nome, Rarity=rarita, AreaLevel=35, ItemLevel=35, Width=2, Height=2)
        d.update(k)
        return d
    es, ev, ar = dict(BaseEnergyShield=30), dict(BaseEvasion=60), dict(BaseArmour=80)
    prove = [
        ("abilita o Spirito", og("Uncut Skill Gems", "Uncut Skill Gem (Level 9)", GemLevel=9)),
        ("skillcampaign", og("Uncut Skill Gems", "Uncut Skill Gem (Level 7)", GemLevel=7)),
        ("supporto di livello 3", og("Uncut Support Gems", "Uncut Support Gem (Level 3)")),
        ("supportcampaign", og("Uncut Support Gems", "Uncut Support Gem (Level 1)")),
        ("rune di resistenza", og("Augment", "Greater Desert Rune")),
        ("essenze usate", og("Stackable Currency", "Lesser Essence of Insulation")),
        ("$type->currency", og("Stackable Currency", "Exalted Orb")),
        ("$type->currency", og("Stackable Currency", "Regal Orb")),
        ("$tier->s ", og("Stackable Currency", "Divine Orb")),
        ("frammenti", og("Stackable Currency", "Regal Shard")),
        ("raro con Energy Shield", og("Helmets", "Visored Helm", "Rare", **es, **ar)),
        ("tier alto per la build: armature", og("Gloves", "Intricate Gloves", "Rare", UnidentifiedItemTier=4, **es)),
        ("raro non adatto", og("Gloves", "x", "Rare", **es, **ev)),
        ("raro non adatto", og("Bows", "x", "Rare", Height=4)),
        ("$type->", og("Bows", "x", "Rare", Height=4, UnidentifiedItemTier=4)),
        ("focus e gioielli", og("Rings", "Ruby Ring", "Rare", Width=1, Height=1)),
        ("focus e gioielli", og("Sceptres", "Shrine Sceptre", "Rare", Height=3)),
        ("jewellery", og("Rings", "Ruby Ring", "Magic", Width=1, Height=1)),
        ("livello oggetto 41+", og("Rings", "Ruby Ring", "Magic", Width=1, Height=1, ItemLevel=42, AreaLevel=42)),
        ("pezzo da rifare", og("Foci", "Voodoo Focus", **es)),
        ("magico piccolo", og("Foci", "Voodoo Focus", "Magic", Corrupted=True, **es)),
        ("bianco senza", og("Foci", "Voodoo Focus", ItemLevel=20, AreaLevel=20, **es)),
        ("livello oggetto 45+", og("Gloves", "Ominous Gloves", ItemLevel=46, AreaLevel=46, **es)),
        ("con castoni", og("Two Hand Maces", "x", Height=4, Sockets=1)),
        ("con castoni", og("Body Armours", "x", "Rare", Height=3, Sockets=2, **ev)),
        ("exceptional", og("Two Hand Maces", "x", Height=4, Sockets=3)),
        ("con qualita", og("Wands", "x", "Magic", Width=1, Height=3, Quality=8)),
        ("magico grande", og("Spears", "x", "Magic", Width=1, Height=4)),
        ("magico piccolo", og("Boots", "x", "Magic", **ev)),
        ("bianco senza", og("Boots", "x", **ev)),
        ("$type->uniques", og("Belts", "Plate Belt", "Unique", Height=1)),
        ("mana", og("Mana Flasks", "Gargantuan Mana Flask", Width=1, AreaLevel=40)),
        ("jewels", og("Jewels", "Sapphire", "Magic", Width=1, Height=1)),
        ("questitems", og("Quest Items", "x")),
        ("NeverSink", og("Bows", "x", "Rare", AreaLevel=70, ItemLevel=70, Height=4)),
    ]
    for atteso, o in prove:
        e = esito(blocchi, o)
        bene = "ELIHA" not in e and e.startswith("Show") if atteso == "NeverSink" else atteso in e
        print("ok " if bene else "NO ", o["Rarity"], o["Class"], o["BaseType"], "->", e[:90])
        if not bene:
            errori.append(f"prova fallita: {atteso}")
    print(f"{len(miei)} regole personali, {len(prove)} prove, {len(errori)} errori")
    print("\n".join(errori))
    sys.exit(bool(errori))


if __name__ == "__main__":
    main()
