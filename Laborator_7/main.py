"""
Laboratorul 7 (Partea 8b - Bonus): Modulul principal main.py
Importa functiile din httptools si ruleaza raportul complet asupra serverului web.

Autor: Istrati Ion, Grupa SI-262 (UTM FCIM - Securitate Informationala)
Disciplina: Tehnici de programare
"""

from httptools import (
    PATHS,
    check_login,
    cookie_demo,
    count_redirects,
    default_agent,
    describe_status,
    fetch_with_agent,
    final_url,
    first_hop,
    is_ok,
    no_session_demo,
    post_form,
    post_json,
    report,
    search,
    search_url,
)


def main():
    """Executa raportul final asupra tuturor cailor din PATHS."""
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


if __name__ == "__main__":
    main()
