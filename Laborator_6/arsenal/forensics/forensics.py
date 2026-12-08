"""
Lucrarea B (Partea 1): Forensics pe fisiere (B1 - B4)
- B1: Magic bytes (semnatura reala a fisierului, nu extensia)
- B2: Strings (extragere text ASCII imprimabil din fisiere binare)
- B3: Metadate EXIF si coordonate GPS din fotografii
- B4: File carving (extragere arhiva ZIP lipita la coada unei imagini)

Autor: Istrati Ion, Grupa SI-262 (UTM FCIM - Securitate Informationala)
Disciplina: S.O.001 Tehnici de Programare - Laboratorul 6
"""

import argparse
import os
import re
import zipfile
from pathlib import Path
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS


# ==============================================================================
# B1. Magic bytes: tipul real, nu extensia
# ==============================================================================
def tip_real(cale: str) -> str:
    """Citeste primii 8 octeti in mod binar ('rb') si determina tipul real."""
    with open(cale, "rb") as f:
        cap = f.read(8)

    if cap.startswith(b"%PDF"):
        return "pdf"
    if cap.startswith(b"\x89PNG"):
        return "png"
    if cap.startswith(b"\xff\xd8"):
        return "jpeg"
    if cap.startswith(b"PK\x03\x04"):
        return "zip/docx"
    if cap.startswith((b"GIF87a", b"GIF89a")):
        return "gif"
    if cap.startswith(b"Rar!\x1a\x07"):
        return "rar"
    if cap.startswith(b"\x7fELF"):
        return "elf"
    if cap.startswith(b"MZ"):
        return "exe/pe"

    return cap.hex()


# ==============================================================================
# B2. strings: textul citibil dintr-un binar
# ==============================================================================
def extrage_strings(cale: str, min_lungime: int = 4) -> list[str]:
    """Extrage secventele de caractere ASCII imprimabile dintr-un fisier binar."""
    date = Path(cale).read_bytes()
    sablon = rb"[ -~]{" + str(min_lungime).encode() + rb",}"
    potriviri = re.findall(sablon, date)
    return [m.decode("ascii") for m in potriviri]


# ==============================================================================
# B3. Metadate EXIF si GPS din poza
# ==============================================================================
def _valoare_rationala(x) -> float:
    if isinstance(x, tuple) and len(x) == 2:
        return float(x[0]) / float(x[1]) if x[1] else 0.0
    return float(x)


def _dms_in_zecimal(dms, ref: str) -> float:
    """Converteste coordonatele (grade, minute, secunde) + emisfera in grade zecimale."""
    grade = _valoare_rationala(dms[0])
    minute = _valoare_rationala(dms[1])
    secunde = _valoare_rationala(dms[2])
    zecimal = grade + (minute / 60.0) + (secunde / 3600.0)
    if ref in ("S", "W"):
        zecimal = -zecimal
    return round(zecimal, 6)


def extrage_exif_gps(cale: str) -> dict:
    """Citeste blocul EXIF si converteste coordonatele GPS (tag 34853) in grade zecimale."""
    img = Image.open(cale)
    exif_brut = img._getexif() or {}

    metadate = {}
    gps_brut = None

    for tag_id, val in exif_brut.items():
        nume_tag = TAGS.get(tag_id, str(tag_id))
        if tag_id == 34853 or nume_tag == "GPSInfo":
            gps_brut = val
        else:
            metadate[nume_tag] = str(val)

    rezultat = {
        "fisier": cale,
        "exif": metadate,
        "gps": None,
    }

    if gps_brut:
        gps_decodat = {GPSTAGS.get(k, k): v for k, v in gps_brut.items()}
        lat_dms = gps_decodat.get("GPSLatitude")
        lat_ref = gps_decodat.get("GPSLatitudeRef", "N")
        lon_dms = gps_decodat.get("GPSLongitude")
        lon_ref = gps_decodat.get("GPSLongitudeRef", "E")

        if lat_dms and lon_dms:
            lat = _dms_in_zecimal(lat_dms, lat_ref)
            lon = _dms_in_zecimal(lon_dms, lon_ref)
            rezultat["gps"] = {
                "latitudine_dms": f"{lat_dms} {lat_ref}",
                "longitudine_dms": f"{lon_dms} {lon_ref}",
                "latitudine": lat,
                "longitudine": lon,
                "harta_url": f"https://www.openstreetmap.org/?mlat={lat}&mlon={lon}#map=16/{lat}/{lon}",
            }

    return rezultat


