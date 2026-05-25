# Lab Activity 5: Evorobot

This folder contains the evolutionary robotics experiment for phototaxis with a neural controller.

## 1. What Is In This Activity

- `evorobot/ga.py`: genetic algorithm runner.
- `evorobot/intensive_search.py`: multi-stage parameter search for high-fitness genomes.
- `evorobot/evaluate-controller-nn.argos`: headless evaluation scenario used by `ga.py`.
- `evorobot/test-controller-nn.lua`: controller used for visual/manual testing.
- `evorobot/test-controller-nn.argos`: ARGoS scenario for testing fixed genomes.
- `evorobot/ga_config.standard.json`: standard parameter configuration.
- `evorobot/cx_sweep_results.json`: results of crossover comparison (`CX_RATE in {0, 0.5, 1}`).
- `evorobot/survivor_sweep_results.json`: results of replacement vs elitism comparison.
- `evorobot/selection_sweep_results.json`: results of roulette vs tournament comparison.
- `evorobot/neval1_results.json`: results with `n_eval = 1`.
- `evorobot/neval3_mean_results.json`: results with `n_eval = 3` and mean aggregation.
- `evorobot/neval3_min_results.json`: results with `n_eval = 3` and min aggregation.
- `evorobot/intensive_search_results.json`: full report of the intensive two-stage search.

## 2. Run Policy

Run everything inside the Docker container (`IRS_container`), because ARGoS is available there.

Base command pattern:

```bash
docker exec IRS_container bash -lc "cd /root/Desktop/lab_activities/lab_activity_5/evorobot && <COMMAND>"
```

## 3. GA Configuration via JSON (Recommended)

The script supports a config file:

- `--config <file.json>` loads default values.
- CLI arguments override JSON values.

Standard run:

```bash
docker exec IRS_container bash -lc "cd /root/Desktop/lab_activities/lab_activity_5/evorobot && python3 ga.py --config ga_config.standard.json"
```

Run with overrides (example):

```bash
docker exec IRS_container bash -lc "cd /root/Desktop/lab_activities/lab_activity_5/evorobot && python3 ga.py --config ga_config.standard.json --runs 10 --cx-rate 0.5 --workers 6"
```

## 4. Best Genome Export

`ga.py` can export best genomes automatically:

- `--best-out`: detailed JSON report (all variants/runs + best overall)
- `--best-txt-out`: one-line CSV genome string
- `--best-lua-out`: Lua table ready for direct loading

Typical output files:

- `generated/ga/best_genomes.json`
- `generated/ga/best_genome.txt`
- `generated/ga/best_genome.lua`
- `best_genome.lua` (tracked snapshot used for final demo/report)

## 5. How `test-controller-nn.lua` Loads GENOME

The controller now resolves GENOME in this order:

1. File pointed by environment variable `GENOME_FILE`
2. `best_genome.lua`
3. `generated/ga/best_genome.lua`
4. `best_genome.txt`
5. `generated/ga/best_genome.txt`
6. Internal fallback constant (`GENOME_FALLBACK`)

So, after a GA run that writes `best_genome.lua`, no manual copy/paste is required.

## 6. Quick Validation Commands

Check Python syntax of GA:

```bash
docker exec IRS_container bash -lc "cd /root/Desktop/lab_activities/lab_activity_5/evorobot && python3 -m py_compile ga.py"
```

Run a short smoke test of GA:

```bash
docker exec IRS_container bash -lc "cd /root/Desktop/lab_activities/lab_activity_5/evorobot && python3 ga.py --config ga_config.standard.json --generations 1 --pop-size 4 --n-eval 1 --runs 1 --workers 1"
```

Run controller test scenario (headless):

```bash
docker exec IRS_container bash -lc "cd /root/Desktop/lab_activities/lab_activity_5/evorobot && timeout 10s argos3 -c test-controller-nn.argos -z"
```

