# Raport Laborator 9 — Colecții: liste, tupluri, mulțimi, dicționare (Enumerare spre root pe Linux)

* **Student:** Istrati Ion
* **Grupa:** SI-262
* **Specialitatea:** Securitate Informațională, Anul I, Semestrul 1
* **Facultatea:** FCIM — Universitatea Tehnică a Moldovei (UTM)
* **Disciplina:** Tehnici de programare

---

## 1. Obiectivul lucrării și alegerea structurilor de date

Scopul lucrării de laborator nr. 9 este dezvoltarea a două scripturi în Python (`arsenal/privesc/enum.py` și `arsenal/privesc/diferenta.py`) care analizează capturi de enumerare de pe un sistem Linux (`suid.txt`, `sudo.txt`, `crontab.txt` și imaginea de referință `baza_suid.txt`), demonstrând utilizarea adecvată a celor patru colecții fundamentale din Python:

* **Lista (`list`):** păstrează ordinea liniilor citite din fișierele de captură (inclusiv dublurile inițiale din `suid.txt` — 14 rânduri) și stochează listele sortate de constatări din raport.
* **Mulțimea (`set`):** elimină duplicatele (`14` rânduri $\rightarrow$ `13` binare SUID distincte), verifică în timp $O(1)$ apartenența binarelor la setul `GTFO`, reunește utilizatorii implicați din `sudo` și `cron` (`utilizatori_sudo | utilizatori_cron`) și calculează diferența față de sistemul curat (`acum - baza`).
* **Tuplul (`tuple`):** despachetează perechea `(user, drept)` la împărțirea fiecărei linii din `sudo.txt` prin `ln.split(":", 1)`.
* **Dicționarul (`dict`):** reprezintă fiecare constatare individuală și grupează raportul final pe categorii (`"suid"`, `"sudo"`, `"cron"`), fiind serializat în `arsenal/privesc/enum.json`.

---

## 2. Lucrarea A — Enumerare și raport JSON (`arsenal/privesc/enum.py`)

### 2.1. Etapele implementate (A1–A5 + Opționale)
* **A1 (`citeste_linii`):** Citește fișierul cu codificare UTF-8 și returnează lista liniilor curate (`.strip()`), ignorând rândurile goale și comentariile care încep cu `#` (`14` linii în `start/suid.txt`).
* **A2 (`nume` și set comprehension):** Extrage numele binarului după ultimul `/` prin `cale.rsplit("/", 1)[-1]` și construiește mulțimea numelor unice (`13` binare SUID distincte).
* **A3 (`suid_constatari` și mulțimea `GTFO`):** Construiește o listă sortată de dicționare fără duplicate, clasificând riscul ca `"mare"` dacă numele binarului aparține mulțimii `GTFO` (`cp`, `find`, `nmap`, `vim.basic` — `4` binare cu risc mare din `13`).
* **A4 (`sudo_constatari`, `cron_constatari`, `enumereaza`):** Despachetează regulile din `sudo.txt` într-un tuplu `(user, drept)` (marcând cu risc `"mare"` intrările care conțin `NOPASSWD`), extrage `user` (`campuri[5]`) și `comanda` (`" ".join(campuri[6:])`) din `crontab.txt` și grupează rezultatele în dicționarul principal.
* **A5 (`main` cu `argparse` și `enum.json`):** Afișează rezumatul pe categorii, reuniunea utilizatorilor implicați (`ana, root, www-data`), salvează raportul în `arsenal/privesc/enum.json` și suportă comutatoarele `--json`, `--risc` și `--grupare-risc`.

### 2.2. Output-ul obținut în terminal
```text
$ python -m arsenal.privesc.enum arsenal/privesc/start
suid: 13 gasite, 4 cu risc mare
sudo: 3 gasite, 2 cu risc mare
cron: 3 gasite, 0 cu risc mare
utilizatori implicati: ana, root, www-data
Raport salvat in enum.json

$ python -m arsenal.privesc.enum arsenal/privesc/start --risc mare
suid: 4 gasite, 4 cu risc mare
sudo: 2 gasite, 2 cu risc mare
cron: 0 gasite, 0 cu risc mare
utilizatori implicati: ana, www-data
```

