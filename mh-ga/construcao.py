#Heurística construtiva gulosa aleatorizada 
from solucao import solucao_vazia, alocar


def construcao(d, rng, alfa):
    s = solucao_vazia(d)
    resto = d["dem"][:]
    falta = sum(resto)
    fechadas = list(range(d["J"]))
    razao = [d["cf"][j] / d["cap"][j] for j in range(d["J"])]
    while falta > 0:
        rmin = min(razao[j] for j in fechadas)
        rmax = max(razao[j] for j in fechadas)
        j = rng.choice([j for j in fechadas if razao[j] <= rmin + alfa * (rmax - rmin)])
        fechadas.remove(j)
        res = d["cap"][j]
        for i in d["cli_ord"][j]:
            if res == 0:
                break
            if resto[i] > 0 and s["bloq"][i][j] == 0:
                q = min(resto[i], res)
                alocar(s, d, i, j, q)
                resto[i] -= q
                res -= q
                falta -= q
    return s
