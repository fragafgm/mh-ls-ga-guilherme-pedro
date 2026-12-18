#Algoritmo Genético (AG) com cruzamento por Path Relinking
import random
import time

from solucao import verificar
from construcao import construcao
from path_relinking import path_relinking
from busca_local import busca_local
from operadores import torneio, cruzamento_uniforme, mutacao


def compacta(s):
    y = frozenset(j for j, q in enumerate(s["carga"]) if q > 0)
    return dict(x=s["x"], forn=s["forn"], carga=s["carga"], custo=s["custo"], y=y)


def expande(ind, d):
    s = dict(x=[dict(m) for m in ind["x"]], forn=[dict(m) for m in ind["forn"]],
             carga=ind["carga"][:], bloq=[[0] * d["J"] for _ in range(d["I"])],
             custo=ind["custo"])
    for j, m in enumerate(s["x"]):
        for i in m:
            for u in d["conf"][i]:
                s["bloq"][u][j] += 1
    return s


def ga(d, semente, tempo, alfa, tam_pop, n_elite, pc, pm, amostra, cruzamento="pr", bl=False):
    # bl=True: AG memético, aplica a busca local (VND do ILS) ao melhor filho de cada geração
    rng = random.Random(semente)
    inicio = time.time()
    fim = inicio + tempo

    # população inicial: construções gulosas aleatorizadas, sem repetir cromossomo
    pop, vistos = [], set()
    for _ in range(tam_pop):
        ind = compacta(construcao(d, rng, alfa))
        if ind["y"] not in vistos:
            vistos.add(ind["y"])
            pop.append(ind)
    melhor = min(pop, key=lambda e: e["custo"])
    custo_ini = melhor["custo"]
    t_melhor = time.time() - inicio

    ger = 0
    while time.time() < fim:
        ger += 1
        # reprodução: pais por torneio; cruzamento por PR (prob. pc) e mutação
        filhos = []
        while len(filhos) < tam_pop and time.time() < fim:
            p1, p2 = torneio(pop, rng), torneio(pop, rng)
            s = expande(p1, d)
            if rng.random() < pc and p1["y"] != p2["y"]:
                if cruzamento == "pr":
                    r = path_relinking(s, d, p2["y"], rng, amostra, fim)
                    if r is not None:
                        s = r
                else:
                    cruzamento_uniforme(s, d, p2["y"], rng)
            mutacao(s, d, pm, rng)
            filho = compacta(s)
            filhos.append(filho)
            if filho["custo"] < melhor["custo"]:
                melhor = filho
                t_melhor = time.time() - inicio

        # busca local no melhor filho da geração
        if bl and filhos and time.time() < fim:
            k = min(range(len(filhos)), key=lambda f: filhos[f]["custo"])
            s = expande(filhos[k], d)
            busca_local(s, d, rng, fim)
            filhos[k] = compacta(s)
            if filhos[k]["custo"] < melhor["custo"]:
                melhor = filhos[k]
                t_melhor = time.time() - inicio

        # atualização: elitismo + torneio sobre pais e filhos (um por cromossomo)
        unicos = {}
        for ind in pop + filhos:
            if ind["y"] not in unicos or ind["custo"] < unicos[ind["y"]]["custo"]:
                unicos[ind["y"]] = ind
        candidatos = sorted(unicos.values(), key=lambda e: e["custo"])
        nova = candidatos[:n_elite]
        resto = candidatos[n_elite:]
        while len(nova) < tam_pop and resto:
            a, b = rng.sample(range(len(resto)), 2) if len(resto) > 1 else (0, 0)
            nova.append(resto.pop(a if resto[a]["custo"] <= resto[b]["custo"] else b))
        pop = nova

    erros = verificar(expande(melhor, d), d)
    assert not erros, erros[:5]
    return custo_ini, melhor["custo"], t_melhor, ger
