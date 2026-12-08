"""
Laboratorul 7: Trusa de unelte HTTP (biblioteca requests)
Partile 1 - 7 + Bonus (autentificare HTTP Basic)

Autor: Istrati Ion, Grupa SI-262 (UTM FCIM - Securitate Informationala)
Disciplina: Tehnici de programare
"""

import requests

BASE = "https://httpbin.org"
PATHS = ["/get", "/redirect/2", "/delay/1", "/status/404", "/delay/5"]


# ==============================================================================
# Partea 1: Parametri in URL (10 puncte)
# ==============================================================================
def search(params):
    """GET pe /get cu parametri in URL; returneaza parametrii primiti de server."""
    r = requests.get(BASE + "/get", params=params, timeout=10)
    return r.json()["args"]


def search_url(params):
    """Returneaza adresa completa construita de requests, cu tot cu parametri."""
    r = requests.get(BASE + "/get", params=params, timeout=10)
    return r.url


# ==============================================================================
# Partea 2: Anteturi (10 puncte)
# ==============================================================================
def fetch_with_agent(agent):
    """GET pe /headers cu User-Agent agent; returneaza User-Agent-ul vazut de server."""
    r = requests.get(BASE + "/headers", headers={"User-Agent": agent}, timeout=10)
    return r.json()["headers"]["User-Agent"]


def default_agent():
    """Returneaza User-Agent-ul trimis de requests cand nu setezi nimic."""
    r = requests.get(BASE + "/headers", timeout=10)
    return r.json()["headers"]["User-Agent"]


# ==============================================================================
# Partea 3: Trimiterea datelor (15 puncte)
# ==============================================================================
def post_json(data):
    """POST cu datele ca JSON pe /post; returneaza JSON-ul primit de server."""
    r = requests.post(BASE + "/post", json=data, timeout=10)
    return r.json()["json"]


def post_form(data):
    """POST cu datele ca formular pe /post; returneaza formularul primit de server."""
    r = requests.post(BASE + "/post", data=data, timeout=10)
    return r.json()["form"]


# ==============================================================================
# Partea 4: Coduri de stare (10 puncte)
# ==============================================================================
def describe_status(code):
    """GET pe /status/<code>; returneaza 'succes', 'eroare client' sau 'eroare server'."""
    r = requests.get(f"{BASE}/status/{code}", timeout=10)
    if 200 <= r.status_code < 300:
        return "succes"
    if 400 <= r.status_code < 500:
        return "eroare client"
    if 500 <= r.status_code < 600:
        return "eroare server"
    return f"alt cod ({r.status_code})"


def is_ok(code):
    """GET pe /status/<code>; returneaza True daca cererea a reusit, altfel False."""
    r = requests.get(f"{BASE}/status/{code}", timeout=10)
    try:
        r.raise_for_status()
        return True
    except requests.HTTPError:
        return False


# ==============================================================================
# Partea 5: Redirectionari (10 puncte)
# ==============================================================================
def count_redirects(n):
    """GET pe /redirect/<n>; returneaza cate redirectionari au fost urmate."""
    r = requests.get(f"{BASE}/redirect/{n}", timeout=10)
    return len(r.history)


def final_url(n):
    """GET pe /redirect/<n>; returneaza adresa la care ai ajuns."""
    r = requests.get(f"{BASE}/redirect/{n}", timeout=10)
    return r.url


def first_hop(n):
    """GET pe /redirect/<n> FARA a urma redirectionarea; returneaza antetul Location."""
    r = requests.get(f"{BASE}/redirect/{n}", allow_redirects=False, timeout=10)
    return r.headers.get("Location")


# ==============================================================================
# Partea 6: Sesiuni si cookie-uri (10 puncte)
# ==============================================================================
def cookie_demo(name, value):
    """Seteaza un cookie, apoi citeste cookie-urile inapoi folosind O SINGURA sesiune."""
    s = requests.Session()
    s.get(BASE + "/cookies/set", params={name: value}, timeout=10)
    r = s.get(BASE + "/cookies", timeout=10)
    return r.json()["cookies"]


def no_session_demo(name, value):
    """Fa acelasi lucru cu apeluri simple requests.get; returneaza cookie-urile vazute de server."""
    requests.get(BASE + "/cookies/set", params={name: value}, timeout=10)
    r = requests.get(BASE + "/cookies", timeout=10)
    return r.json()["cookies"]


# ==============================================================================
# Partea 7: Raportul final (25 puncte)
# ==============================================================================
def report(path):
    """Returneaza un dictionar care descrie pagina de la BASE + path."""
    try:
        r = requests.get(BASE + path, timeout=3)
        return {
            "status": r.status_code,
            "final_url": r.url,
            "redirects": len(r.history),
            "seconds": round(r.elapsed.total_seconds(), 2),
            "content_type": r.headers.get("Content-Type", ""),
        }
    except requests.RequestException as e:
        return {
            "status": None,
            "error": type(e).__name__,
        }


def main():
    """Ruleaza report() pe toate adresele din PATHS, filtreaza 200 OK si sorteaza descrescator."""
    rezultate = []
    for path in PATHS:
        info = report(path)
        info["path"] = path
        rezultate.append(info)

    pagini_ok = [item for item in rezultate if item.get("status") == 200]
    pagini_ok.sort(key=lambda item: item["seconds"], reverse=True)

    for item in pagini_ok:
        print(f"{item['path']} -> {item['status']}, {item['seconds']:.2f} secunde")

    reusite = len(pagini_ok)
    esuate = len(rezultate) - reusite
    print(f"Reușite: {reusite} | Eșuate: {esuate}")


# ==============================================================================
# Partea 8 (Bonus): Autentificare HTTP Basic
# ==============================================================================
def check_login(user, password):
    """Returneaza True daca serverul accepta datele de autentificare, altfel False."""
    try:
        r = requests.get(BASE + "/basic-auth/admin/secret", auth=(user, password), timeout=10)
        return r.status_code == 200
    except requests.RequestException:
        return False


if __name__ == "__main__":
    main()
