"""
Lucrarea A: Decoder universal & spargere XOR / Hash-uri
Autor: Istrati Ion, Grupa SI-262 (UTM FCIM - Securitate Informationala)
Disciplina: S.O.001 Tehnici de Programare - Laboratorul 6
"""

import argparse
import base64
import binascii
import hashlib
import json
import os
import re
from pathlib import Path
from urllib.parse import unquote


# ==============================================================================
# A1. Text si octeti: incalzirea
# ==============================================================================
def incalzire_octeti() -> dict:
    """Demonstreaza diferenta dintre text (str) si octeti (bytes) si conversia hex."""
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


# ==============================================================================
# A2. Recunoasterea stratului dupa forma
# ==============================================================================
def ghici_strat(s: str) -> str:
    """
    Clasifica tipul de codare al unui sir dupa caracterele continute.
    Ordinea verificarilor este critica: URL -> hex -> base64 -> necunoscut.
    """
    s = s.strip()
    if not s:
        return "necunoscut"

    # 1. URL encoding (contine cel putin o secventa %XX)
    if re.search(r"%[0-9a-fA-F]{2}", s):
        return "url"

    # 2. Hexadecimal (doar 0-9, a-f, A-F si lungime para)
    if len(s) % 2 == 0 and re.fullmatch(r"[0-9a-fA-F]+", s):
        return "hex"

    # 3. Base64 (alfabet A-Za-z0-9+/ cu padding optional = sau ==, lungime multiplu de 4)
    if len(s) % 4 == 0 and re.fullmatch(r"[A-Za-z0-9+/]+={0,2}", s):
        return "base64"

    return "necunoscut"


# ==============================================================================
# A3. Desfacerea unui singur strat recunoscut
# ==============================================================================
def desfa(s: str) -> tuple[str, bytes]:
    """
    Identifica stratul de codare al sirului s si il decodeaza in octeti (bytes).
    Returneaza tuplul (strat_identificat, rezultat_bytes).
    """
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


# ==============================================================================
# A4. Straturi multiple, decodate intr-o bucla
# ==============================================================================
def citibil(b: bytes) -> bool:
    """Returneaza True daca toti octetii sunt caractere ASCII imprimabile (32..126)."""
    if not b:
        return False
    return all(32 <= c < 127 for c in b)


def desfa_straturi(s: str, max_pasi: int = 10) -> tuple[list[str], bytes]:
    """
    Decodeaza repetat straturi imbricate (base64, hex, url) pana la obtinerea
    textului clar sau pana la atingerea limitei max_pasi.
    """
    curent = s.strip()
    straturi_gasite: list[str] = []
    ultimul_rezultat = curent.encode("utf-8")

    for _ in range(max_pasi):
        strat = ghici_strat(curent)
        if strat == "necunoscut":
            break

        strat_aplicat, octeti_decodati = desfa(curent)
        if strat_aplicat == "necunoscut":
            break

        octeti_curati = octeti_decodati.strip(b"\r\n")
        # Daca avem deja un strat citibil si o noua decodare produce octeti neimprimabili,
        # inseamna ca textul anterior era deja mesajul clar (ex: cuvant de 4 litere).
        if straturi_gasite and not citibil(octeti_curati):
            break

        straturi_gasite.append(strat_aplicat)
        ultimul_rezultat = octeti_curati

        try:
            curent = octeti_curati.decode("utf-8")
        except UnicodeDecodeError:
            break

    return straturi_gasite, ultimul_rezultat


# ==============================================================================
# A5. Spargere XOR cu cheie de un octet (forta bruta 0..255)
# ==============================================================================
def _scor_text(b: bytes) -> int:
    """Calculeaza un scor de lizibilitate pentru a ordona candidatii XOR."""
    scor = 0
    text = b.decode("ascii", errors="ignore")
    if "FLAG{" in text or "flag{" in text:
        scor += 25
    for idx, ch in enumerate(text):
        if "a" <= ch <= "z" or ch == " ":
            scor += 4
        elif "A" <= ch <= "Z":
            prev_is_lower = idx > 0 and ("a" <= text[idx - 1] <= "z")
            scor += 1 if prev_is_lower else 3
        elif ch in "0123456789{}_-.,!?:;()'\"":
            scor += 2
        elif ch in "`~|\\^@#$%&*<>[]":
            scor -= 4
    return scor


