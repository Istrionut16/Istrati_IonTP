import sqlite3


def demonstratie_aparare(intrare_rau="' OR '1'='1"):
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE u(nume, parola)")
    db.execute("INSERT INTO u VALUES ('ana', 'x')")

    q_sigur = "SELECT * FROM u WHERE nume = ?"
    rezultat_sigur = db.execute(q_sigur, (intrare_rau,)).fetchall()
    rezultat_legitim = db.execute(q_sigur, ("ana",)).fetchall()
    db.close()
    return rezultat_sigur, rezultat_legitim
