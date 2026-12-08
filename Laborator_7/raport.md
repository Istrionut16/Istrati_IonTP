# Raport Laborator 7 — Trusa de unelte HTTP (`requests`)

* **Student:** Istrati Ion
* **Grupa:** SI-262
* **Specialitatea:** Securitate Informațională, Anul I, Semestrul 1
* **Facultatea:** FCIM — Universitatea Tehnică a Moldovei (UTM)
* **Disciplina:** Tehnici de programare

---

## 1. Obiectivul lucrării

Scopul lucrării de laborator nr. 7 este dezvoltarea unei truse modulare de funcții HTTP în Python (`httptools.py` și `main.py`), utilizând biblioteca `requests`, pentru interacțiunea programatică cu un server web (`https://httpbin.org`): transmiterea parametrilor în URL, configurarea anteturilor HTTP, trimiterea datelor în format JSON și formular, interpretarea codurilor de stare HTTP, urmărirea redirecționărilor, menținerea stării prin sesiuni și cookie-uri, generarea unui raport agregat cu gestionarea excepțiilor și autentificarea HTTP Basic.

---

## 2. Arhitectura proiectului

Toate adresele sunt construite pornind de la constanta globală `BASE = "https://httpbin.org"`, fără hardcodarea domeniului în interiorul funcțiilor:

* **`httptools.py`** — conține implementarea completă a Părților 1–7 (`search`, `search_url`, `fetch_with_agent`, `default_agent`, `post_json`, `post_form`, `describe_status`, `is_ok`, `count_redirects`, `final_url`, `first_hop`, `cookie_demo`, `no_session_demo`, `report`, `main`) și a funcției bonus `check_login` (Partea 8a).
* **`main.py`** — modul separat (Partea 8b) care importă funcțiile din `httptools` și execută analiza completă asupra listei `PATHS`.
* **`test_httptools.py`** — suită de teste unitare care verifică toate funcțiile și scenariile de eroare.

---

## 3. Descrierea implementării pe părți (Părțile 1–8)

### Partea 1: Parametri în URL (`search`, `search_url`)
* `search(params)` transmite dicționarul `params` prin argumentul `params=` al metodei `requests.get(BASE + "/get", params=params)` și returnează cheia `"args"` din răspunsul JSON. Codificarea procentuală (URL encoding) a spațiilor și a caracterului `&` (ex. `{"q": "hello world & co"}`) este realizată automat de `requests`.
* `search_url(params)` returnează atributul `r.url` cu șirul complet de interogare asamblat.

### Partea 2: Anteturi HTTP (`fetch_with_agent`, `default_agent`)
* `fetch_with_agent(agent)` transmite antetul `{"User-Agent": agent}` prin `headers=` către `/headers` și extrage `r.json()["headers"]["User-Agent"]`.
* `default_agent()` efectuează cererea fără anteturi personalizate, evidențiind identificatorul implicit al bibliotecii (`python-requests/...`).

### Partea 3: Trimiterea datelor (`post_json`, `post_form`)
* `post_json(data)` folosește `requests.post(BASE + "/post", json=data)` (serializare JSON, `Content-Type: application/json`), păstrând tipurile de date (numere întregi, liste) și returnând `r.json()["json"]`.
* `post_form(data)` folosește `requests.post(BASE + "/post", data=data)` (`application/x-www-form-urlencoded`), păstrând diacriticele UTF-8 (ex. `"Bălţi"`) și returnând `r.json()["form"]`.

### Partea 4: Coduri de stare (`describe_status`, `is_ok`)
* `describe_status(code)` clasifică `r.status_code` în `"succes"` (`2xx`), `"eroare client"` (`4xx`) și `"eroare server"` (`5xx`), fără a întrerupe execuția la coduri de eroare.
* `is_ok(code)` apelează `r.raise_for_status()` într-un bloc `try/except requests.HTTPError`, returnând `True` pentru răspunsuri valide (`2xx`) și `False` pentru `4xx`/`5xx`.

### Partea 5: Redirecționări (`count_redirects`, `final_url`, `first_hop`)
* `count_redirects(n)` și `final_url(n)` utilizează urmărirea automată a redirecționărilor și citesc `len(r.history)` respectiv `r.url`.
* `first_hop(n)` dezactivează urmărirea automată prin `allow_redirects=False` și citește antetul `Location` din primul răspuns `302`.

### Partea 6: Sesiuni și cookie-uri (`cookie_demo`, `no_session_demo`)
* `cookie_demo(name, value)` utilizează o singură instanță `requests.Session()` pentru a seta cookie-ul pe `/cookies/set` și a-l retransmite automat la cererea următoare către `/cookies`, returnând `{name: value}`.
* `no_session_demo(name, value)` execută două apeluri independente `requests.get()`, demonstrând lipsa persistenței stării în protocolul HTTP (`{}`).

### Partea 7: Raportul final (`report`, `main`)
* `report(path)` efectuează `requests.get(BASE + path, timeout=3)` într-un bloc `try/except requests.RequestException`. Pentru răspunsuri valide returnează dicționarul cu cheile `status`, `final_url`, `redirects`, `seconds` (`round(r.elapsed.total_seconds(), 2)`) și `content_type`. În caz de timeout sau eroare de rețea returnează `{"status": None, "error": "<tip_eroare>"}`.
* `main()` parcurge `PATHS = ["/get", "/redirect/2", "/delay/1", "/status/404", "/delay/5"]`, filtrează paginile cu `status == 200`, le sortează descrescător după `seconds` (cea mai lentă prima) și afișează bilanțul reușitelor și eșecurilor.

### Partea 8 (Bonus): Autentificare și modularizare (`check_login`, `main.py`)
* `check_login(user, password)` trimite credențialele prin HTTP Basic Auth (`auth=(user, password)`) la `/basic-auth/admin/secret` și returnează `True` doar pentru statut `200`, gestionând fără erori codul `401 Unauthorized`.
* `main.py` importă funcțiile din `httptools` și execută fluxul principal.

---

## 4. Rezultate și execuție în terminal

```text
$ python test_httptools.py
/delay/1 -> 200, 1.04 secunde
/redirect/2 -> 200, 0.55 secunde
/get -> 200, 0.31 secunde
Reușite: 3 | Eșuate: 2
Toate cele 8 suite de teste (Partile 1-8) au trecut cu succes!
```

Output-ul generat de `python main.py`:
```text
/delay/1 -> 200, 1.04 secunde
/redirect/2 -> 200, 0.55 secunde
/get -> 200, 0.31 secunde
Reușite: 3 | Eșuate: 2
```
