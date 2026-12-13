"""Sonda temporaria: roda so a leitura da pagina do microdados.py (nao baixa zip)."""
from . import microdados


def main():
    datas, inventario = microdados.ler_pagina()
    print(f"datas da pagina: {datas}")
    for seg, refs in inventario.items():
        r = sorted(refs)
        print(f"{seg}: {len(r)} meses, de {r[:1]} a {r[-1:]}; 2026: {[x for x in r if x.startswith('2026')]}")
        if r:
            print(f"  exemplo de url: {refs[r[-1]]}")


if __name__ == "__main__":
    main()