# ==============================================================================
# B4. File carving: scoaterea fisierului ZIP ascuns la coada imaginii
# ==============================================================================
def file_carving_zip(
    cale_sursa: str = "probe/ascuns.png",
    cale_zip: str = "gasit.zip",
    director_extractie: str = "extras_carving",
) -> dict:
    """Cauta semnatura PK\x03\x04, extrage arhiva ZIP si ii citeste continutul."""
    date = Path(cale_sursa).read_bytes()
    offset = date.find(b"PK\x03\x04")

    if offset == -1:
        return {"gasit": False, "offset": -1, "fisiere": {}}

    Path(cale_zip).write_bytes(date[offset:])

    continut_fisiere = {}
    os.makedirs(director_extractie, exist_ok=True)
    with zipfile.ZipFile(cale_zip, "r") as zf:
        zf.extractall(director_extractie)
        for nume in zf.namelist():
            if not nume.endswith("/"):
                raw = zf.read(nume)
                continut_fisiere[nume] = raw.decode("utf-8", errors="replace").strip()

    return {
        "gasit": True,
        "offset": offset,
        "arhiva_salvata": cale_zip,
        "director_extractie": director_extractie,
        "fisiere": continut_fisiere,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Unealta Forensics pe fisiere (B1-B4) - Istrati Ion, SI-262"
    )
    parser.add_argument(
        "--director-probe",
        default="probe",
        help="Directorul cu fisierele tinta (implicit: probe)",
    )
    args = parser.parse_args()
    d = args.director_probe

    print("=== [B1] VERIFICARE MAGIC BYTES ===")
    if os.path.isdir(d):
        for nume in sorted(os.listdir(d)):
            cale = os.path.join(d, nume)
            if os.path.isfile(cale):
                print(f"  {nume:16s} -> tip real: {tip_real(cale)}")

    cale_ascuns = os.path.join(d, "ascuns.png")
    if os.path.exists(cale_ascuns):
        print("\n=== [B2] EXTRAGERE STRINGS DIN ascuns.png ===")
        siruri = extrage_strings(cale_ascuns)
        for s in siruri[-10:]:
            print(f"  {s}")

    cale_foto = os.path.join(d, "foto.jpg")
    if os.path.exists(cale_foto):
        print("\n=== [B3] METADATE EXIF SI COORDONATE GPS DIN foto.jpg ===")
        info_exif = extrage_exif_gps(cale_foto)
        for k, v in info_exif["exif"].items():
            print(f"  {k} = {v}")
        if info_exif["gps"]:
            gps = info_exif["gps"]
            print(f"  [GPS] Latitudine:  {gps['latitudine']} ({gps['latitudine_dms']})")
            print(f"  [GPS] Longitudine: {gps['longitudine']} ({gps['longitudine_dms']})")
            print(f"  [GPS] Harta:       {gps['harta_url']}")

    if os.path.exists(cale_ascuns):
        print("\n=== [B4] FILE CARVING DIN ascuns.png ===")
        rez_carving = file_carving_zip(cale_ascuns)
        if rez_carving["gasit"]:
            print(f"  Arhiva ZIP extrasa de la octetul: {rez_carving['offset']}")
            for nume_f, continut in rez_carving["fisiere"].items():
                print(f"  -> Fisier in arhiva: {nume_f} | Continut: {continut}")
        else:
            print("  Nu a fost gasita nicio arhiva ZIP ascunsa.")


if __name__ == "__main__":
    main()
