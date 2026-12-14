import os
import re


def ler_instancia(caminho):
    txt = open(caminho, encoding="utf-8").read()

    def inteiro(nome):
        return int(re.search(rf"\b{nome}\s*=\s*(\d+)\s*;", txt).group(1))

    def vetor(nome):
        corpo = re.search(rf"\b{nome}\s*=\s*\[(.*?)\]\s*;", txt, re.S).group(1)
        return [int(v) for v in corpo.split(",") if v.strip()]

    def matriz(nome):
        m = re.search(rf"\b{nome}\s*=\s*\[\|(.*?)\|\]\s*;", txt, re.S)
        if not m:
            return []
        return [[int(v) for v in l.split(",") if v.strip()]
                for l in m.group(1).split("|") if l.strip()]

    J, I = inteiro("Facilidades"), inteiro("Clientes")
    d = dict(nome=os.path.basename(caminho).rsplit(".", 1)[0], J=J, I=I,
             cap=vetor("Capacidades"), cf=vetor("CustosFixos"),
             dem=vetor("Demandas"), c=matriz("CustosTransporte"))
    pares = matriz("ParesConflitantes")

    assert len(d["cap"]) == J and len(d["cf"]) == J and len(d["dem"]) == I
    assert len(d["c"]) == I and all(len(l) == J for l in d["c"])
    assert len(pares) == inteiro("Conflitos")

    d["conf"] = [[] for _ in range(I)]
    for a, b in pares:                      # arquivo numera clientes a partir de 1
        d["conf"][a - 1].append(b - 1)
        d["conf"][b - 1].append(a - 1)
    return d
