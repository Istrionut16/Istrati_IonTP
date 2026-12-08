"""
Script de pregatire a fisierelor tinta pentru Laboratorul 6.
Genereaza in directorul probe/:
  - mesaj.txt     (mesaj codat in 3 straturi: URL -> Hex -> Base64)
  - xor.bin       (mesaj criptat cu XOR pe un octet)
  - hashuri.txt   (hash-uri MD5, SHA-1 si SHA-256)
  - wordlist.txt  (dictionar de cuvinte pentru atacul asupra hash-urilor)
  - foto.jpg      (imagine JPEG cu metadate EXIF si coordonate GPS)
  - ascuns.png    (imagine PNG cu arhiva ZIP lipita la coada)
  - challenge.bin (provocare combinata Base64 + XOR pe un octet)

Autor: Istrati Ion, Grupa SI-262 (UTM FCIM - Securitate Informationala)
"""

import base64
import hashlib
import io
import os
import zipfile
from pathlib import Path
from urllib.parse import quote
from PIL import Image
from PIL.TiffImagePlugin import IFDRational


def pregateste_toate(director_probe: str = "probe") -> None:
    out = Path(director_probe)
    out.mkdir(parents=True, exist_ok=True)

    # 1. probe/mesaj.txt (3 straturi imbricate: URL -> Hex -> Base64)
    mesaj_clar = "FLAG{straturi_desfacute_cu_succes_SI262}"
    strat_url = quote(mesaj_clar)
    strat_hex = strat_url.encode("utf-8").hex()
    strat_b64 = base64.b64encode(strat_hex.encode("utf-8")).decode("ascii")
    (out / "mesaj.txt").write_text(strat_b64 + "\n", encoding="utf-8")

    # 2. probe/xor.bin (XOR cu cheie de 1 octet: 90 / 0x5A)
    mesaj_xor = b"FLAG{xor_pe_un_octet_spart_la_lab6}"
    cheie_xor = 90
    (out / "xor.bin").write_bytes(bytes(b ^ cheie_xor for b in mesaj_xor))

    # 3. probe/wordlist.txt si probe/hashuri.txt
    cuvinte = [
        "123456",
        "password",
        "admin",
        "qwerty",
        "moldova",
        "chisinau",
        "securitate",
        "utm2026",
        "parola123",
        "forensics",
        "cybersec",
        "steganografie",
    ]
    (out / "wordlist.txt").write_text("\n".join(cuvinte) + "\n", encoding="utf-8")

    hashuri = [
        hashlib.md5(b"securitate").hexdigest(),
        hashlib.sha1(b"utm2026").hexdigest(),
        hashlib.sha256(b"forensics").hexdigest(),
    ]
    (out / "hashuri.txt").write_text("\n".join(hashuri) + "\n", encoding="utf-8")

    # 4. probe/foto.jpg (EXIF + coordonate GPS UTM FCIM Chisinau: 47°03'41.8"N, 28°52'02.3"E)
    img_jpg = Image.new("RGB", (320, 240), color=(45, 95, 145))
    exif = img_jpg.getexif()
    exif[271] = "Canon"
    exif[272] = "Canon EOS R50"
    exif[306] = "2026:12:08 10:15:00"
    exif[34853] = {
        1: "N",
        2: (IFDRational(47, 1), IFDRational(3, 1), IFDRational(418, 10)),
        3: "E",
        4: (IFDRational(28, 1), IFDRational(52, 1), IFDRational(23, 10)),
    }
    img_jpg.save(out / "foto.jpg", format="JPEG", exif=exif)

    # 5. probe/ascuns.png (imagine PNG + arhiva ZIP lipita la coada)
    buf_png = io.BytesIO()
    Image.new("RGB", (120, 120), color=(200, 100, 80)).save(buf_png, format="PNG")
    buf_zip = io.BytesIO()
    with zipfile.ZipFile(buf_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("indicii.txt", "FLAG{arhiva_ascunsa_extrasa_prin_carving}")
    (out / "ascuns.png").write_bytes(buf_png.getvalue() + buf_zip.getvalue())

    # 6. probe/challenge.bin (Bonus: Base64 peste XOR cu cheia 55 / 0x37)
    mesaj_chal = b"FLAG{bonus_challenge_bin_rezolvat}"
    chal_xor = bytes(b ^ 0x37 for b in mesaj_chal)
    (out / "challenge.bin").write_bytes(base64.b64encode(chal_xor))

    print(f"[OK] Fisierele de proba au fost generate in '{out}/'")


if __name__ == "__main__":
    pregateste_toate()
