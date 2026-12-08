import argparse
from arsenal.forensics.calcul import amprenta_fisier, scaneaza
from arsenal.forensics.semnaturi import MAGIC, tip


def main():
    p = argparse.ArgumentParser()
    p.add_argument("folder")
    a = p.parse_args()
    for fisa in scaneaza(a.folder):
        print(f"{fisa['nume']:14} {fisa['tip']:11} {fisa['sha256']}")


if __name__ == "__main__":
    main()
