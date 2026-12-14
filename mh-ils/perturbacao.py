#Perturbação do ILS.
from solucao import alocar, desalocar, destino


def perturbacao(s, d, rng, forca):
    #Fecha facilidades abertas sorteadas e manda cada cliente afetado para a facilidade mais barata que o aceite (aberta ou não), exceto as fechadas agora.
    abertas = [j for j in range(d["J"]) if s["carga"][j] > 0]
    fechadas = set(rng.sample(abertas, min(forca, len(abertas))))
    soltos = []
    for j in fechadas:
        for i, q in list(s["x"][j].items()):
            desalocar(s, d, i, j, q)
            soltos.append((i, j, q))
    rng.shuffle(soltos)
    for i, j, q in soltos:
        while q > 0:
            k = destino(s, d, i, fechadas, False)
            if k is None:
                # não coube em lugar nenhum: volta para a facilidade de origem
                # (sempre possível: j só recebe de volta os próprios clientes)
                alocar(s, d, i, j, q)
                break
            m = min(q, d["cap"][k] - s["carga"][k])
            alocar(s, d, i, k, m)
            q -= m
