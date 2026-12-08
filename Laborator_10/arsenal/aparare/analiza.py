def valideaza_prag(prag):
    if prag < 1:
        raise ValueError(f"prag invalid: {prag} (cel putin 1)")


def suspecti(counts, prag=10):
    valideaza_prag(prag)
    return sorted(
        [(ip, n) for ip, n in counts.items() if n >= prag],
        key=lambda x: x[1],
        reverse=True,
    )
