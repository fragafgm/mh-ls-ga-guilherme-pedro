#Path Relinking 

import time

from solucao import copia, mover, desfazer, destino


def fechar_forcado(s, d, j, log):
    for i, q in sorted(s["x"][j].items(), key=lambda t: (-t[1], t[0])):
        while q > 0:
            k = destino(s, d, i, {j}, True)
            if k is None:
                k = destino(s, d, i, {j}, False)
                if k is None:
                    return False
            m = min(q, d["cap"][k] - s["carga"][k])
            mover(s, d, i, j, k, m, log)
            q -= m
    return True


def abrir_forcado(s, d, k, log):
    res = d["cap"][k] - s["carga"][k]
    for i in d["cli_ord"][k]:
        if res == 0:
            break
        if s["bloq"][i][k]:
            continue
        for j in sorted(s["forn"][i], key=lambda j: (-d["c"][i][j], j)):
            if d["c"][i][j] <= d["c"][i][k] or res == 0:
                break
            m = min(s["forn"][i][j], res)
            mover(s, d, i, j, k, m, log)
            res -= m
    return True


def passo(s, d, j, fechar, log):
    return fechar_forcado(s, d, j, log) if fechar else abrir_forcado(s, d, j, log)


def path_relinking(inicio, d, alvo, rng, amostra, fim):
    s = copia(inicio)
    abertas = {j for j in range(d["J"]) if s["carga"][j] > 0}
    restantes = [(j, True) for j in abertas - alvo] + [(j, False) for j in alvo - abertas]
    logs = []                                   # registro de cada passo dado
    melhor_custo, melhor_passo = None, 0
    while restantes and time.time() < fim:
        cand = restantes if amostra is None or len(restantes) <= amostra \
            else rng.sample(restantes, amostra)
        escolhido, custo_esc = None, None
        for mov in cand:                        # avalia cada movimento: aplica e desfaz
            log = []
            ok = passo(s, d, mov[0], mov[1], log)
            if ok and (custo_esc is None or s["custo"] < custo_esc):
                escolhido, custo_esc = mov, s["custo"]
            desfazer(s, d, log)
        if escolhido is None:                   # nenhum movimento possível
            break
        log = []
        passo(s, d, escolhido[0], escolhido[1], log)
        logs.append(log)
        restantes.remove(escolhido)
        if melhor_custo is None or s["custo"] < melhor_custo:
            melhor_custo, melhor_passo = s["custo"], len(logs)
    if melhor_custo is None:
        return None
    for log in reversed(logs[melhor_passo:]):   # volta até o melhor ponto do caminho
        desfazer(s, d, log)
    return s
