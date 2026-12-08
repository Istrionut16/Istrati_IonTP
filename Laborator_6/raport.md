# Raport Laborator 6 — Informații invizibile: forensics și steganografie

* **Student:** Istrati Ion
* **Grupa:** SI-262
* **Specialitatea:** Securitate Informațională, Anul I, Semestrul 1
* **Facultatea:** FCIM — Universitatea Tehnică a Moldovei (UTM)
* **Disciplina:** S.O.001 Tehnici de Programare
* **Data:** 8 decembrie 2026

---

## 1. Obiectivul lucrării și cadrul legal

Scopul lucrării este implementarea și validarea a două unelte de analiză forensică și steganografie în Python:
1. **Lucrarea A (`arsenal/forensics/decode.py`):** Decoder universal capabil să identifice automat straturi de codare (`URL`, `Hex`, `Base64`), să le desfacă într-o buclă controlată, să spargă prin forță brută (`0..255`) cifruri XOR cu cheie de un octet și să identifice parole din dicționar pentru hash-uri `MD5`, `SHA-1` și `SHA-256`.
2. **Lucrarea B (`arsenal/forensics/forensics.py` și `arsenal/forensics/stego.py`):** Analiză binară a fișierelor pe baza semnăturilor reale (*magic bytes*), extragerea șirurilor ASCII (`strings`), citirea metadatelor EXIF și conversia coordonatelor GPS în grade zecimale, extragerea fișierelor ascunse (*file carving*) și ascunderea/dezvăluirea mesajelor prin steganografie LSB în imagini PNG.

**Cadru legal:** Toate analizele au fost efectuate exclusiv pe fișierele generate local în directorul `probe/`, respectând Codul Penal al Republicii Moldova (Capitolul XI — Infracțiuni informatice și infracțiuni în domeniul telecomunicațiilor).

---

## 2. Lucrarea A — Decoderul universal (`arsenal/forensics/decode.py`)

### 2.1. Etapele implementate (A1–A7)
* **A1 (Text și octeți):** Conversie între `str` și `bytes` folosind `.encode()`, `.decode()`, `.hex()` și `bytes.fromhex()`.
* **A2 (Recunoașterea stratului — `ghici_strat`):** Verificare în ordinea strictă a specificității: `URL` (`%XX`) $\rightarrow$ `Hex` (`[0-9a-fA-F]`, lungime pară) $\rightarrow$ `Base64` (`[A-Za-z0-9+/]+={0,2}`, lungime multiplu de 4).
* **A3 & A4 (Desfacerea în buclă — `desfa` și `desfa_straturi`):** Decodare iterativă (maxim 10 pași) cu verificarea intervalului ASCII imprimabil (`32 <= c < 127`) prin funcția `citibil(b)`.
* **A5 (Spargere XOR pe 1 octet — `sparge_xor`):** Testare exhaustivă a tuturor celor 256 de chei (`0..255`), cu ordonarea rezultatelor citibile după scorul de lizibilitate.
* **A6 (Atac cu dicționar asupra hash-urilor — `sparge_hash`):** Identificarea algoritmului după lungime (`32` $\rightarrow$ `MD5`, `40` $\rightarrow$ `SHA-1`, `64` $\rightarrow$ `SHA-256`) și căutarea parolei în `probe/wordlist.txt`.
* **A7 (CLI `argparse`, `fisa.json` și teste unitare):** Exportul rezultatului în `arsenal/forensics/fisa.json` și validarea automată prin `teste/test_decode.py`.

### 2.2. Output-ul obținut în terminal
```text
$ python arsenal/forensics/decode.py --a1
[A1] Text: Salut | Bytes: b'Salut' | b[0]: 83
[A1] Hex:  53616c7574 | Refacut: b'Salut'

$ python arsenal/forensics/decode.py probe/mesaj.txt --fisier
[DECODE] Straturi detectate: base64 -> hex -> url
[DECODE] Rezultat decodat:   FLAG{straturi_desfacute_cu_succes_SI262}
[OK] Fisa salvata in arsenal/forensics/fisa.json

$ python arsenal/forensics/decode.py probe/xor.bin --xor
[XOR] Cheie: 90 (0x5a) -> FLAG{xor_pe_un_octet_spart_la_lab6}

$ python arsenal/forensics/decode.py probe/hashuri.txt --hash
[HASH] MD5 (4e59c54631959dac4538661c58c6cb8a) -> parola: securitate
[HASH] SHA1 (f8b6e9b1634d79866df6fc7d02db01163f501dd5) -> parola: utm2026
[HASH] SHA256 (b83d7514ba17c3f1156a2648c1a9d3d167143e695ad491e6197f88441c7a1e4a) -> parola: forensics
[OK] Fisa salvata in /tmp/hash_tmp.json

$ python teste/test_decode.py
Toate cele 7 teste au trecut cu succes!
```

