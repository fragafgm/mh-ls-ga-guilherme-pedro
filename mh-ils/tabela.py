
import csv
import os
import statistics

base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTES = [("ILS+PR", "mh-ils/resultados/ils_rodadas.csv"),
          ("ILS", "mh-ils/resultados_sem_pr/ils_rodadas.csv"),
          ("AG+PR", "mh-ga/resultados/ga_rodadas.csv"),
          ("AG", "mh-ga/resultados_sem_pr/ga_rodadas.csv")]
METODOS = [m for m, _ in FONTES]

# rodadas[(instância, método)] = lista de linhas do CSV
rodadas = {}
for metodo, arq in FONTES:
    caminho = os.path.join(base, arq)
    if os.path.exists(caminho):
        for r in csv.DictReader(open(caminho)):
            rodadas.setdefault((r["instancia"], metodo), []).append(r)
instancias = sorted({i for i, _ in rodadas}, key=lambda i: int(i[2:]))

met = {}
for chave, rs in rodadas.items():
    ini = [int(r["inicial"]) for r in rs]
    fin = [int(r["final"]) for r in rs]
    met[chave] = dict(bini=min(ini), best=min(fin), max=max(fin), avg=statistics.mean(fin),
                      std=statistics.stdev(fin) if len(fin) > 1 else 0.0,
                      avgt=statistics.mean(float(r["t_melhor"]) for r in rs), n=len(rs))

sep = "=" * 95
linhas = [sep, "TABELA COMPARATIVA DE MÉTRICAS DE DESEMPENHO PARA 10 RODADAS", sep,
          f"{'Inst':7s}| {'MH':7s}| {'BIni':>10s} | {'Best':>10s} | {'Gap':>7s} | {'Max':>10s} | "
          f"{'Avg':>10s} | {'Std':>7s} | {'AvgT':>6s}", "-" * 95]
incompleta = False
for inst in instancias:
    for metodo in METODOS:
        if (inst, metodo) not in met:
            continue
        m = met[(inst, metodo)]
        marca = "" if m["n"] == 10 else f"  * {m['n']} rodadas"
        incompleta |= m["n"] != 10
        linhas.append(f"{inst:7s}| {metodo:7s}| {m['bini']:10.2f} | {m['best']:10.2f} | "
                      f"{(m['bini'] - m['best']) / m['best'] * 100:6.2f}% | {m['max']:10.2f} | "
                      f"{m['avg']:10.2f} | {m['std']:7.2f} | {m['avgt']:6.1f}{marca}")
linhas.append(sep)
if incompleta:
    linhas.append("* instância ainda incompleta (menos de 10 rodadas)")

# resumo da comparação: média (Avg) de cada método e ganho do Path Relinking
linhas += ["", "COMPARAÇÃO ENTRE OS MÉTODOS (Avg = valor médio das 10 rodadas)", "-" * 95,
           f"{'Inst':7s}| " + " | ".join(f"{m:>10s}" for m in METODOS)
           + " | ganho PR ILS | ganho PR AG | melhor", "-" * 95]
for inst in instancias:
    avg = {m: met[(inst, m)]["avg"] for m in METODOS if (inst, m) in met}
    cel = " | ".join(f"{avg[m]:10.1f}" if m in avg else f"{'-':>10s}" for m in METODOS)

    def ganho(com, sem):
        if com in avg and sem in avg:
            return f"{(avg[sem] - avg[com]) / avg[sem] * 100:+11.2f}%"
        return f"{'-':>12s}"
    linhas.append(f"{inst:7s}| {cel} | {ganho('ILS+PR', 'ILS')} | {ganho('AG+PR', 'AG')}"
                  f" | {min(avg, key=avg.get)}")
linhas += ["-" * 95, "ganho PR = quanto o Path Relinking reduziu o custo médio (positivo = melhorou)"]

texto = "\n".join(linhas)
print(texto)
with open("tabela.txt", "w") as f:
    f.write(texto + "\n")
