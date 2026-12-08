"""
Script de executie completa pentru Laboratorul 6.
Ruleaza automat:
  - A1..A7 (decode.py -> genereaza arsenal/forensics/fisa.json, sparge XOR si hash-uri)
  - Bonus (challenge.bin)
  - B1..B4 (forensics.py -> magic bytes, strings, EXIF/GPS, carving)
  - B5..B6 (stego.py -> genereaza stego.png si dezvaluie mesajul)
  - Teste unitare (teste/test_decode.py)

Autor: Istrati Ion, Grupa SI-262
"""

import subprocess
import sys
from pathlib import Path

RADACINA = Path(__file__).resolve().parent


def ruleaza(cmd: list[str]) -> None:
    print(f"\n>>> {' '.join(cmd)}")
    rez = subprocess.run(cmd, cwd=RADACINA)
    if rez.returncode != 0:
        sys.exit(rez.returncode)


def main() -> None:
    py = sys.executable
    if not (RADACINA / "probe" / "mesaj.txt").exists():
        ruleaza([py, "probe/pregateste.py"])

    ruleaza([py, "arsenal/forensics/decode.py", "--a1"])
    ruleaza([py, "arsenal/forensics/decode.py", "probe/mesaj.txt", "--fisier"])
    ruleaza([py, "arsenal/forensics/decode.py", "probe/xor.bin", "--xor", "--iesire", "arsenal/forensics/fisa_xor.json"])
    ruleaza([py, "arsenal/forensics/decode.py", "probe/hashuri.txt", "--hash", "--iesire", "arsenal/forensics/fisa_hash.json"])
    if (RADACINA / "probe" / "challenge.bin").exists():
        ruleaza([py, "arsenal/forensics/decode.py", "probe/challenge.bin", "--challenge"])
    ruleaza([py, "arsenal/forensics/forensics.py"])
    ruleaza([py, "arsenal/forensics/stego.py", "--gazda", "probe/foto.jpg", "--mesaj", "FLAG{ascuns_in_pixeli}", "--stego", "stego.png"])
    ruleaza([py, "teste/test_decode.py"])
    print("\n[SUCCES] Toate etapele Laboratorului 6 au rulat 100% cu succes!")


if __name__ == "__main__":
    main()
