#Busca local do ILS: VND com quatro vizinhanças.
import time

from solucao import mover, desfazer, destino


def transferir(s, d, rng, fim):
    #Vizinhança 1: passar (parte de) um cliente i de j para outra facilidade aberta k.
    c, cap, cf, carga = d["c"], d["cap"], d["cf"], s["carga"]
    melhorou = False
    clientes = list(range(d["I"]))
    rng.shuffle(clientes)
    for i in clientes:
        if time.time() > fim:
            break
        for j in list(s["forn"][i]):
            if j not in s["forn"][i]:
                continue
            q0 = s["forn"][i][j]
            sozinho = len(s["x"][j]) == 1          # se i sair, j fecha
            limite = c[i][j] + (cf[j] / q0 if sozinho else 0)
            for k in d["fac_ord"][i]:
                if c[i][k] >= limite:
                    break                          # daqui em diante nada melhora
                if k == j or carga[k] == 0 or carga[k] == cap[k] or s["bloq"][i][k]:
                    continue
                q = min(q0, cap[k] - carga[k])
                delta = q * (c[i][k] - c[i][j]) - (cf[j] if sozinho and q == q0 else 0)
                if delta < 0:
                    mover(s, d, i, j, k, q, [])
                    melhorou = True
                    break
    return melhorou


def trocar(s, d, rng, fim):
    #Vizinhança 2: troca de m unidades entre dois clientes de facilidades diferentes (i sai de j para k, h sai de k para j).
    c, carga = d["c"], s["carga"]
    melhorou = False
    clientes = list(range(d["I"]))
    rng.shuffle(clientes)
    for i in clientes:
        if time.time() > fim:
            break
        for j in list(s["forn"][i]):
            if j not in s["forn"][i]:
                continue
            achou = False
            for k in d["fac_ord"][i]:
                if c[i][k] >= c[i][j]:
                    break                          # i não ganha nada indo para k
                if carga[k] == 0:
                    continue
                for h, qh in list(s["x"][k].items()):
                    if h == i or c[i][k] - c[i][j] + c[h][j] - c[h][k] >= 0:
                        continue
                    qi = s["forn"][i][j]
                    m = min(qi, qh)
                    # conflitos: o único cliente que pode bloquear i em k é o próprio h,
                    # e só se h não sair inteiro de k (idem para h em j)
                    hi = h in d["conf_s"][i]
                    if s["bloq"][i][k] - (hi and m == qh) > 0 or s["bloq"][h][j] - (hi and m == qi) > 0:
                        continue
                    mover(s, d, i, j, k, m, [])
                    mover(s, d, h, k, j, m, [])
                    melhorou = achou = True
                    break
                if achou:
                    break
    return melhorou


def fechar(s, d, rng, fim):
    #Vizinhança 3: esvaziar uma facilidade aberta j, levando cada cliente para a facilidade aberta mais barata possível. Aceita só se o custo total cair.
    melhorou = False
    abertas = [j for j in range(d["J"]) if s["carga"][j] > 0]
    rng.shuffle(abertas)
    for j in abertas:
        if time.time() > fim:
            break
        if s["carga"][j] == 0:
            continue
        antes, log, ok = s["custo"], [], True
        for i, q in list(s["x"][j].items()):
            while q > 0 and ok:
                k = destino(s, d, i, {j}, True)
                if k is None:
                    ok = False
                else:
                    m = min(q, d["cap"][k] - s["carga"][k])
                    mover(s, d, i, j, k, m, log)
                    q -= m
            # o aumento no transporte já superou a economia do custo fixo: desiste
            if not ok or (s["carga"][j] > 0 and s["custo"] - antes >= d["cf"][j]):
                ok = False
                break
        if ok and s["custo"] < antes:
            melhorou = True
        else:
            desfazer(s, d, log)
    return melhorou


def abrir(s, d, rng, fim):
    #Vizinhança 4: abrir uma facilidade fechada k e trazer para ela, do mais barato para o mais caro, os clientes que ficam mais baratos em k.
    c = d["c"]
    melhorou = False
    fechadas = [k for k in range(d["J"]) if s["carga"][k] == 0]
    rng.shuffle(fechadas)
    for k in fechadas:
        if time.time() > fim:
            break
        antes, log, res = s["custo"], [], d["cap"][k]
        for i in d["cli_ord"][k]:
            if res == 0:
                break
            if s["bloq"][i][k]:
                continue
            for j in sorted(s["forn"][i], key=lambda j: -c[i][j]):   # mais caro primeiro
                if c[i][j] <= c[i][k] or res == 0:
                    break
                m = min(s["forn"][i][j], res)
                mover(s, d, i, j, k, m, log)
                res -= m
        if s["custo"] < antes:
            melhorou = True
        else:
            desfazer(s, d, log)
    return melhorou


def busca_local(s, d, rng, fim):
    #VND com as quatro vizinhanças (primeira melhoria em cada uma): sempre que uma vizinhança melhora, volta para a primeira.
    vizinhancas = [transferir, trocar, fechar, abrir]
    v = 0
    while v < len(vizinhancas) and time.time() < fim:
        v = 0 if vizinhancas[v](s, d, rng, fim) else v + 1
