def preparar(d):
    #listas ordenadas por custo de transporte, usadas pela construção e pela busca
    d["fac_ord"] = [sorted(range(d["J"]), key=lambda j: d["c"][i][j]) for i in range(d["I"])]
    d["cli_ord"] = [sorted(range(d["I"]), key=lambda i: d["c"][i][j]) for j in range(d["J"])]
    d["conf_s"] = [set(l) for l in d["conf"]]


def solucao_vazia(d):
    return dict(x=[{} for _ in range(d["J"])], forn=[{} for _ in range(d["I"])],
                carga=[0] * d["J"], bloq=[[0] * d["J"] for _ in range(d["I"])], custo=0)


def copia(s):
    return dict(x=[dict(m) for m in s["x"]], forn=[dict(m) for m in s["forn"]],
                carga=s["carga"][:], bloq=[l[:] for l in s["bloq"]], custo=s["custo"])


def alocar(s, d, i, j, q):
    #envia mais q unidades de j para i
    if s["carga"][j] == 0:
        s["custo"] += d["cf"][j]                    # j abre
    if i not in s["x"][j]:
        s["x"][j][i] = 0
        s["forn"][i][j] = 0
        for u in d["conf"][i]:
            s["bloq"][u][j] += 1
    s["x"][j][i] += q
    s["forn"][i][j] += q
    s["carga"][j] += q
    s["custo"] += q * d["c"][i][j]


def desalocar(s, d, i, j, q):
    #retira q unidades do envio de j para i
    s["x"][j][i] -= q
    s["forn"][i][j] -= q
    s["carga"][j] -= q
    s["custo"] -= q * d["c"][i][j]
    if s["x"][j][i] == 0:
        del s["x"][j][i]
        del s["forn"][i][j]
        for u in d["conf"][i]:
            s["bloq"][u][j] -= 1
    if s["carga"][j] == 0:
        s["custo"] -= d["cf"][j]                    # j fecha


def mover(s, d, i, j, k, q, log):
    #passa q unidades do cliente i da facilidade j para k (registra para desfazer)
    desalocar(s, d, i, j, q)
    alocar(s, d, i, k, q)
    log.append((i, j, k, q))


def desfazer(s, d, log):
    for i, j, k, q in reversed(log):
        desalocar(s, d, i, k, q)
        alocar(s, d, i, j, q)


def destino(s, d, i, proibidas, so_abertas):
    #facilidade mais barata para i com capacidade sobrando e sem conflito
    for k in d["fac_ord"][i]:
        if k in proibidas or (so_abertas and s["carga"][k] == 0):
            continue
        if s["carga"][k] < d["cap"][k] and s["bloq"][i][k] == 0:
            return k
    return None


def custo_total(s, d):
    #função objetivo calculada do zero, direto da formulação
    z = sum(d["cf"][j] for j in range(d["J"]) if s["carga"][j] > 0)
    for j in range(d["J"]):
        z += sum(d["c"][i][j] * q for i, q in s["x"][j].items())
    return z


def verificar(s, d):
    #confere todas as restrições da formulação; devolve a lista de violações
    erros = []
    recebido = [0] * d["I"]
    for j in range(d["J"]):
        if sum(s["x"][j].values()) > d["cap"][j]:
            erros.append(f"capacidade violada na facilidade {j + 1}")
        for i, q in s["x"][j].items():
            if q <= 0 or q > d["dem"][i]:
                erros.append(f"x[{i + 1},{j + 1}] = {q} fora de [1, d_i]")
            recebido[i] += q
            if any(u in s["x"][j] for u in d["conf"][i]):
                erros.append(f"conflito: cliente {i + 1} na facilidade {j + 1}")
    for i in range(d["I"]):
        if recebido[i] != d["dem"][i]:
            erros.append(f"demanda do cliente {i + 1}: {recebido[i]} != {d['dem'][i]}")
    if custo_total(s, d) != s["custo"]:
        erros.append("custo incremental diferente do custo recalculado")
    return erros
