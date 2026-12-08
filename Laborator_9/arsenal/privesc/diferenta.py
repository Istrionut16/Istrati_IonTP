import os
import sys

DIR_CURENT = os.path.dirname(os.path.abspath(__file__))
if DIR_CURENT in sys.path:
    sys.path.remove(DIR_CURENT)
RADACINA = os.path.abspath(os.path.join(DIR_CURENT, "..", ".."))
if RADACINA not in sys.path:
    sys.path.insert(0, RADACINA)

from arsenal.privesc.enum import GTFO, citeste_linii, nume


def cai(fisier):
    if not os.path.exists(fisier):
        alternativ = os.path.join(DIR_CURENT, fisier)
        if os.path.exists(alternativ):
            fisier = alternativ
    return set(citeste_linii(fisier))


def analizeaza_diferenta(cale_baza="start/baza_suid.txt", cale_acum="start/suid.txt"):
    baza = cai(cale_baza)
    acum = cai(cale_acum)
    noi = acum - baza
    risc = {nume(c): ("mare" if nume(c) in GTFO else "normal") for c in noi}
    periculoase = [c for c in sorted(noi) if nume(c) in GTFO]
    return baza, acum, noi, risc, periculoase


def main():
    baza, acum, noi, risc, periculoase = analizeaza_diferenta()
    print("baza:", len(baza), "acum:", len(acum))
    print(len(noi), "SUID noi fata de sistemul curat")
    for c in sorted(noi):
        print(" ", c)
    print("periculoase NOI:", periculoase)


if __name__ == "__main__":
    main()
