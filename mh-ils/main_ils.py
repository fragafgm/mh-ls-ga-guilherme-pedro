"""Experimentos do ILS

Uso:
    python3 main_ils.py instancias/I_50.txt                 # 10 rodadas, |J| segundos cada
    python3 main_ils.py instancias/I_50.txt instancias/I_100.txt
    python3 main_ils.py toy.txt --tempo 2 --rodadas 3       # teste rápido
    python3 main_ils.py instancias/I_500.txt --sa --saida resultados_sa   # ILS + SA
"""
import argparse
import os
import statistics

from instancia import ler_instancia
from solucao import preparar
from ils import ils

ap = argparse.ArgumentParser()
ap.add_argument("instancias", nargs="+")
ap.add_argument("--rodadas", type=int, default=10)
ap.add_argument("--tempo", type=float, default=None, help="padrão: |J| segundos")
ap.add_argument("--alfa", type=float, default=0.2)
ap.add_argument("--forca", type=int, default=3, help="fecha de 1 a FORCA facilidades")
ap.add_argument("--elite", type=int, default=5, help="tamanho da elite do Path Relinking")
ap.add_argument("--freq-pr", type=int, default=10, help="Path Relinking a cada FREQ_PR iterações")
ap.add_argument("--sa", action="store_true", help="critério de aceitação do Simulated Annealing")
ap.add_argument("--t0", type=float, default=0.0015, help="SA: T0 = T0 x custo do 1º ótimo local")
ap.add_argument("--tf", type=float, default=0.01, help="SA: Tf = TF x T0")
ap.add_argument("--saida", default="resultados")
a = ap.parse_args()
os.makedirs(a.saida, exist_ok=True)

csv = os.path.join(a.saida, "ils_rodadas.csv")
if not os.path.exists(csv):
    with open(csv, "w") as f:
        f.write("instancia,semente,tempo_limite,inicial,final,t_melhor,iteracoes\n")

for caminho in a.instancias:
    d = ler_instancia(caminho)
    preparar(d)                     # feito uma vez por instância, fora do cronômetro
    tempo = a.tempo if a.tempo else d["J"]
    ini, fin, tms = [], [], []
    for semente in range(a.rodadas):
        c0, c1, tm, it = ils(d, semente, tempo, a.alfa, a.forca, a.elite, a.freq_pr,
                             a.sa, a.t0, a.tf)
        ini.append(c0)
        fin.append(c1)
        tms.append(tm)
        print(f"{d['nome']}  semente {semente}  inicial {c0}  final {c1}  "
              f"t_melhor {tm:.1f}s  iteracoes {it}", flush=True)
        with open(csv, "a") as f:
            f.write(f"{d['nome']},{semente},{tempo},{c0},{c1},{tm:.2f},{it}\n")

    bini, best = min(ini), min(fin)
    linha = (f"{d['nome']:7s}| ILS | {bini:10.2f} | {best:10.2f} | "
             f"{(bini - best) / best * 100:6.2f}% | {max(fin):10.2f} | "
             f"{statistics.mean(fin):10.2f} | {statistics.stdev(fin) if len(fin) > 1 else 0:8.2f} | "
             f"{statistics.mean(tms):6.1f}")
    print("Inst   |  MH |    BIni    |    Best    |   Gap   |    Max     |"
          "    Avg     |   Std    |  AvgT")
    print(linha)
    with open(os.path.join(a.saida, "ils_resumo.txt"), "a") as f:
        f.write(linha + "\n")
