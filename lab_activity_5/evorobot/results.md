# Lab Activity 5 - Experimental Results

## Obiettivo
Questo file riporta i risultati dei 2 step richiesti dal lab, eseguiti nel container con ARGoS.

- Ambiente: container IRS_container
- Script: ga.py
- Modalita di valutazione individuo: media su N_EVAL=3 simulazioni
- Replica sperimentale: 5 run per configurazione
- Seed usati: 12345, 12346, 12347, 12348, 12349

## Parametri comuni

- GENOME_LENGTH: 50
- POP_SIZE: 10
- GENERATIONS: 5
- MUTATION_RATE: 0.1
- MUTATION_INTENSITY: 1
- N_EVAL: 3
- Selezione: roulette
- Workers: 4

---

## Step 1 - Confronto crossover (CX_RATE in {0, 0.5, 1})

### Configurazione
- Survivor operator: replacement
- Crossover variato: CX_RATE = 0, 0.5, 1

### Best fitness per run

| Variante | Run1 | Run2 | Run3 | Run4 | Run5 |
|---|---:|---:|---:|---:|---:|
| CX_RATE=0.0 | 0.9629 | 0.7770 | 0.7511 | 0.8902 | 0.9791 |
| CX_RATE=0.5 | 0.7194 | 0.8635 | 0.8062 | 0.9535 | 0.9452 |
| CX_RATE=1.0 | 0.8447 | 0.8717 | 0.7448 | 0.8586 | 0.9443 |

### Statistiche aggregate

| Variante | Mean(best) | Median(best) | Std(best) | Min(best) | Max(best) | Mean time/run (s) |
|---|---:|---:|---:|---:|---:|---:|
| CX_RATE=0.0 | 0.8721 | 0.8902 | 0.0935 | 0.7511 | 0.9791 | 2.23 |
| CX_RATE=0.5 | 0.8576 | 0.8635 | 0.0879 | 0.7194 | 0.9535 | 2.34 |
| CX_RATE=1.0 | 0.8528 | 0.8586 | 0.0640 | 0.7448 | 0.9443 | 2.30 |

### Esito Step 1
Migliore configurazione (criterio: median(best)): CX_RATE=0.0.

---

## Step 2 - Confronto replacement vs elitism

### Configurazione
- CX_RATE: 0
- ELITE_SIZE: 5
- Confronto survivor operator: replacement vs elitism

### Best fitness per run

| Variante | Run1 | Run2 | Run3 | Run4 | Run5 |
|---|---:|---:|---:|---:|---:|
| replacement | 0.8566 | 0.7475 | 0.8806 | 0.9160 | 0.9757 |
| elitism | 0.7088 | 0.4865 | 0.7969 | 0.9597 | 0.9646 |

### Statistiche aggregate

| Variante | Mean(best) | Median(best) | Std(best) | Min(best) | Max(best) | Mean time/run (s) |
|---|---:|---:|---:|---:|---:|---:|
| replacement | 0.8753 | 0.8806 | 0.0754 | 0.7475 | 0.9757 | 2.32 |
| elitism | 0.7833 | 0.7969 | 0.1776 | 0.4865 | 0.9646 | 2.30 |

### Esito Step 2
Migliore configurazione (criterio: median(best)): replacement.

---

## Conclusione generale
Con questo set di parametri e 5 repliche:

- Step 1: il crossover non migliora i risultati, e CX_RATE=0 risulta il migliore per mediana.
- Step 2: replacement risulta migliore di elitism sia in media sia in mediana, con minore variabilita.

Questi risultati sono coerenti con il carattere stocastico del problema e rappresentano una base utile per gli step successivi del lab (es. confronto selezione roulette vs tournament).
