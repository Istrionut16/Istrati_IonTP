import argparse
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from arsenal.web.client import cere
from arsenal.web.descoperire import (
    amprenta_antete,
    cauta_directoare,
    extrage_linkuri,
    extrage_robots,
    incarca_wordlist,
)


def executa_recon(tinta, cale_wordlist=None):
    baza = tinta.rstrip("/")
    r = cere(baza + "/")
    antete = amprenta_antete(r)
    print("cod:", antete["cod"])
    print("Server:", antete["server"])
    print("X-Powered-By:", antete["x_powered_by"])

    disallow = extrage_robots(baza)
    for linie in disallow:
        print(linie)

    cuvinte = incarca_wordlist(cale_wordlist)
    gasite, interzise = cauta_directoare(baza, cuvinte)
    print("gasite:", gasite)

    linkuri = extrage_linkuri(r.text)
    print("linkuri:", set(linkuri))

    return {
        "tinta": baza,
        "server": antete["server"],
        "x_powered_by": antete["x_powered_by"],
        "robots_disallow": disallow,
        "directoare": gasite,
        "interzise_403": interzise,
        "linkuri": linkuri,
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("tinta")
    p.add_argument("--wordlist", default=None)
    p.add_argument("--iesire", default="arsenal/web/fisa.json")
    a = p.parse_args()

    fisa = executa_recon(a.tinta, a.wordlist)
    os.makedirs(os.path.dirname(os.path.abspath(a.iesire)), exist_ok=True)
    with open(a.iesire, "w", encoding="utf-8") as f:
        json.dump(fisa, f, indent=2)
    print("fisa salvata:", fisa)


if __name__ == "__main__":
    main()
