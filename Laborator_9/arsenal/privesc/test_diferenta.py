from arsenal.privesc.enum import nume, GTFO


def test_doar_ce_e_nou():
    acum = {"/bin/su", "/bin/cp", "/usr/bin/nmap"}
    baza = {"/bin/su"}
    noi = acum - baza
    assert noi == {"/bin/cp", "/usr/bin/nmap"}
    periculoase = [c for c in sorted(noi) if nume(c) in GTFO]
    assert periculoase == ["/bin/cp", "/usr/bin/nmap"]