import re
from arsenal.web.client import cere

WORDLIST_IMPLICITA = [
    "admin",
    "login",
    "backup",
    "config",
    "test",
    "uploads",
    "phpmyadmin",
]


def incarca_wordlist(cale):
    if not cale:
        return list(WORDLIST_IMPLICITA)
    with open(cale, encoding="utf-8") as f:
        return [linie.strip() for linie in f if linie.strip()]


def amprenta_antete(raspuns):
    return {
        "cod": raspuns.status_code,
        "server": raspuns.headers.get("Server"),
        "x_powered_by": raspuns.headers.get("X-Powered-By"),
    }


def extrage_robots(tinta):
    r = cere(tinta.rstrip("/") + "/robots.txt")
    if r.status_code != 200:
        return []
    return [
        linie.strip()
        for linie in r.text.splitlines()
        if "Disallow:" in linie
    ]


def cauta_directoare(tinta, cuvinte):
    baza = tinta.rstrip("/")
    gasite = []
    interzise = []
    for c in cuvinte:
        r = cere(f"{baza}/{c}")
        if r.status_code == 200:
            gasite.append(c)
        elif r.status_code == 403:
            print("interzis (interesant):", c)
            interzise.append(c)
    return gasite, interzise


def extrage_linkuri(html):
    linkuri = re.findall(r'href="([^"]+)"', html)
    return sorted(set(linkuri))
