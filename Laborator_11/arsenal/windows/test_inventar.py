from arsenal.windows.inventar import Eveniment, Inventar, Proces


def test_proces_din_temp_e_suspect():
    p = Proces(1, "x.exe", "ana", "C:\\Users\\ana\\AppData\\Local\\Temp\\x.exe")
    assert p.e_suspect() is True


def test_proces_din_windows_nu_e_suspect():
    p = Proces(2, "svchost.exe", "SYSTEM", "C:\\Windows\\System32\\svchost.exe")
    assert p.e_suspect() is False


def test_egalitate_dataclass_si_eveniment():
    p1 = Proces(10, "app.exe", "ana", "C:\\App\\app.exe")
    p2 = Proces(10, "app.exe", "ana", "C:\\App\\app.exe")
    assert p1 == p2
    e_ok = Eveniment(4624, "info", "Security", "ana", "Logon")
    e_al = Eveniment(4625, "warning", "Security", "administrator", "Failed")
    assert e_ok.e_suspect() is False
    assert e_al.e_suspect() is True


def test_inventar_interogari():
    p_ok = Proces(2, "svchost.exe", "SYSTEM", "C:\\Windows\\System32\\svchost.exe")
    p_sus = Proces(1, "x.exe", "ana", "C:\\Users\\ana\\AppData\\Roaming\\x.exe")
    inv = Inventar([p_ok, p_sus])
    assert len(inv) == 2
    assert inv.suspecte() == [p_sus]
    assert inv.pe_user() == {"SYSTEM": ["svchost.exe"], "ana": ["x.exe"]}
