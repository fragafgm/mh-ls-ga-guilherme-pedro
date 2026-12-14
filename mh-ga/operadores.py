from solucao import desfazer
from path_relinking import fechar_forcado, abrir_forcado


def torneio(pop, rng):
    a, b = rng.choice(pop), rng.choice(pop)
    return a if a["custo"] <= b["custo"] else b


def cruzamento_uniforme(s, d, alvo, rng):
    abertas = {j for j in range(d["J"]) if s["carga"][j] > 0}
    for j in sorted(abertas ^ alvo):
        if rng.random() < 0.5:
            if j in abertas:                    # no pai 2, j está fechada
                log = []
                if not fechar_forcado(s, d, j, log):
                    desfazer(s, d, log)
            else:                               # no pai 2, j está aberta
                abrir_forcado(s, d, j, [])


def mutacao(s, d, pm, rng):
    for j in range(d["J"]):
        if rng.random() < pm:
            if s["carga"][j] > 0:
                log = []
                if not fechar_forcado(s, d, j, log):
                    desfazer(s, d, log)         # não coube: mantém j aberta
            else:
                abrir_forcado(s, d, j, [])
