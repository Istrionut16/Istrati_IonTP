import argparse
import json
import os
import subprocess

GTFO = {
    "find",
    "vim.basic",
    "vim",
    "nmap",
    "cp",
    "bash",
    "less",
    "awk",
    "python3",
    "perl",
}


def citeste_linii(cale):
    with open(cale, encoding="utf-8") as f:
        return [
            linie.strip()
            for linie in f
            if linie.strip() and not linie.strip().startswith("#")
        ]


def nume(cale):
    return cale.rsplit("/", 1)[-1]


def suid_constatari(cale):
    cai_unice = sorted(set(citeste_linii(cale)))
    return [
        {
            "cale": c,
            "nume": nume(c),
            "risc": "mare" if nume(c) in GTFO else "normal",
        }
        for c in cai_unice
    ]


def sudo_constatari(cale):
    out = []
    for ln in citeste_linii(cale):
        user, drept = ln.split(":", 1)
        user_curat = user.strip()
        drept_curat = drept.strip()
        out.append(
            {
                "user": user_curat,
                "drept": drept_curat,
                "risc": "mare" if "NOPASSWD" in drept_curat else "normal",
            }
        )
    return out


def cron_constatari(cale):
    out = []
    for ln in citeste_linii(cale):
        campuri = ln.split()
        user = campuri[5]
        comanda = " ".join(campuri[6:])
        out.append({"user": user, "comanda": comanda})
    return out


def enumereaza(d):
    return {
        "suid": suid_constatari(os.path.join(d, "suid.txt")),
        "sudo": sudo_constatari(os.path.join(d, "sudo.txt")),
        "cron": cron_constatari(os.path.join(d, "crontab.txt")),
    }


def enumereaza_suid_live():
    rez = subprocess.run(
        ["find", "/", "-perm", "-4000", "-type", "f"],
        capture_output=True,
        text=True,
        check=False,
    )
    cai_unice = sorted(
        {linie.strip() for linie in rez.stdout.splitlines() if linie.strip()}
    )
    return [
        {
            "cale": c,
            "nume": nume(c),
            "risc": "mare" if nume(c) in GTFO else "normal",
        }
        for c in cai_unice
    ]


def filtreaza_dupa_risc(raport, nivel_risc):
    return {
        categorie: [c for c in lista if c.get("risc") == nivel_risc]
        for categorie, lista in raport.items()
    }


def grupare_dupa_risc(raport):
    grupuri = {}
    for lista in raport.values():
        for item in lista:
            nivel = item.get("risc", "normal")
            eticheta = item.get("nume") or item.get("drept") or item.get("comanda")
            grupuri.setdefault(nivel, []).append(eticheta)
    return grupuri


def main():
    p = argparse.ArgumentParser()
    p.add_argument("capturi")
    p.add_argument("--json", action="store_true")
    p.add_argument("--risc", default=None)
    p.add_argument("--grupare-risc", action="store_true")
    a = p.parse_args()

    raport = enumereaza(a.capturi)
    if a.risc:
        raport = filtreaza_dupa_risc(raport, a.risc)

    if a.grupare_risc:
        print(json.dumps(grupare_dupa_risc(raport), indent=2, ensure_ascii=False))
        return

    if a.json:
        print(json.dumps(raport, indent=2, ensure_ascii=False))
        return

    for categorie, lista in raport.items():
        mari = [c for c in lista if c.get("risc") == "mare"]
        print(f"{categorie}: {len(lista)} gasite, {len(mari)} cu risc mare")

    utilizatori_sudo = {c["user"] for c in raport["sudo"]}
    utilizatori_cron = {c["user"] for c in raport["cron"]}
    utilizatori_implicati = sorted(utilizatori_sudo | utilizatori_cron)
    print("utilizatori implicati:", ", ".join(utilizatori_implicati))

    if not a.risc:
        cale_json = os.path.join(os.path.dirname(os.path.abspath(__file__)), "enum.json")
        with open(cale_json, "w", encoding="utf-8") as f:
            json.dump(raport, f, indent=2, ensure_ascii=False)
        print("Raport salvat in enum.json")


if __name__ == "__main__":
    main()
