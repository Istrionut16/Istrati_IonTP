import argparse
from arsenal.aparare.analiza import suspecti
from arsenal.aparare.parse_auth import citeste_esecuri, pe_ip
from arsenal.aparare.raportare import formateaza_json, formateaza_text


def main():
    p = argparse.ArgumentParser()
    p.add_argument("log")
    p.add_argument("--prag", type=int, default=10)
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    esecuri = citeste_esecuri(a.log)
    counts = pe_ip(esecuri)
    sus = suspecti(counts, a.prag)
    if a.json:
        print(formateaza_json(esecuri, counts, sus))
    else:
        print(formateaza_text(esecuri, counts, sus, a.prag))


if __name__ == "__main__":
    main()