### 2.3. Conținutul fișierului `arsenal/privesc/enum.json`
```json
{
  "suid": [
    {
      "cale": "/bin/cp",
      "nume": "cp",
      "risc": "mare"
    },
    {
      "cale": "/bin/mount",
      "nume": "mount",
      "risc": "normal"
    },
    {
      "cale": "/bin/su",
      "nume": "su",
      "risc": "normal"
    },
    {
      "cale": "/bin/umount",
      "nume": "umount",
      "risc": "normal"
    },
    {
      "cale": "/usr/bin/chfn",
      "nume": "chfn",
      "risc": "normal"
    },
    {
      "cale": "/usr/bin/chsh",
      "nume": "chsh",
      "risc": "normal"
    },
    {
      "cale": "/usr/bin/find",
      "nume": "find",
      "risc": "mare"
    },
    {
      "cale": "/usr/bin/gpasswd",
      "nume": "gpasswd",
      "risc": "normal"
    },
    {
      "cale": "/usr/bin/newgrp",
      "nume": "newgrp",
      "risc": "normal"
    },
    {
      "cale": "/usr/bin/nmap",
      "nume": "nmap",
      "risc": "mare"
    },
    {
      "cale": "/usr/bin/passwd",
      "nume": "passwd",
      "risc": "normal"
    },
    {
      "cale": "/usr/bin/sudo",
      "nume": "sudo",
      "risc": "normal"
    },
    {
      "cale": "/usr/bin/vim.basic",
      "nume": "vim.basic",
      "risc": "mare"
    }
  ],
  "sudo": [
    {
      "user": "ana",
      "drept": "(ALL) NOPASSWD: /usr/bin/find",
      "risc": "mare"
    },
    {
      "user": "www-data",
      "drept": "(root) NOPASSWD: /usr/bin/vim.basic",
      "risc": "mare"
    },
    {
      "user": "ana",
      "drept": "(ALL : ALL) /usr/bin/apt",
      "risc": "normal"
    }
  ],
  "cron": [
    {
      "user": "root",
      "comanda": "cd / && run-parts --report /etc/cron.hourly"
    },
    {
      "user": "root",
      "comanda": "test -x /usr/sbin/anacron || ( cd / && run-parts --report /etc/cron.daily )"
    },
    {
      "user": "www-data",
      "comanda": "/usr/local/bin/curata_cache.sh"
    }
  ]
}
```

---

## 3. Lucrarea B — Comparația cu sistemul curat (`arsenal/privesc/diferenta.py` și `test_diferenta.py`)

* **B1 (`cai`):** Încarcă căile din `start/baza_suid.txt` (`9` binare implicite) și `start/suid.txt` (`13` binare unice) sub formă de mulțimi.
* **B2 (`noi = acum - baza`):** Operatorul de diferență între mulțimi identifică exact cele `4` binare SUID apărute suplimentar față de instalarea curată: `/bin/cp`, `/usr/bin/find`, `/usr/bin/nmap` și `/usr/bin/vim.basic`.
* **B3 (`risc` și `periculoase`):** Construiește prin *dict comprehension* harta `nume -> risc` și filtrează prin *list comprehension* binarele noi periculoase. Toate cele 4 binare nou apărute fac parte din `GTFO` și permit escaladarea privilegiilor către `root`.
* **B4 (`test_diferenta.py`):** Validează automat diferența de mulțimi, filtrarea binarelor periculoase și funcțiile din `enum.py`.

```text
$ python -m arsenal.privesc.diferenta
baza: 9 acum: 13
4 SUID noi fata de sistemul curat
  /bin/cp
  /usr/bin/find
  /usr/bin/nmap
  /usr/bin/vim.basic
periculoase NOI: ['/bin/cp', '/usr/bin/find', '/usr/bin/nmap', '/usr/bin/vim.basic']

$ pytest -q arsenal/privesc/test_diferenta.py
3 passed
```

---

## 4. Comenzi Git pentru predare

```bash
git add arsenal/privesc
git commit -m "privesc: enum SUID/sudo/cron -> JSON, diferenta fata de baza"
git push
```
