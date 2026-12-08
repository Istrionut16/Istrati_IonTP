"""
Lucrarea B (Partea 2): Steganografie LSB (Least Significant Bit) in imagini PNG (B5 - B6)
- B5: Ascunderea unui mesaj in ultimii biti ai canalelor RGB
- B6: Dezvaluirea mesajului din ultimii biti ai pixelilor pana la octetul terminator 0

Autor: Istrati Ion, Grupa SI-262 (UTM FCIM - Securitate Informationala)
Disciplina: S.O.001 Tehnici de Programare - Laboratorul 6
"""

import argparse
from PIL import Image


# ==============================================================================
# B5. Ascunderea unui mesaj prin LSB
# ==============================================================================
def ascunde_lsb(
    cale_gazda: str = "probe/foto.jpg",
    mesaj: bytes | str = b"FLAG{ascuns_in_pixeli}",
    cale_iesire: str = "stego.png",
) -> str:
    """
    Ascunde mesajul (terminat cu octetul nul \x00) in bitii cei mai putin
    semnificativi (LSB) ai canalelor R, G, B si salveaza imaginea fara pierderi (.png).
    """
    mesaj_octeti = mesaj.encode("utf-8") if isinstance(mesaj, str) else mesaj
    date_cu_terminator = mesaj_octeti + b"\x00"
    biti = "".join(f"{x:08b}" for x in date_cu_terminator)

    img = Image.open(cale_gazda).convert("RGB")
    px = list(img.getdata())

    capacitate_biti = len(px) * 3
    if len(biti) > capacitate_biti:
        raise ValueError(
            f"Mesajul este prea mare ({len(biti)} biti) pentru imagine ({capacitate_biti} biti)."
        )

    px_nou = []
    idx_bit = 0
    total_biti = len(biti)

    for r, g, b in px:
        if idx_bit < total_biti:
            r = (r & ~1) | int(biti[idx_bit])
            idx_bit += 1
        if idx_bit < total_biti:
            g = (g & ~1) | int(biti[idx_bit])
            idx_bit += 1
        if idx_bit < total_biti:
            b = (b & ~1) | int(biti[idx_bit])
            idx_bit += 1
        px_nou.append((r, g, b))

    img_stego = Image.new("RGB", img.size)
    img_stego.putdata(px_nou)
    img_stego.save(cale_iesire, format="PNG")
    return cale_iesire


# ==============================================================================
# B6. Dezvaluirea mesajului inapoi
# ==============================================================================
def dezvaluie_lsb(cale_stego: str = "stego.png") -> bytes:
    """
    Citeste ultimii biti ai canalelor R, G, B din stego.png, ii grupeaza cate 8
    si reconstituie mesajul pana la primul octet 0 (final de mesaj).
    """
    img = Image.open(cale_stego).convert("RGB")
    px = list(img.getdata())

    biti = []
    octeti_rezultat = bytearray()

    for r, g, b in px:
        for canal in (r, g, b):
            biti.append(str(canal & 1))
            if len(biti) == 8:
                valoare_octet = int("".join(biti), 2)
                biti.clear()
                if valoare_octet == 0:
                    return bytes(octeti_rezultat)
                octeti_rezultat.append(valoare_octet)

    return bytes(octeti_rezultat)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Unealta Steganografie LSB (B5-B6) - Istrati Ion, SI-262"
    )
    parser.add_argument("--gazda", default="probe/foto.jpg", help="Imaginea gazda")
    parser.add_argument("--mesaj", default="FLAG{ascuns_in_pixeli}", help="Mesajul text de ascuns")
    parser.add_argument("--stego", default="stego.png", help="Calea imaginii stego PNG")
    parser.add_argument("--doar-citire", action="store_true", help="Doar extrage mesajul din --stego")
    args = parser.parse_args()

    if not args.doar_citire:
        ascunde_lsb(args.gazda, args.mesaj.encode("utf-8"), args.stego)
        print(f"[B5] Mesaj ascuns cu succes in {args.stego}")

    mesaj_extras = dezvaluie_lsb(args.stego)
    print(f"[B6] Mesaj dezvaluit din {args.stego}: {mesaj_extras.decode('utf-8', errors='replace')}")


if __name__ == "__main__":
    main()
