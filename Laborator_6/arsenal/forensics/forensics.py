import argparse
import os
import re
import zipfile
from pathlib import Path
from PIL import Image
from PIL.ExifTags import GPSTAGS, TAGS


def tip_real(cale):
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
    return cap.hex()


def extrage_strings(cale, min_lungime=4):
    date = Path(cale).read_bytes()
    sablon = rb"[ -~]{" + str(min_lungime).encode() + rb",}"
    return [m.decode("ascii") for m in re.findall(sablon, date)]


def _dms_in_zecimal(dms, ref):
    grade = float(dms[0])
    minute = float(dms[1])
    secunde = float(dms[2])
    zecimal = grade + (minute / 60.0) + (secunde / 3600.0)
    if ref in ("S", "W"):
        zecimal = -zecimal
    return round(zecimal, 6)


def extrage_exif_gps(cale):
    exif = Image.open(cale)._getexif() or {}
    metadate = {}
    gps_brut = None

    for tag_id, val in exif.items():
        nume_tag = TAGS.get(tag_id, str(tag_id))
        if tag_id == 34853 or nume_tag == "GPSInfo":
            gps_brut = val
        else:
            metadate[nume_tag] = str(val)

    gps_info = None
    if gps_brut:
        gps_dec = {GPSTAGS.get(k, k): v for k, v in gps_brut.items()}
        lat_dms = gps_dec.get("GPSLatitude")
        lat_ref = gps_dec.get("GPSLatitudeRef", "N")
        lon_dms = gps_dec.get("GPSLongitude")
        lon_ref = gps_dec.get("GPSLongitudeRef", "E")
        if lat_dms and lon_dms:
            lat = _dms_in_zecimal(lat_dms, lat_ref)
            lon = _dms_in_zecimal(lon_dms, lon_ref)
            gps_info = {
                "latitudine_dms": f"{lat_dms} {lat_ref}",
                "longitudine_dms": f"{lon_dms} {lon_ref}",
                "latitudine": lat,
                "longitudine": lon,
            }

    return {"exif": metadate, "gps": gps_info}


def file_carving_zip(cale_sursa="probe/ascuns.png", cale_zip="gasit.zip", dir_extractie="extras_carving"):
    date = Path(cale_sursa).read_bytes()
    i = date.find(b"PK\x03\x04")
    if i == -1:
        return {"gasit": False, "offset": -1, "fisiere": {}}

    Path(cale_zip).write_bytes(date[i:])
    os.makedirs(dir_extractie, exist_ok=True)
    fisiere = {}
    with zipfile.ZipFile(cale_zip, "r") as zf:
        zf.extractall(dir_extractie)
        for nume in zf.namelist():
            if not nume.endswith("/"):
                fisiere[nume] = zf.read(nume).decode("utf-8", errors="replace").strip()

    return {"gasit": True, "offset": i, "fisiere": fisiere}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--director", default="probe")
    args = parser.parse_args()
    d = args.director

    print("=== [B1] MAGIC BYTES ===")
    for nume in sorted(os.listdir(d)):
        cale = os.path.join(d, nume)
        if os.path.isfile(cale):
            print(f"{nume:18s} -> {tip_real(cale)}")

    cale_ascuns = os.path.join(d, "ascuns.png")
    if os.path.exists(cale_ascuns):
        print("\n=== [B2] STRINGS (ascuns.png) ===")
        for s in extrage_strings(cale_ascuns)[-8:]:
            print(s)

    cale_foto = os.path.join(d, "foto.jpg")
    if os.path.exists(cale_foto):
        print("\n=== [B3] EXIF SI GPS (foto.jpg) ===")
        info = extrage_exif_gps(cale_foto)
        for k, v in info["exif"].items():
            print(f"{k} = {v}")
        if info["gps"]:
            print(f"Latitudine:  {info['gps']['latitudine']} ({info['gps']['latitudine_dms']})")
            print(f"Longitudine: {info['gps']['longitudine']} ({info['gps']['longitudine_dms']})")

    if os.path.exists(cale_ascuns):
        print("\n=== [B4] FILE CARVING (ascuns.png) ===")
        rez = file_carving_zip(cale_ascuns)
        if rez["gasit"]:
            print("arhiva extrasa de la octetul", rez["offset"])
            for nume_f, continut in rez["fisiere"].items():
                print(f"{nume_f}: {continut}")


if __name__ == "__main__":
    main()
