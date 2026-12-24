#!/usr/bin/env python3
"""Genera il filtro oggetti di Eliha: regole personali sopra la base NeverSink.

Uso: python3 tools/filtro/genera_filtro.py <NeverSink 1-REGULAR.filter> <uscita.filter>

Le basi da crafting vengono da data/crafting.json (pagina Crafting dell'app): a ogni
aggiornamento di quella pagina basta rilanciare. Le regole personali stanno dopo le
sezioni NeverSink di oro, oggetti rari speciali ed eccezionali, che restano prioritarie.
Le basi per il recupero seguono data/recupero.json.
"""
import json
import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
SEGNO = "# [[0400]] IDENTIFIED MODS: RECOMBINATOR MODS"
CAMPAGNA = "AreaLevel <= 64"

ARMATURE = '"Body Armours" "Boots" "Gloves" "Helmets"'
GIOIELLI = '"Amulets" "Belts" "Rings"'
ARMI = ('"Bows" "Crossbows" "Daggers" "One Hand Maces" "One Hand Swords" "Quarterstaves" "Quivers" '
        '"Spears" "Staves" "Talismans" "Traps" "Two Hand Maces" "Two Hand Swords" "Wands"')
SCUDI = '"Bucklers" "Crest Shields" "Targes" "Tower Shields"'
SMONTABILI = f'{ARMATURE} "Foci" "Sceptres" {ARMI} {SCUDI}'

# Stili. Arancio = build, viola = base da crafting, grigio = da smontare o vendere.
BUILD_TOP = ["SetFontSize 45", "SetTextColor 255 235 200 255", "SetBorderColor 255 140 0 255",
             "SetBackgroundColor 150 45 0 255", "PlayAlertSound 1 300", "PlayEffect Orange",
             "MinimapIcon 0 Orange Star"]
BUILD = ["SetFontSize 42", "SetBorderColor 255 140 0 255", "SetBackgroundColor 90 30 0 255",
         "PlayEffect Orange", "MinimapIcon 1 Orange Diamond"]
CRAFT_TOP = ["SetFontSize 42", "SetTextColor 255 255 255 255", "SetBorderColor 200 110 255 255",
             "SetBackgroundColor 85 20 130 255", "PlayAlertSound 2 300", "PlayEffect Purple",
             "MinimapIcon 1 Purple Hexagon"]
CRAFT = ["SetFontSize 38", "SetBorderColor 200 110 255 255", "SetBackgroundColor 45 10 70 255",
         "PlayEffect Purple Temp", "MinimapIcon 2 Purple Hexagon"]
SMONTA = ["SetFontSize 38", "SetBorderColor 235 235 235 255", "SetBackgroundColor 75 75 75 255"]
VENDI = ["SetFontSize 34", "SetBorderColor 130 130 130 255", "SetBackgroundColor 45 45 45 230"]
SPENTO = ["SetFontSize 28", "SetBorderColor 0 0 0 0", "SetBackgroundColor 20 20 20 150"]


def blocco(nota, condizioni, stile):
    return "\n".join([f"Show # ELIHA {nota}"] + ["\t" + r for r in condizioni + stile]) + "\n"


def nomi(lista):
    return " ".join(f'"{n}"' for n in lista)


def regole_crafting(dati):
    """Una regola per ogni intervallo di livello oggetto e priorita.

    Un gruppo di basi vale dal piu alto fra inizio della fascia e livello a cui cadono le
    basi, fino a quando cominciano a cadere quelle del gruppo successivo.
    """
    gruppi = {}
    for pezzo in dati["pezzi"]:
        inizi = [(max(f["da"], min(b["liv"] for b in p["basi"])), p)
                 for f, p in zip(dati["fasce"], pezzo["percorsi"]) if p]
        for n, (da, percorso) in enumerate(inizi):
            a = inizi[n + 1][0] if n + 1 < len(inizi) else None
            chiave = (da, a or 999, pezzo["verdetto"][0] != "rifai")
            gruppi.setdefault(chiave, set()).update(b["n"] for b in percorso["basi"])
    fuori = []
    for (da, a, secondario), basi in sorted(gruppi.items()):
        cond = ["Corrupted False", "Mirrored False", "Rarity Normal Magic", f"ItemLevel >= {da}"]
        if a != 999:
            cond.append(f"ItemLevel < {a}")
        cond += [f"BaseType == {nomi(sorted(basi))}", "AreaLevel <= 75"]
        testo = "base da crafting" if secondario else "base da crafting, pezzo da rifare"
        fuori.append(blocco(f"{testo}, livello oggetto {da}+", cond, CRAFT if secondario else CRAFT_TOP))
    return fuori


