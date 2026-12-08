import sys
from pathlib import Path
from PIL import Image

RADACINA = Path(__file__).resolve().parent.parent
if str(RADACINA) not in sys.path:
    sys.path.insert(0, str(RADACINA))

from arsenal.forensics.decode import desfa, desfa_straturi, ghici_strat, sparge_hash, sparge_xor
from arsenal.forensics.forensics import tip_real
from arsenal.forensics.stego import ascunde_lsb, dezvaluie_lsb


def test_base64():
    strat, b = desfa("U2FsdXQ=")
    assert strat == "base64"
    assert b == b"Salut"


def test_straturi_si_xor():
    assert ghici_strat("%2Fetc") == "url"
    assert ghici_strat("48656c6c6f") == "hex"
    straturi, rez = desfa_straturi("NTM1OTU3NTk=")
    assert straturi == ["base64", "hex"]
    assert rez == b"SYWY"

    criptat = bytes(b ^ 0x80 for b in b"FLAG{test_xor}")
    sol = sparge_xor(criptat)
    assert sol[0] == (128, "FLAG{test_xor}")


def test_hash_si_lsb():
    cale_wl = RADACINA / "probe" / "wordlist.txt"
    r = sparge_hash("5f4dcc3b5aa765d61d8327deb882cf99", str(cale_wl))
    assert r["algoritm"] == "md5"
    assert r["parola"] == "password"

    gazda = Path("/tmp/test_gazda_lab6.png")
    stego = Path("/tmp/test_stego_lab6.png")
    Image.new("RGB", (64, 64), (10, 20, 30)).save(gazda)
    ascunde_lsb(str(gazda), b"FLAG{lsb_ok}", str(stego))
    assert tip_real(str(stego)) == "png"
    assert dezvaluie_lsb(str(stego)) == b"FLAG{lsb_ok}"


if __name__ == "__main__":
    test_base64()
    test_straturi_si_xor()
    test_hash_si_lsb()
    print("3 passed")
