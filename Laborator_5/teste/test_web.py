import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from arsenal.web.aparare_sql import demonstratie_aparare
from arsenal.web.client import exista
from arsenal.web.descoperire import extrage_linkuri


def test_exista():
    assert exista("http://example.com/")


def test_lipsa():
    assert not exista("http://example.com/zzz")


def test_aparare_si_linkuri():
    sigur, legitim = demonstratie_aparare()
    assert sigur == []
    assert legitim == [("ana", "x")]
    html = '<a href="/login">Login</a><a href="/login">Login</a><a href="/about">About</a>'
    assert extrage_linkuri(html) == ["/about", "/login"]
