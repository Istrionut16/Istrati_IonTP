from collections import Counter
import pytest
from arsenal.aparare.detector import suspecti
from arsenal.aparare.parse_auth import esec, pe_ip


def test_pragul_taie():
    c = Counter({"a": 13, "b": 2})
    assert suspecti(c, 10) == [("a", 13)]


def test_prag_invalid():
    with pytest.raises(ValueError):
        suspecti({}, 0)


def test_esec_si_numarare():
    assert esec("Jan 10 03:11:58 srv sshd[2010]: Failed password for root from 203.0.113.9 port 51230 ssh2") == ("root", "203.0.113.9")
    assert esec("<linie stricata fara structura>") is None
    counts = pe_ip([{"user": "root", "ip": "203.0.113.9"}, {"user": "ana", "ip": "198.51.100.7"}])
    assert counts["203.0.113.9"] == 1
