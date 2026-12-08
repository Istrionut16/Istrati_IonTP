import os
import sys

DIR_CURENT = os.path.dirname(os.path.abspath(__file__))
if DIR_CURENT in sys.path:
    sys.path.remove(DIR_CURENT)
RADACINA = os.path.abspath(os.path.join(DIR_CURENT, "..", ".."))
if RADACINA not in sys.path:
    sys.path.insert(0, RADACINA)

from arsenal.privesc.diferenta import analizeaza_diferenta
from arsenal.privesc.enum import (
    GTFO,
    enumereaza,
    filtreaza_dupa_risc,
    grupare_dupa_risc,
    nume,
)


def test_doar_ce_e_nou():
    acum = {"a", "b", "c"}
    baza = {"a", "b"}
    assert acum - baza == {"c"}


def test_diferenta_si_periculoase():
    baza, acum, noi, risc, periculoase = analizeaza_diferenta()
    assert len(baza) == 9
    assert len(acum) == 13
    assert noi == {"/bin/cp", "/usr/bin/find", "/usr/bin/nmap", "/usr/bin/vim.basic"}
    assert all(nivel == "mare" for nivel in risc.values())
    assert periculoase == ["/bin/cp", "/usr/bin/find", "/usr/bin/nmap", "/usr/bin/vim.basic"]


def test_enumereaza_si_optionale():
    dir_start = os.path.join(DIR_CURENT, "start")
    raport = enumereaza(dir_start)
    assert len(raport["suid"]) == 13
    assert len([x for x in raport["suid"] if x["risc"] == "mare"]) == 4
    assert len(raport["sudo"]) == 3
    assert len([x for x in raport["sudo"] if x["risc"] == "mare"]) == 2
    assert len(raport["cron"]) == 3
    assert nume("/usr/bin/find") in GTFO

    doar_mari = filtreaza_dupa_risc(raport, "mare")
    assert len(doar_mari["suid"]) == 4
    assert len(doar_mari["sudo"]) == 2
    assert len(doar_mari["cron"]) == 0

    grupuri = grupare_dupa_risc(raport)
    assert len(grupuri["mare"]) == 6


if __name__ == "__main__":
    test_doar_ce_e_nou()
    test_diferenta_si_periculoase()
    test_enumereaza_si_optionale()
    print("3 passed")
