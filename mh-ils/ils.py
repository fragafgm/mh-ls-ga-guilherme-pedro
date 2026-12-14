#ILS (Iterated Local Search) com Path Relinking: laço principal.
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


def ils(d, semente, tempo, alfa, forca, tam_elite, freq_pr):
    rng = random.Random(semente)
    inicio = time.time()
    fim = inicio + tempo
    s = construcao(d, rng, alfa)
    custo_ini = s["custo"]
    busca_local(s, d, rng, fim)
    elite = [copia(s)]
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

        if s2["custo"] < s["custo"]:              # critério de aceitação
            s = s2
            t_melhor = time.time() - inicio
    erros = verificar(s, d)
    assert not erros, erros[:5]
    return custo_ini, s["custo"], t_melhor, it
