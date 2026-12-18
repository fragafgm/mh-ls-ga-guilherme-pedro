#ILS (Iterated Local Search) com Path Relinking: laço principal.
import math
import random
import time

from solucao import copia, verificar
from construcao import construcao
from busca_local import busca_local
from perturbacao import perturbacao
from path_relinking import path_relinking


def abertas(s):
    return frozenset(j for j, q in enumerate(s["carga"]) if q > 0)


def atualizar_elite(elite, s, tam_elite):
    #elite = as melhores soluções distintas (pelo conjunto de facilidades abertas)
    if any(abertas(e) == abertas(s) for e in elite):
        return
    if len(elite) < tam_elite:
        elite.append(copia(s))
    elif s["custo"] < max(e["custo"] for e in elite):
        elite.remove(max(elite, key=lambda e: e["custo"]))
        elite.append(copia(s))


def ils(d, semente, tempo, alfa, forca, tam_elite, freq_pr, sa=False, t0=0.0015, tf=0.01):
    # sa=True: critério de aceitação do Simulated Annealing (aceita piora com prob. exp(-delta/T))
    rng = random.Random(semente)
    inicio = time.time()
    fim = inicio + tempo
    s = construcao(d, rng, alfa)
    custo_ini = s["custo"]
    busca_local(s, d, rng, fim)
    melhor = copia(s)
    elite = [copia(s)]
    T0 = t0 * s["custo"]                      # temperatura inicial: fração do custo do 1º ótimo local
    Tf = tf * T0                              # temperatura final
    t_melhor = time.time() - inicio
    it = 0
    while time.time() < fim:
        it += 1
        s2 = copia(s)
        perturbacao(s2, d, rng, rng.randint(1, forca))
        busca_local(s2, d, rng, fim)
        atualizar_elite(elite, s2, tam_elite)

        guias = [e for e in elite if abertas(e) != abertas(s)]
        if it % freq_pr == 0 and guias:
            s3 = path_relinking(s, d, abertas(rng.choice(guias)), rng, None, fim)
            if s3 is not None:
                busca_local(s3, d, rng, fim)
                atualizar_elite(elite, s3, tam_elite)
                if s3["custo"] < s2["custo"]:
                    s2 = s3

        delta = s2["custo"] - s["custo"]         # critério de aceitação
        if delta < 0:
            s = s2
        elif sa and delta > 0:
            # resfriamento geométrico ao longo do tempo: T vai de T0 a Tf
            T = T0 * (Tf / T0) ** ((time.time() - inicio) / tempo)
            if rng.random() < math.exp(-delta / T):
                s = s2
        if s["custo"] < melhor["custo"]:
            melhor = copia(s)
            t_melhor = time.time() - inicio
    erros = verificar(melhor, d)
    assert not erros, erros[:5]
    return custo_ini, melhor["custo"], t_melhor, it