def strato(dati):
    r = []
    titolo = lambda t: r.append("#" + "-" * 60 + f"\n# {t}\n#" + "-" * 60 + "\n")

    titolo("1. BUILD (arancio): gemme, rune ed essenze che servono a Eliha")
    r.append(blocco("gemma abilita o Spirito di livello 9 o piu", ["GemLevel >= 9",
             'BaseType "Uncut Skill Gem" "Uncut Spirit Gem"', CAMPAGNA], BUILD_TOP))
    r.append(blocco("supporto di livello 3 o piu", [
             'BaseType "Uncut Support Gem (Level 3)" "Uncut Support Gem (Level 4)" "Uncut Support Gem (Level 5)"',
             CAMPAGNA], BUILD_TOP))
    r.append(blocco("rune di resistenza a fuoco e freddo", ['Class == "Augment"',
             'BaseType == "Desert Rune" "Greater Desert Rune" "Glacial Rune" "Greater Glacial Rune"',
             CAMPAGNA], BUILD_TOP))
    essenze = [f"{g}Essence of {t}" for t in ("Insulation", "Thawing", "the Body")
               for g in ("Lesser ", "", "Greater ")]
    r.append(blocco("essenze usate nella pagina Crafting", ['Class == "Stackable Currency"',
             f"BaseType == {nomi(essenze)}", CAMPAGNA], BUILD_TOP))

    titolo("2. BUILD (arancio): rari che Eliha puo indossare")
    r.append(blocco("raro di tier alto per la build: armature", ["UnidentifiedItemTier >= 3",
             "BaseEvasion 0", "BaseEnergyShield > 0", "Rarity Rare", f"Class == {ARMATURE}", CAMPAGNA], BUILD_TOP))
    r.append(blocco("raro di tier alto per la build: scettri, focus, gioielli", ["UnidentifiedItemTier >= 3",
             "Rarity Rare", f'Class == "Foci" "Sceptres" {GIOIELLI}', CAMPAGNA], BUILD_TOP))
    r.append(blocco("raro con Energy Shield, senza evasione", ["BaseEvasion 0", "BaseEnergyShield > 0",
             "Rarity Rare", f"Class == {ARMATURE}", CAMPAGNA], BUILD))
    r.append(blocco("scettri, focus e gioielli rari", ["Rarity Rare",
             f'Class == "Foci" "Sceptres" {GIOIELLI}', CAMPAGNA], BUILD))

    titolo("3. CRAFTING (viola): basi bianche e magiche della pagina Crafting")
    r.extend(regole_crafting(dati))

    titolo("4. RECUPERO (grigio): pezzi da smontare o disincantare")
    r.append(blocco("frammenti di orb", ['Class == "Stackable Currency"',
             'BaseType == "Artificer\'s Shard" "Regal Shard" "Transmutation Shard" "Chance Shard"',
             CAMPAGNA], SMONTA))
    r.append(blocco("con castoni: Salvage Bench, Artificer's Shard", ["Sockets >= 1",
             "Rarity Normal Magic Rare", f"Class == {SMONTABILI}", CAMPAGNA], SMONTA))
    r.append(blocco("con qualita: Salvage Bench, Scrap, Etcher o Whetstone", ["Quality >= 1",
             "Rarity Normal Magic Rare", f"Class == {SMONTABILI}", CAMPAGNA], SMONTA))
    r.append(blocco("raro non adatto: mercante, Regal Shard", ["UnidentifiedItemTier <= 3", "Rarity Rare",
             f"Class == {SMONTABILI}", CAMPAGNA], SMONTA))
    r.append(blocco("magico piccolo: mercante, Transmutation Shard", ["Width <= 2", "Height <= 2",
             "Rarity Magic", f"Class == {SMONTABILI}", CAMPAGNA], VENDI))
    r.append(blocco("magico grande: occupa molto spazio per 1 frammento", ["Rarity Magic",
             f"Class == {SMONTABILI}", CAMPAGNA], SPENTO))
    r.append(blocco("bianco senza castoni ne qualita: solo oro", ["Rarity Normal",
             f"Class == {SMONTABILI}", CAMPAGNA], SPENTO))
    return "\n".join(r)


def main():
    base = Path(sys.argv[1]).read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    righe = base.split("\n")
    posti = [i for i, x in enumerate(righe) if x.startswith(SEGNO)]
    # la prima ricorrenza e nell'indice iniziale, la seconda e la sezione vera
    if len(posti) != 2:
        sys.exit(f"Sezione [[0400]] non trovata come previsto: {posti}")
    taglio = posti[1] - 1
    versione = next(x.split(":", 1)[1].strip() for x in righe if x.startswith("# VERSION:"))
    dati = json.loads((RADICE / "data/crafting.json").read_text(encoding="utf-8"))
    testa = (f"# FILTRO DI ELIHA (Infernalist, servitori e fuoco)\n"
             f"# Regole personali (blocchi ELIHA) sopra NeverSink {versione}, livello 1-REGULAR.\n"
             f"# Dati crafting del {dati['aggiornato']}. Generato da tools/filtro/genera_filtro.py.\n"
             f"# Base: Copyright (c) 2026 NeverSink, licenza MIT,\n"
             f"# https://github.com/NeverSinkDev/NeverSink-Filter-for-PoE2 (testo in tools/filtro/LICENSE-NeverSink)\n\n")
    linea = "#" + "=" * 60
    corpo = f"{linea}\n# REGOLE DI ELIHA\n{linea}\n\n{strato(dati)}\n"
    testo = testa + "\n".join(righe[:taglio]) + "\n" + corpo + "\n" + "\n".join(righe[taglio:])
    Path(sys.argv[2]).write_text(testo.replace("\n", "\r\n"), encoding="utf-8", newline="")
    print(f"NeverSink {versione}: {strato(dati).count('Show #')} regole personali, {len(testo)} caratteri")


if __name__ == "__main__":
    main()