### 2.3. Conținutul fișierului `arsenal/forensics/fisa.json`
```json
{
  "intrare": "probe/mesaj.txt",
  "strat": "base64 -> hex -> url",
  "straturi": [
    "base64",
    "hex",
    "url"
  ],
  "rezultat": "FLAG{straturi_desfacute_cu_succes_SI262}"
}
```

---

## 3. Lucrarea B — Forensics pe fișiere și steganografie LSB

* **B1 (Magic Bytes):** `probe/foto.jpg` începe cu `FF D8` (`jpeg`), iar `probe/ascuns.png` începe cu `89 50 4E 47` (`png`).
* **B2 (`strings`):** Scanarea binară cu `rb"[ -~]{4,}"` asupra `probe/ascuns.png` a relevat după markerul `IEND` fișierul `indicii.txt` și semnătura `PK`.
* **B3 (EXIF & GPS din `probe/foto.jpg`):** Dispozitiv `Canon EOS R50`, `DateTime = 2026:12:08 10:15:00`, coordonate GPS din tag-ul `34853`: `47.061611° N, 28.867306° E` (campusul UTM FCIM, Chișinău).
* **B4 (File Carving din `probe/ascuns.png`):** Semnătura `PK\x03\x04` a fost detectată la offset-ul `346` octeți, salvată în `gasit.zip` și dezarhivată, extrăgând `indicii.txt` cu mesajul `FLAG{arhiva_ascunsa_extrasa_prin_carving}`.
* **B5 & B6 (Steganografie LSB):** Mesajul `FLAG{ascuns_in_pixeli}` (terminat cu `0x00`) a fost scris în LSB-ul canalelor RGB și salvat fără pierderi în `stego.png`, apoi reconstituit integral.

```text
$ python arsenal/forensics/forensics.py
=== [B1] VERIFICARE MAGIC BYTES ===
  ascuns.png       -> tip real: png
  challenge.bin    -> tip real: 6358743263457856
  foto.jpg         -> tip real: jpeg
  hashuri.txt      -> tip real: 3465353963353436
  mesaj.txt        -> tip real: 4e445930597a5178
  pregateste.py    -> tip real: 2222220a53637269
  wordlist.txt     -> tip real: 3132333435360a70
  xor.bin          -> tip real: 1c161b1d21223528

=== [B2] EXTRAGERE STRINGS DIN ascuns.png ===
  1:bt
  1:bt
  1:bt
  1:bt
  1:bt
  1:bt
  IEND
  indicii.txts
  O,N.
  indicii.txtPK

=== [B3] METADATE EXIF SI COORDONATE GPS DIN foto.jpg ===
  Model = Canon EOS R50
  DateTime = 2026:12:08 10:15:00
  Make = Canon
  [GPS] Latitudine:  47.061611 ((47.0, 3.0, 41.8) N)
  [GPS] Longitudine: 28.867306 ((28.0, 52.0, 2.3) E)
  [GPS] Harta:       https://www.openstreetmap.org/?mlat=47.061611&mlon=28.867306#map=16/47.061611/28.867306

=== [B4] FILE CARVING DIN ascuns.png ===
  Arhiva ZIP extrasa de la octetul: 346
  -> Fisier in arhiva: indicii.txt | Continut: FLAG{arhiva_ascunsa_extrasa_prin_carving}

$ python arsenal/forensics/stego.py
[B5] Mesaj ascuns cu succes in stego.png
[B6] Mesaj dezvaluit din stego.png: FLAG{ascuns_in_pixeli}
```

---

## 4. Secțiune opțională — `probe/challenge.bin`

```text
$ python arsenal/forensics/decode.py probe/challenge.bin --challenge
[BONUS] Straturi: ['base64'] | Cheie XOR: 55
[BONUS] Mesaj:    FLAG{bonus_challenge_bin_rezolvat}
[BONUS] SHA-256:  1fc2444c221299971a6890bd3e564b5781acec8c6f5353230248f5ce65c9af7e
```
