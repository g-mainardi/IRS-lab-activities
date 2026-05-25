# Lab Activity 5 - Requirement Check

Questo documento verifica, punto per punto, i requisiti in [lab_activity_5/lab-activity_5.md](lab_activity_5/lab-activity_5.md).

## Sintesi

- Requisiti implementativi GA: completati.
- Requisiti sperimentali principali (7, 9, 11): completati con file JSON e report.
- Q5 e Q6 (effetto di `n_eval` e aggregazione `min`): completati con nuove evidenze.
- Attivita qualitative (1, 2, 4): tecnicamente coperte, ma da raccontare meglio nel testo della relazione finale.

## Checklist Requisiti

| # | Requisito | Stato | Evidenza | Nota per il report |
|---|---|---|---|---|
| 1 | Analizzare il codice in dettaglio | Parzialmente documentato | [lab_activity_5/evorobot/ga.py](lab_activity_5/evorobot/ga.py), [lab_activity_5/README.md](lab_activity_5/README.md) | Nel report descrivere pipeline GA: inizializzazione, valutazione ARGoS, selezione, crossover, mutazione, survivor. |
| 2 | Generare una soluzione random e testarla | Parzialmente documentato | [lab_activity_5/evorobot/ga.py](lab_activity_5/evorobot/ga.py), [lab_activity_5/evorobot/test-controller-nn.lua](lab_activity_5/evorobot/test-controller-nn.lua) | Aggiungere nel report un esempio esplicito di run iniziale con fitness e breve commento comportamento. |
| 3 | Mutazione gaussiana (mean 0, std 1) con probabilita `pM` per gene | Completato | [lab_activity_5/evorobot/ga.py](lab_activity_5/evorobot/ga.py#L423) | Implementata con `random.gauss(0, mutation_intensity)` e clipping in [-1,1]. |
| 4 | Test qualitativo: fitness circa 0.9 in poche generazioni | Completato | [lab_activity_5/evorobot/intensive_search_results.json](lab_activity_5/evorobot/intensive_search_results.json), [lab_activity_5/evorobot/best_genome.lua](lab_activity_5/evorobot/best_genome.lua) | Ottenuto best fitness 0.9831 con ricerca intensiva. |
| 5 | Ruolo di `n_eval`; effetto di `n_eval=1` | Completato | [lab_activity_5/evorobot/neval1_results.json](lab_activity_5/evorobot/neval1_results.json), [lab_activity_5/evorobot/neval3_mean_results.json](lab_activity_5/evorobot/neval3_mean_results.json) | `n_eval=1`: mean_best 0.9239, std 0.0869, runtime 0.86s. `n_eval=3` (mean): mean_best 0.7750, std 0.0939, runtime 2.66s. Con `n_eval=3` valutazione piu robusta ma piu costosa/penalizzante. |
| 6 | `n_eval=3` con `min` invece di `mean` | Completato | [lab_activity_5/evorobot/neval3_min_results.json](lab_activity_5/evorobot/neval3_min_results.json), [lab_activity_5/evorobot/neval3_mean_results.json](lab_activity_5/evorobot/neval3_mean_results.json) | Con `min` si ottiene valutazione piu conservativa (worst-case): mean_best 0.8048, median_best 0.9146, varianza maggiore rispetto a `mean` in questo set. |
| 7 | Confronto `CX_RATE in {0,0.5,1}` su 5 run (media/mediana) | Completato | [lab_activity_5/evorobot/cx_sweep_results.json](lab_activity_5/evorobot/cx_sweep_results.json), [lab_activity_5/evorobot/results.md](lab_activity_5/evorobot/results.md#L25) | Nel setup usato, migliore mediana con `CX_RATE=0.0`. |
| 8 | Implementare elitism | Completato | [lab_activity_5/evorobot/ga.py](lab_activity_5/evorobot/ga.py#L445) | Preservazione dei migliori `elite_size` individui. |
| 9 | Confronto replacement vs elitism (5 repliche, media/mediana) | Completato | [lab_activity_5/evorobot/survivor_sweep_results.json](lab_activity_5/evorobot/survivor_sweep_results.json), [lab_activity_5/evorobot/results.md](lab_activity_5/evorobot/results.md#L52) | Nel test svolto risulta migliore `replacement` (mediana 0.8806 vs 0.7969). |
| 10 | Implementare tournament selection | Completato | [lab_activity_5/evorobot/ga.py](lab_activity_5/evorobot/ga.py#L382) | Implementata selezione torneo semplice con `tournament_size` configurabile. |
| 11 | Confronto tournament vs roulette con setting precedente | Completato | [lab_activity_5/evorobot/selection_sweep_results.json](lab_activity_5/evorobot/selection_sweep_results.json) | Risultato: `tournament` migliore per mediana (0.9061) rispetto a `roulette` (0.7802). |

## Conclusione Operativa

Per la consegna, i requisiti tecnici e sperimentali richiesti risultano coperti. Per rendere il report piu forte:

1. Aggiungere una breve sezione narrativa sui punti 1-2 (analisi codice + test random iniziale).
2. Riportare in tabella i summary dei file JSON dei punti 5, 6, 11.
3. Citare il GENOME finale ad alto fitness da [lab_activity_5/evorobot/best_genome.lua](lab_activity_5/evorobot/best_genome.lua).
