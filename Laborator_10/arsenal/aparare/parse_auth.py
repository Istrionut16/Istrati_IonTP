import sys
from collections import Counter
from arsenal.aparare.tipare import TIPAR_ESEC


def esec(linie):
    m = TIPAR_ESEC.search(linie)
    if m is None:
        return None
    return (m.group(1), m.group(2))


def citeste_esecuri(cale):
    esecuri = []
    try:
        f = open(cale, encoding="utf-8")
    except FileNotFoundError:
        print("nu gasesc", cale)
        return esecuri
    with f:
        for linie in f:
            r = esec(linie)
            if r is not None:
                esecuri.append({"user": r[0], "ip": r[1]})
    return esecuri


def pe_ip(esecuri):
    return Counter(e["ip"] for e in esecuri)


def main():
    cale = sys.argv[1] if len(sys.argv) > 1 else "arsenal/aparare/start/auth.log"
    esecuri = citeste_esecuri(cale)
    counts = pe_ip(esecuri)
    print(f"Esecuri de autentificare: {len(esecuri)}")
    for ip, n in counts.most_common():
        print(f"  {ip}: {n}")


if __name__ == "__main__":
    main()