def sparge_xor(date: bytes) -> list[tuple[int, str]]:
    """
    Incearca toate cele 256 de chei posibile (1 octet) si returneaza
    solutiile citibile sortate descrescator dupa scorul de text natural.
    """
    candidati: list[tuple[int, int, str]] = []
    for k in range(256):
        clar = bytes(b ^ k for b in date)
        clar_curat = clar.strip(b"\r\n")
        if citibil(clar_curat):
            text = clar_curat.decode("ascii")
            candidati.append((_scor_text(clar_curat), k, text))

    candidati.sort(key=lambda item: item[0], reverse=True)
    return [(k, text) for _, k, text in candidati]


# ==============================================================================
# A6. Spargere hash prin dictionar (MD5 / SHA-1 / SHA-256)
# ==============================================================================
ALGORITMI_HASH = {
    32: ("md5", hashlib.md5),
    40: ("sha1", hashlib.sha1),
    64: ("sha256", hashlib.sha256),
    128: ("sha512", hashlib.sha512),
}

WORDLIST_IMPLICITA = [
    "123456", "password", "admin", "qwerty", "letmein", "welcome",
    "monkey", "dragon", "master", "secret", "parola", "moldova",
    "chisinau", "utm", "cyber", "security", "student", "forensics",
    "stego", "hacker", "root", "toor", "pass123", "admin123",
    "12345678", "123456789", "qwerty123", "iloveyou", "sunshine",
    "securitate", "utm2026", "parola123", "cybersec", "steganografie",
]


def sparge_hash(tinta: str, cale_wordlist: str = "probe/wordlist.txt") -> dict:
    """
    Identifica tipul hash-ului dupa lungime si cauta parola corespunzatoare
    in fisierul wordlist (cu lista implicita de rezerva).
    """
    tinta_curata = tinta.strip().lower()
    info = ALGORITMI_HASH.get(len(tinta_curata))
    if not info:
        return {
            "hash": tinta_curata,
            "algoritm": "necunoscut",
            "parola": None,
        }

    nume_alg, functie_hash = info

    cuvinte: list[str] = []
    if cale_wordlist and os.path.exists(cale_wordlist):
        with open(cale_wordlist, "r", encoding="latin1") as f:
            cuvinte.extend(linie.strip() for linie in f if linie.strip())
    for cuv_imp in WORDLIST_IMPLICITA:
        if cuv_imp not in cuvinte:
            cuvinte.append(cuv_imp)

    for cuv in cuvinte:
        digest = functie_hash(cuv.encode("utf-8")).hexdigest()
        if digest == tinta_curata:
            return {
                "hash": tinta_curata,
                "algoritm": nume_alg,
                "parola": cuv,
            }

    return {
        "hash": tinta_curata,
        "algoritm": nume_alg,
        "parola": None,
    }


# ==============================================================================
# Bonus: Rezolvare probe/challenge.bin (Encoding + XOR + Hash)
# ==============================================================================
def rezolva_challenge(cale_challenge: str = "probe/challenge.bin") -> dict:
    """Desface un fisier combinat (strat de encoding peste XOR pe un octet)."""
    raw = Path(cale_challenge).read_bytes().strip()
    try:
        text_initial = raw.decode("utf-8")
        straturi, date_intermediare = desfa_straturi(text_initial)
    except UnicodeDecodeError:
        straturi = []
        date_intermediare = raw

    rezultate_xor = sparge_xor(date_intermediare)
    cheie, mesaj = rezultate_xor[0] if rezultate_xor else (None, None)
    return {
        "straturi_encoding": straturi,
        "cheie_xor": cheie,
        "mesaj_clar": mesaj,
        "sha256_mesaj": hashlib.sha256(mesaj.encode()).hexdigest() if mesaj else None,
    }


