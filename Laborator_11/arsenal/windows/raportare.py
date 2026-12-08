from dataclasses import asdict
import json


def formateaza_text(inv, ev, alarma):
    sus = inv.suspecte()
    linii = [f"Procese: {len(inv)} suspecte: {len(sus)}"]
    for p in sus:
        linii.append(f"  [{p.pid}] {p.nume} ({p.user}) {p.cale}")
    linii.append(f"Evenimente: {len(ev)} alarma: {len(alarma)}")
    for e in alarma:
        linii.append(f"  {e.id} [{e.nivel}] {e.cont}: {e.mesaj}")
    return "\n".join(linii)


def formateaza_json(inv, ev, alarma):
    sus = inv.suspecte()
    raport = {
        "procese": len(inv),
        "suspecte": [asdict(p) for p in sus],
        "evenimente": len(ev),
        "alarma": [asdict(e) for e in alarma],
    }
    return json.dumps(raport, indent=2)
