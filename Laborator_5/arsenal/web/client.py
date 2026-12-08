import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import requests
from arsenal.comun import TIMEOUT

SESIUNE = requests.Session()
SESIUNE.headers.update({"User-Agent": "Mozilla/5.0 (Lab5-Security-Client)"})


def cere(url, **kw):
    return SESIUNE.get(url, timeout=TIMEOUT, **kw)


def exista(url):
    try:
        return cere(url).status_code == 200
    except requests.RequestException:
        return False
