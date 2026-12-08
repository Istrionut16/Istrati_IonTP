import argparse
import os
from arsenal.windows.colectie import Inventar
from arsenal.windows.incarcare import evenimente_din_json, procese_din_json
from arsenal.windows.modele import CAI_SUSPECTE, Eveniment, Proces, SUSPECTE_ID
from arsenal.windows.raportare import formateaza_json, formateaza_text


def main():
    p = argparse.ArgumentParser()
    p.add_argument("capturi")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    inv = Inventar.din_json(os.path.join(a.capturi, "procese.json"))
    ev = evenimente_din_json(os.path.join(a.capturi, "evenimente.json"))
    alarma = [e for e in ev if e.e_suspect()]
    if a.json:
        print(formateaza_json(inv, ev, alarma))
    else:
        print(formateaza_text(inv, ev, alarma))


if __name__ == "__main__":
    main()
