import json
from arsenal.windows.modele import Eveniment, Proces


def procese_din_json(cale):
    try:
        f = open(cale, encoding="utf-8")
    except FileNotFoundError:
        print("nu gasesc", cale)
        return []
    with f:
        return [Proces(**d) for d in json.load(f)]


def evenimente_din_json(cale):
    try:
        f = open(cale, encoding="utf-8")
    except FileNotFoundError:
        print("nu gasesc", cale)
        return []
    with f:
        return [Eveniment(**d) for d in json.load(f)]
