#!/usr/bin/env python3
"""Genera data/filtro.json: legenda dei colori del filtro oggetti, mostrata nella pagina Crafting.
Uso: python3 tools/filtro/genera_legenda.py   (dopo ogni genera_filtro.py)
I colori, le icone e i suoni sono letti dal filtro; i testi stanno qui sotto.
"""
import json
import re
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
NOME = "Eliha_Infernalist"
FILTRO = RADICE / "filtro" / f"{NOME}.filter"

# Colore che il gioco usa per il testo se il filtro non lo imposta
TESTO_BASE = {"raro": "255 255 119", "magico": "136 136 255", "bianco": "200 200 200"}

# (testo da cercare nella riga Show, esempio, rarita di base, significato, cosa fare)
ELIHA = [
    ("ELIHA gemma abilita", "Greater Desert Rune", "", "Ti serve per la build",
     "Raccogli sempre: gemme di livello 9 o più, supporti di livello 3 o più, rune Desert e Glacial, essenze Insulation, Thawing e the Body, rari di tier alto che puoi indossare."),
    ("ELIHA raro con Energy Shield", "Rattling Sceptre", "raro", "Raro da guardare",
     "Raccogli e identifica: armature con Energy Shield senza evasione, scettri, focus, anelli, amuleti e cinture."),
    ("ELIHA base da crafting, pezzo da rifare", "Intricate Gloves", "", "Base per un pezzo da rifare",
     "Raccogli: è una base di questa pagina per guanti, stivali o focus, con il livello oggetto giusto."),
    ("ELIHA base da crafting, livello", "Plate Belt", "bianco", "Base per gli altri pezzi",
     "Raccogli se quel pezzo ti serve: è una base di questa pagina per corazza, elmo, cintura, scettro, anelli o amuleto."),
    ("ELIHA con castoni", "Leather Vest", "bianco", "Da smontare o disincantare",
     "Con castoni o qualità va al Salvage Bench, se è raro va dal mercante (Disenchant). Hanno questo colore anche i frammenti di orb già pronti."),
    ("ELIHA magico piccolo", "Suede Bracers", "magico", "Magico piccolo",
     "Disincantalo se hai posto: dà un Transmutation Shard."),
    ("ELIHA bianco senza castoni", "Crude Bow", "bianco", "Lascialo a terra",
     "Bianchi senza castoni né qualità e magici ingombranti."),
]
NEVERSINK = [
    ("$type->currency $tier->s ", "Divine Orb", "", "I più preziosi", "Divine, Annulment, Perfect Jeweller's e gli unici migliori."),
    ("$type->currency $tier->b ", "Chaos Orb", "", "Valuta di valore", "Chaos Orb. Con il testo bianco vale ancora di più, per esempio Orb of Chance."),
    ("$type->currency $tier->c ", "Exalted Orb", "", "Valuta da tenere", "Exalted, Alchemy, Vaal, Lesser e Greater Jeweller's, Scrap, Etcher e Whetstone."),
    ("$type->currency->leveling $tier->rare", "Regal Orb", "", "Valuta utile", "Regal, Artificer's Orb, altre rune ed essenze."),
    ("$type->currency->leveling $tier->magic", "Orb of Transmutation", "", "Valuta comune", "Transmutation e Augmentation: servono in ogni passaggio a magico."),
    ("$tier->skillcampaign", "Uncut Skill Gem", "", "Gemma grezza", "Abilità e Spirito sotto il livello 9, supporti sotto il livello 3."),
    ("$type->uniques $tier->earlyleague", "Enlightened Robe", "", "Unico", "Raccogli: se non lo usi, disincantalo."),
    ("$type->currency $tier->restex", "Oggetto nuovo", "", "Sconosciuto al filtro", "Raccogli e controlla: è un oggetto aggiunto dopo il filtro."),
]


def blocchi():
    lista, corrente = [], None
    for riga in FILTRO.read_text(encoding="utf-8").splitlines():
        if re.match(r"(Show|Hide)\b", riga):
            corrente = (riga + " ", {})
            lista.append(corrente)
        elif re.match(r"#(Show|Hide)\b", riga):
            corrente = None
        elif corrente and riga.strip() and not riga.startswith("#"):
            chiave, _, valore = riga.strip().partition(" ")
            corrente[1][chiave] = valore
    return lista


def rgba(valore):
    if not valore:
        return None
    n = [int(x) for x in valore.split()]
    return f"rgba({n[0]},{n[1]},{n[2]},{round((n[3] if len(n) > 3 else 255) / 255, 2)})"


def voce(tutti, cerca, esempio, rarita, titolo, testo):
    trovati = [b for riga, b in tutti if cerca in riga]
    if not trovati:
        raise SystemExit(f"Regola non trovata nel filtro: {cerca}")
    b = trovati[0]
    icona = b.get("MinimapIcon", "").split()
    return {"esempio": esempio, "titolo": titolo, "testo": testo,
            "colore": rgba(b.get("SetTextColor") or TESTO_BASE.get(rarita, "200 200 200")),
            "bordo": rgba(b.get("SetBorderColor")), "sfondo": rgba(b.get("SetBackgroundColor") or "0 0 0 240"),
            "icona": {"grande": icona[0] == "0", "colore": icona[1], "forma": icona[2]} if icona else None,
            "suono": "PlayAlertSound" in b}


tutti = blocchi()
testa = FILTRO.read_text(encoding="utf-8")[:4000]
dati = {
    "schema": "filtro/v1",
    "nome": NOME,
    "base": "NeverSink " + re.search(r"VERSION:\s+(\S+)", testa).group(1),
    "aggiornato": re.search(r"Dati crafting del (\d{4}-\d{2}-\d{2})", testa).group(1),
    "eliha": [voce(tutti, *v) for v in ELIHA],
    "neversink": [voce(tutti, *v) for v in NEVERSINK],
    "note": [
        "Arancio e grigio valgono fino alle zone di livello 64, il viola fino al 75. Dopo restano i colori NeverSink.",
        "Il filtro non legge gli affissi dei pezzi da identificare e non conta i 3 pezzi uguali per il Forgemaster's Bench.",
    ],
}
(RADICE / "data" / "filtro.json").write_text(json.dumps(dati, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(dati["eliha"]), "colori di Eliha,", len(dati["neversink"]), "di NeverSink")