# ==============================================================================
# A7. Interfata CLI (argparse) si salvarea fisei JSON
# ==============================================================================
def main() -> None:
    parser = argparse.ArgumentParser(
        description="Decoder universal forensics (A1-A7) - Istrati Ion, SI-262"
    )
    parser.add_argument(
        "intrare",
        nargs="?",
        default="probe/mesaj.txt",
        help="Sirul de decodat sau calea catre fisier (implicit: probe/mesaj.txt)",
    )
    parser.add_argument(
        "--fisier",
        action="store_true",
        help="Trateaza argumentul intrare ca o cale de fisier",
    )
    parser.add_argument(
        "--a1",
        action="store_true",
        help="Ruleaza demonstratia A1 (text, octeti si conversie hex)",
    )
    parser.add_argument(
        "--xor",
        action="store_true",
        help="Ruleaza spargerea XOR pe un octet asupra fisierului de intrare",
    )
    parser.add_argument(
        "--hash",
        action="store_true",
        help="Ruleaza spargerea prin dictionar pentru hash-ul/hash-urile din intrare",
    )
    parser.add_argument(
        "--challenge",
        action="store_true",
        help="Rezolva fisierul combinat probe/challenge.bin",
    )
    parser.add_argument(
        "--wordlist",
        default="probe/wordlist.txt",
        help="Calea catre fisierul wordlist (implicit: probe/wordlist.txt)",
    )
    parser.add_argument(
        "--iesire",
        default="arsenal/forensics/fisa.json",
        help="Calea fisierului JSON de iesire (implicit: arsenal/forensics/fisa.json)",
    )
    args = parser.parse_args()

    if args.a1:
        rez_a1 = incalzire_octeti()
        print(f"[A1] Text: {rez_a1['text']} | Bytes: {rez_a1['bytes']} | b[0]: {rez_a1['primul_octet']}")
        print(f"[A1] Hex:  {rez_a1['hex']} | Refacut: {rez_a1['refacut']}")
        return

    if args.challenge:
        cale = args.intrare if os.path.exists(args.intrare) else "probe/challenge.bin"
        rez_ch = rezolva_challenge(cale)
        print(f"[BONUS] Straturi: {rez_ch['straturi_encoding']} | Cheie XOR: {rez_ch['cheie_xor']}")
        print(f"[BONUS] Mesaj:    {rez_ch['mesaj_clar']}")
        print(f"[BONUS] SHA-256:  {rez_ch['sha256_mesaj']}")
        return

    if args.xor:
        date = (
            Path(args.intrare).read_bytes()
            if (args.fisier or os.path.exists(args.intrare))
            else args.intrare.encode("utf-8")
        )
        solutii = sparge_xor(date)
        for cheie, text in solutii:
            print(f"[XOR] Cheie: {cheie} (0x{cheie:02x}) -> {text}")
        fisa = {
            "mod": "xor",
            "intrare": args.intrare,
            "strat": f"xor_1byte (cheie={solutii[0][0]})" if solutii else "necunoscut",
            "rezultat": solutii[0][1] if solutii else "",
        }
    elif args.hash:
        if args.fisier or os.path.exists(args.intrare):
            linii = [
                l.strip()
                for l in Path(args.intrare).read_text(encoding="utf-8").splitlines()
                if l.strip()
            ]
        else:
            linii = [args.intrare.strip()]
        rezultate_hash = [sparge_hash(h, args.wordlist) for h in linii]
        for r in rezultate_hash:
            print(f"[HASH] {r['algoritm'].upper()} ({r['hash']}) -> parola: {r['parola']}")
        fisa = {
            "mod": "hash",
            "intrare": args.intrare,
            "strat": rezultate_hash[0]["algoritm"] if rezultate_hash else "necunoscut",
            "rezultat": rezultate_hash,
        }
    else:
        if args.fisier or os.path.exists(args.intrare):
            continut_bytes = Path(args.intrare).read_bytes()
            text_intrare = continut_bytes.decode("utf-8", errors="replace").strip()
        else:
            text_intrare = args.intrare.strip()

        straturi, rezultat_bytes = desfa_straturi(text_intrare)
        rezultat_text = rezultat_bytes.decode("utf-8", errors="replace")
        strat_final = " -> ".join(straturi) if straturi else "necunoscut"

        print(f"[DECODE] Straturi detectate: {strat_final}")
        print(f"[DECODE] Rezultat decodat:   {rezultat_text}")

        fisa = {
            "intrare": args.intrare,
            "strat": strat_final,
            "straturi": straturi,
            "rezultat": rezultat_text,
        }

    cale_iesire = Path(args.iesire)
    cale_iesire.parent.mkdir(parents=True, exist_ok=True)
    cale_iesire.write_text(json.dumps(fisa, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[OK] Fisa salvata in {cale_iesire}")


if __name__ == "__main__":
    main()