Note: for `timeout`, exit code `124` means the simulation stayed healthy until timeout. This is acceptable when no `[FATAL]` error appears.

## 7. Intensive Search (High Fitness Genome)

Use `intensive_search.py` to run an aggressive search over multiple parameter combinations.

What it does:

- Stage 1: broad parameter scan over multiple GA settings.
- Stage 2: refinement on top candidates with stronger evaluation settings.
- Automatically writes the best genome to files used by `test-controller-nn.lua`.

Run command:

```bash
docker exec IRS_container bash -lc "cd /root/Desktop/lab_activities/lab_activity_5/evorobot && python3 intensive_search.py"
```

Main outputs:

- `intensive_search_results.json`: full ranking for stage 1 and stage 2.
- `generated/intensive/intensive_best_genome.json`: best result metadata and configuration.
- `generated/intensive/intensive_best_genome.txt`: best GENOME as CSV string.
- `generated/intensive/intensive_best_genome.lua`: best GENOME in Lua table format.
- `generated/intensive/tmp/stage*_xxx_best.json`: intermediate files of stage 1/stage 2 runs.

Files updated for direct controller usage:

- `generated/ga/best_genome.txt`
- `generated/ga/best_genome.lua`
- `best_genome.lua` (tracked snapshot)

After the run, `test-controller-nn.lua` will automatically load the new best genome (no manual copy/paste needed).

## 8. Reproducibility Notes

- Use `seed` in JSON (or `--seed` in CLI) for reproducible runs.
- Keep `n_eval > 1` to reduce noise in fitness estimation.
- Compare configurations with multiple replicas and median/mean, not with a single run.

## 9. Git Tracking Policy

To keep the repository clean and understandable:

- Track source/config/documentation files:
	- `evorobot/ga.py`
	- `evorobot/intensive_search.py`
	- `evorobot/ga_config.standard.json`
	- `evorobot/results.md`
	- `evorobot/requirements_check.md`
	- `evorobot/cx_sweep_results.json`
	- `evorobot/survivor_sweep_results.json`
	- `evorobot/selection_sweep_results.json`
	- `evorobot/neval1_results.json`
	- `evorobot/neval3_mean_results.json`
	- `evorobot/neval3_min_results.json`
	- `evorobot/intensive_search_results.json`
	- `evorobot/best_genome.lua` (final snapshot of best genome used in demo/report)
- Do not track generated runtime artifacts:
	- `evorobot/generated/ga/**`
	- `evorobot/generated/intensive/**`
	- `evorobot/best_genome.txt` (legacy path, if present)
	- `evorobot/best_genomes*.json` (legacy path, if present)
	- `evorobot/best_genome_test.*`

Generated artifacts are reproducible by rerunning `ga.py` or `intensive_search.py`, so they should stay out of version control.

Note: `best_genome.lua` is intentionally tracked as a human-readable, executable snapshot of the best controller parameters used for final validation.

## 10. Experiment JSON Files (Why Keep Them)

These files are not temporary runtime artifacts: they are experimental evidence for the report.

- `cx_sweep_results.json`
	- Contains all replicas, fitness history, and summary statistics for the crossover comparison.
	- Useful to justify statements about mean/median behavior for `CX_RATE`.
- `survivor_sweep_results.json`
	- Contains full data for the replacement vs elitism comparison.
	- Useful to support conclusions on survivor operator choice.
- `selection_sweep_results.json`
	- Contains full data for roulette vs tournament selection comparison.
	- Useful to support conclusions on parent selection strategy.
- `neval1_results.json`, `neval3_mean_results.json`, `neval3_min_results.json`
	- Contain explicit experiments for `n_eval` and fitness aggregation behavior.
	- Useful to answer assignment questions on evaluation robustness.
- `intensive_search_results.json`
	- Contains stage-1 broad scan and stage-2 refinement outcomes.
	- Useful to document how the final high-fitness genome was selected.

If you need a lighter repository, these three files can be archived elsewhere after final grading; until then, keep them tracked.
