import argparse
import base64
import binascii
import hashlib
import json
import os
import re
from pathlib import Path
from urllib.parse import unquote


def incalzire_octeti():
    s = "Salut"
    b = s.encode("utf-8")
    hex_str = b.hex()
    b_refacut = bytes.fromhex(hex_str)
    return {
        "text": s,
        "bytes": repr(b),
        "primul_octet": b[0],
        "hex": hex_str,
        "refacut": repr(b_refacut),
    }


def ghici_strat(s):
    s = s.strip()
    if not s:
        return "necunoscut"
    if re.search(r"%[0-9a-fA-F]{2}", s):
        return "url"
    if len(s) % 2 == 0 and re.fullmatch(r"[0-9a-fA-F]+", s):
        return "hex"
    if len(s) % 4 == 0 and re.fullmatch(r"[A-Za-z0-9+/]+={0,2}", s):
        return "base64"
    return "necunoscut"


def desfa(s):
    s_curat = s.strip()
    strat = ghici_strat(s_curat)
    try:
        if strat == "base64":
            return strat, base64.b64decode(s_curat, validate=True)
        if strat == "hex":
            return strat, bytes.fromhex(s_curat)
        if strat == "url":
            return strat, unquote(s_curat).encode("utf-8")
    except (binascii.Error, ValueError):
        return "necunoscut", s_curat.encode("utf-8")
    return "necunoscut", s_curat.encode("utf-8")


def citibil(b):
    if not b:
        return False
    return all(32 <= c < 127 for c in b)


def desfa_straturi(s, max_pasi=10):
    curent = s.strip()
    straturi_gasite = []
    ultimul_rezultat = curent.encode("utf-8")

    for _ in range(max_pasi):
        strat = ghici_strat(curent)
        if strat == "necunoscut":
            break
        strat_aplicat, octeti_decodati = desfa(curent)
        if strat_aplicat == "necunoscut":
            break
        octeti_curati = octeti_decodati.strip(b"\r\n")
        if straturi_gasite and not citibil(octeti_curati):
            break
        straturi_gasite.append(strat_aplicat)
        ultimul_rezultat = octeti_curati
        try:
            curent = octeti_curati.decode("utf-8")
        except UnicodeDecodeError:
            break

    return straturi_gasite, ultimul_rezultat


def sparge_xor(date):
    rezultate = []
    for k in range(256):
        clar = bytes(b ^ k for b in date)
        clar_curat = clar.strip(b"\r\n")
        if citibil(clar_curat):
            rezultate.append((k, clar_curat.decode("ascii")))
    return rezultate


ALGORITMI_HASH = {
    32: ("md5", hashlib.md5),
    40: ("sha1", hashlib.sha1),
    64: ("sha256", hashlib.sha256),
}


def sparge_hash(tinta, cale_wordlist="probe/wordlist.txt"):
    tinta_curata = tinta.strip().lower()
    info = ALGORITMI_HASH.get(len(tinta_curata))
    if not info:
        return {"hash": tinta_curata, "algoritm": "necunoscut", "parola": None}

    nume_alg, functie_hash = info
    if os.path.exists(cale_wordlist):
        with open(cale_wordlist, "r", encoding="latin1") as f:
            for linie in f:
                cuv = linie.strip()
                if cuv and functie_hash(cuv.encode("utf-8")).hexdigest() == tinta_curata:
                    return {"hash": tinta_curata, "algoritm": nume_alg, "parola": cuv}

    return {"hash": tinta_curata, "algoritm": nume_alg, "parola": None}


def rezolva_challenge(cale_challenge="probe/challenge.bin"):
    raw = Path(cale_challenge).read_bytes().strip()
    straturi, date_intermediare = desfa_straturi(raw.decode("utf-8"))
    rezultate_xor = sparge_xor(date_intermediare)
    cheie, mesaj = rezultate_xor[0] if rezultate_xor else (None, None)
    return {
        "straturi_encoding": straturi,
        "cheie_xor": cheie,
        "cheie_hex": hex(cheie) if cheie is not None else None,
        "mesaj_clar": mesaj,
        "md5_mesaj": hashlib.md5(mesaj.encode("utf-8")).hexdigest() if mesaj else None,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("intrare", nargs="?", default="probe/mesaj.txt")
    parser.add_argument("--fisier", action="store_true")
    parser.add_argument("--a1", action="store_true")
    parser.add_argument("--xor", action="store_true")
    parser.add_argument("--hash", action="store_true")
    parser.add_argument("--challenge", action="store_true")
    parser.add_argument("--wordlist", default="probe/wordlist.txt")
    parser.add_argument("--iesire", default="arsenal/forensics/fisa.json")
    args = parser.parse_args()

    if args.a1:
        r = incalzire_octeti()
        print(f"bytes: {r['bytes']} | b[0]: {r['primul_octet']} | hex: {r['hex']} | refacut: {r['refacut']}")
        return

    if args.challenge:
        rez = rezolva_challenge(args.intrare if os.path.exists(args.intrare) else "probe/challenge.bin")
        print(f"straturi: {rez['straturi_encoding']} | cheie: {rez['cheie_xor']} ({rez['cheie_hex']})")
        print(f"mesaj: {rez['mesaj_clar']}")
        print(f"md5: {rez['md5_mesaj']}")
        return

    if args.xor:
        date = Path(args.intrare).read_bytes() if (args.fisier or os.path.exists(args.intrare)) else args.intrare.encode("utf-8")
        solutii = sparge_xor(date)
        for cheie, text in solutii:
            print(f"cheie: {cheie} ({hex(cheie)}) -> {text}")
        fisa = {
            "intrare": args.intrare,
            "strat": f"xor (cheie={solutii[0][0]})" if solutii else "necunoscut",
            "rezultat": solutii[0][1] if solutii else "",
        }
    elif args.hash:
        if args.fisier or os.path.exists(args.intrare):
            linii = [l.strip() for l in Path(args.intrare).read_text(encoding="utf-8").splitlines() if l.strip()]
        else:
            linii = [args.intrare.strip()]
        rezultate = [sparge_hash(h, args.wordlist) for h in linii]
        for r in rezultate:
            print(f"{r['algoritm']} ({r['hash']}) -> gasit: {r['parola']}")
        fisa = {
            "intrare": args.intrare,
            "strat": rezultate[0]["algoritm"] if rezultate else "necunoscut",
            "rezultat": rezultate,
        }
    else:
        if args.fisier or os.path.exists(args.intrare):
            text_intrare = Path(args.intrare).read_bytes().decode("utf-8", errors="replace").strip()
        else:
            text_intrare = args.intrare.strip()

        straturi, rezultat_bytes = desfa_straturi(text_intrare)
        rezultat_text = rezultat_bytes.decode("utf-8", errors="replace")
        strat_final = " -> ".join(straturi) if straturi else "necunoscut"
        print(f"straturi: {strat_final}")
        print(f"rezultat: {rezultat_text}")
        fisa = {
            "intrare": args.intrare,
            "strat": strat_final,
            "rezultat": rezultat_text,
        }

    cale_iesire = Path(args.iesire)
    cale_iesire.parent.mkdir(parents=True, exist_ok=True)
    cale_iesire.write_text(json.dumps(fisa, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Fisa salvata in {cale_iesire}")


if __name__ == "__main__":
    main()
