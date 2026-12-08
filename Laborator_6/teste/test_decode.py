"""
Teste unitare pentru decoderul universal (arsenal/forensics/decode.py)
Autor: Istrati Ion, Grupa SI-262
Rulare: pytest -v  SAU  python teste/test_decode.py
"""

import sys
from pathlib import Path
from PIL import Image

RADACINA = Path(__file__).resolve().parent.parent
if str(RADACINA) not in sys.path:
    sys.path.insert(0, str(RADACINA))

from arsenal.forensics.decode import (
    citibil,
    desfa,
    desfa_straturi,
    ghici_strat,
    sparge_hash,
    sparge_xor,
)
from arsenal.forensics.forensics import tip_real
from arsenal.forensics.stego import ascunde_lsb, dezvaluie_lsb


def test_ghici_strat():
    assert ghici_strat("%2Fetc%2Fpasswd") == "url"
    assert ghici_strat("48656c6c6f") == "hex"
    assert ghici_strat("U2FsdXQ=") == "base64"
    assert ghici_strat("text_normal!") == "necunoscut"


def test_base64():
    strat, b = desfa("U2FsdXQ=")
    assert strat == "base64"
    assert b == b"Salut"


def test_hex_si_url():
    strat_hex, b_hex = desfa("48656c6c6f")
    assert strat_hex == "hex"
    assert b_hex == b"Hello"

    strat_url, b_url = desfa("Salut%20UTM%21")
    assert strat_url == "url"
    assert b_url == b"Salut UTM!"


def test_straturi_multiple():
    straturi, rezultat = desfa_straturi("NTM1OTU3NTk=")
    assert straturi == ["base64", "hex"]
    assert rezultat == b"SYWY"


def test_xor_un_octet():
    mesaj_original = b"FLAG{xor_spart_cu_succes}"
    cheie_secreta = 42
    criptat = bytes(b ^ cheie_secreta for b in mesaj_original)
    solutii = sparge_xor(criptat)
    assert len(solutii) > 0
    assert solutii[0] == (42, "FLAG{xor_spart_cu_succes}")


def test_sparge_hash_md5_si_sha256():
    rez_md5 = sparge_hash("5f4dcc3b5aa765d61d8327deb882cf99")
    assert rez_md5["algoritm"] == "md5"
    assert rez_md5["parola"] == "password"

    rez_sha256 = sparge_hash(
        "5e884898da28047151d0e56f8dc6292773603d0d6aabbdd62a11ef721d1542d8"
    )
    assert rez_sha256["algoritm"] == "sha256"
    assert rez_sha256["parola"] == "password"


def test_steganografie_lsb(tmp_path=None):
    dir_lucru = Path(tmp_path) if tmp_path else Path("/tmp")
    gazda = dir_lucru / "test_gazda.png"
    stego = dir_lucru / "test_stego.png"

    Image.new("RGB", (64, 64), color=(120, 180, 210)).save(gazda)
    mesaj = b"FLAG{test_unitar_lsb}"
    ascunde_lsb(str(gazda), mesaj, str(stego))

    assert tip_real(str(stego)) == "png"
    assert dezvaluie_lsb(str(stego)) == mesaj


if __name__ == "__main__":
    test_ghici_strat()
    test_base64()
    test_hex_si_url()
    test_straturi_multiple()
    test_xor_un_octet()
    test_sparge_hash_md5_si_sha256()
    test_steganografie_lsb()
    print("Toate cele 7 teste au trecut cu succes!")
