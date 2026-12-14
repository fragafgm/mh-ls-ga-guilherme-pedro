# Metaheurísticas: CFLP com clientes conflitantes

Trabalho desenvolvido para a disciplina de **Metaheurísticas**. Resolve o Problema de Localização de Facilidades Capacitadas (múltiplas fontes) com pares de clientes conflitantes usando duas metaheurísticas:

- `mh-ils/`: Iterated Local Search (ILS) com Path Relinking
- `mh-ga/`: Algoritmo Genético (AG) com Path Relinking

Cada pasta contém o código, as instâncias (`instancias/`) e os resultados obtidos (`resultados/` com Path Relinking e `resultados_sem_pr/` sem Path Relinking).

Requisito: Python 3, sem bibliotecas externas.

## Rodar uma instância

Dentro de `mh-ils/` ou de `mh-ga/`:

```bash
python3 main_ils.py instancias/I_50.txt --saida meus_resultados   # ILS
python3 main_ga.py  instancias/I_50.txt --saida meus_resultados   # AG
```

Por padrão são 10 rodadas (sementes 0 a 9), cada uma com |J| segundos (na I_50, 50 s por rodada).

Teste rápido:

```bash
python3 main_ils.py toy.txt --tempo 2 --rodadas 3 --saida teste
```

Na `toy.txt`, o AG não melhora a solução inicial, porque todas as soluções abrem as mesmas 4 facilidades. Para testar o AG, use a I_50.

Variantes sem Path Relinking:

```bash
python3 main_ils.py instancias/I_50.txt --freq-pr 1000000000 --saida meus_resultados_sem_pr
python3 main_ga.py  instancias/I_50.txt --cruzamento uniforme --saida meus_resultados_sem_pr
```

## Rodar todas as instâncias (maratona)

```bash
python3 main_ils.py instancias/I_*.txt --saida meus_resultados
python3 main_ga.py  instancias/I_*.txt --saida meus_resultados
```

Cada método leva cerca de 16,5 horas (soma de |J| segundos × 10 rodadas nas 13 instâncias).

## Saída

- Cada rodada é exibida no terminal e gravada em `<saida>/ils_rodadas.csv` (ou `ga_rodadas.csv`).
- A linha da tabela (BIni, Best, Gap, Max, Avg, Std, AvgT) de cada instância vai para `<saida>/ils_resumo.txt` (ou `ga_resumo.txt`).
- Os arquivos de saída são acrescentados a cada execução. Use uma pasta `--saida` nova para não misturar com os resultados já salvos.
- `python3 tabela.py` monta a tabela comparativa dos 4 métodos (ILS e AG, com e sem Path Relinking) a partir das pastas `resultados/` e `resultados_sem_pr/`, e a salva em `tabela.txt`.
