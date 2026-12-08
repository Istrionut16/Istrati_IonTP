import argparse
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from arsenal.web.aparare_sql import demonstratie_aparare
from arsenal.web.exploit_checks import (
    extrage_hashuri_union,
    testeaza_lfi,
    testeaza_sqli,
)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("tinta", nargs="?", default="http://192.168.56.101")
    p.add_argument("--doar-aparare", action="store_true")
    a = p.parse_args()

    if not a.doar_aparare:
        testeaza_sqli(a.tinta)
        testeaza_lfi(a.tinta)
        extrage_hashuri_union(a.tinta)

    sigur, legitim = demonstratie_aparare()
    print("Aparare parametrizata (payload rau):", sigur)
    print("Aparare parametrizata (utilizator legitim):", legitim)


if __name__ == "__main__":
    main()
