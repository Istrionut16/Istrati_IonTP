import json


def formateaza_text(esecuri, counts, sus, prag):
    linii = [f"Esecuri de autentificare: {len(esecuri)}"]
    for ip, n in counts.most_common():
        linii.append(f"  {ip}: {n}")
    linii.append(f"Suspecti (prag {prag}):")
    for ip, n in sus:
        linii.append(f"  {ip} ({n} incercari) BRUTE FORCE")
    return "\n".join(linii)


def formateaza_json(esecuri, counts, sus):
    raport = {
        "esecuri": len(esecuri),
        "pe_ip": dict(counts),
        "suspecti": [{"ip": ip, "incercari": n} for ip, n in sus],
    }
    return json.dumps(raport, indent=2)
