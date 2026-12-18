"""Experimentos do AG

Uso:
    python3 main_ga.py instancias/I_50.txt                 # 10 rodadas, |J| segundos cada
    python3 main_ga.py instancias/I_50.txt instancias/I_100.txt
    python3 main_ga.py toy.txt --tempo 2 --rodadas 3       # teste rápido
    python3 main_ga.py instancias/I_50.txt --cruzamento uniforme --saida resultados_sem_pr
    python3 main_ga.py instancias/I_500.txt --bl --saida resultados_bl   # AG + busca local
"""
import argparse
import os
import statistics

from instancia import ler_instancia
from solucao import preparar
from ga import ga

ap = argparse.ArgumentParser()
ap.add_argument("instancias", nargs="+")
ap.add_argument("--rodadas", type=int, default=10)
ap.add_argument("--tempo", type=float, default=None, help="padrão: |J| segundos")
ap.add_argument("--alfa", type=float, default=0.2, help="LRC da construção (população inicial)")
ap.add_argument("--pop", type=int, default=30, help="tamanho da população")
ap.add_argument("--elite", type=int, default=2, help="melhores que passam direto")
ap.add_argument("--pc", type=float, default=0.9, help="probabilidade de cruzamento")
ap.add_argument("--mut", type=float, default=1.0, help="genes mutados por filho, em média (pm = mut/|J|)")
ap.add_argument("--amostra", type=int, default=5, help="movimentos avaliados por passo do Path Relinking")
ap.add_argument("--cruzamento", choices=["pr", "uniforme"], default="pr",
                help="pr = Path Relinking (principal); uniforme = variante sem PR")
ap.add_argument("--bl", action="store_true", help="busca local (VND) no melhor filho de cada geração")
ap.add_argument("--saida", default="resultados")
a = ap.parse_args()
os.makedirs(a.saida, exist_ok=True)

csv = os.path.join(a.saida, "ga_rodadas.csv")
if not os.path.exists(csv):
    with open(csv, "w") as f:
        f.write("instancia,semente,tempo_limite,inicial,final,t_melhor,geracoes\n")

for caminho in a.instancias:
    d = ler_instancia(caminho)
    preparar(d)                     # feito uma vez por instância, fora do cronômetro
    tempo = a.tempo if a.tempo else d["J"]
    pm = a.mut / d["J"]
    ini, fin, tms = [], [], []
    for semente in range(a.rodadas):
        c0, c1, tm, ger = ga(d, semente, tempo, a.alfa, a.pop, a.elite, a.pc, pm, a.amostra,
                             a.cruzamento, a.bl)
        ini.append(c0)
        fin.append(c1)
        tms.append(tm)
        print(f"{d['nome']}  semente {semente}  inicial {c0}  final {c1}  "
              f"t_melhor {tm:.1f}s  geracoes {ger}", flush=True)
        with open(csv, "a") as f:
            f.write(f"{d['nome']},{semente},{tempo},{c0},{c1},{tm:.2f},{ger}\n")

    bini, best = min(ini), min(fin)
    linha = (f"{d['nome']:7s}| GA  | {bini:10.2f} | {best:10.2f} | "
             f"{(bini - best) / best * 100:6.2f}% | {max(fin):10.2f} | "
             f"{statistics.mean(fin):10.2f} | {statistics.stdev(fin) if len(fin) > 1 else 0:8.2f} | "
             f"{statistics.mean(tms):6.1f}")
    print("Inst   |  MH |    BIni    |    Best    |   Gap   |    Max     |"
          "    Avg     |   Std    |  AvgT")
    print(linha)
    with open(os.path.join(a.saida, "ga_resumo.txt"), "a") as f:
        f.write(linha + "\n")
