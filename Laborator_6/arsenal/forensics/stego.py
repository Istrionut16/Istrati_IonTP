import argparse
from PIL import Image


def ascunde_lsb(cale_gazda="probe/foto.jpg", mesaj=b"FLAG{ascuns_in_pixeli}", cale_iesire="stego.png"):
    mesaj_octeti = mesaj.encode("utf-8") if isinstance(mesaj, str) else mesaj
    date = mesaj_octeti + b"\x00"
    biti = "".join(f"{x:08b}" for x in date)

    img = Image.open(cale_gazda).convert("RGB")
    px = list(img.getdata())

    if len(biti) > len(px) * 3:
        raise ValueError("Mesaj prea lung pentru imaginea gazda")

    px_nou = []
    idx = 0
    total = len(biti)

    for r, g, b in px:
        if idx < total:
            r = (r & ~1) | int(biti[idx])
            idx += 1
        if idx < total:
            g = (g & ~1) | int(biti[idx])
            idx += 1
        if idx < total:
            b = (b & ~1) | int(biti[idx])
            idx += 1
        px_nou.append((r, g, b))

    img_noua = Image.new("RGB", img.size)
    img_noua.putdata(px_nou)
    img_noua.save(cale_iesire, format="PNG")
    return cale_iesire


def dezvaluie_lsb(cale_stego="stego.png"):
    px = list(Image.open(cale_stego).convert("RGB").getdata())
    biti = []
    rezultat = bytearray()

    for r, g, b in px:
        for canal in (r, g, b):
            biti.append(str(canal & 1))
            if len(biti) == 8:
                octet = int("".join(biti), 2)
                biti.clear()
                if octet == 0:
                    return bytes(rezultat)
                rezultat.append(octet)

    return bytes(rezultat)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--gazda", default="probe/foto.jpg")
    parser.add_argument("--mesaj", default="FLAG{ascuns_in_pixeli}")
    parser.add_argument("--stego", default="stego.png")
    args = parser.parse_args()

    ascunde_lsb(args.gazda, args.mesaj.encode("utf-8"), args.stego)
    print(f"Mesaj ascuns in {args.stego}")
    extras = dezvaluie_lsb(args.stego)
    print("Mesaj dezvaluit:", extras.decode("utf-8", errors="replace"))


if __name__ == "__main__":
    main()
