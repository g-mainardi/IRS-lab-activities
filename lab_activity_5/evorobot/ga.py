from __future__ import annotations

import argparse
import json
import os
import random
import statistics
import sys
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, replace
from pathlib import Path


def default_workers() -> int:
    cpus = os.cpu_count() or 1
    return max(1, cpus - 1)


@dataclass(frozen=True)
class GAConfig:
    genome_length: int = 50
    pop_size: int = 20
    elite_size: int = 5
    generations: int = 10
    mutation_rate: float = 0.1
    cx_rate: float = 1.0
    mutation_intensity: float = 1.0
    n_eval: int = 3
    fitness_aggregate: str = "mean"
    selection: str = "roulette"
    tournament_size: int = 2
    survivor: str = "replacement"
    workers: int = default_workers()
    eval_workers: int = 1
    timeout_s: float = 60.0
    argos_cmd: str = "argos3"
    argos_config: str = str(Path(__file__).resolve().with_name("evaluate-controller-nn.argos"))
    cache_fitness: bool = False


def parse_float_list(raw: str) -> list[float]:
    values = []
    for item in raw.split(","):
        item = item.strip()
        if not item:
            continue
        values.append(float(item))
    if not values:
        raise ValueError("Empty list provided.")
    return values


def parse_str_list(raw: str) -> list[str]:
    values = [item.strip() for item in raw.split(",") if item.strip()]
    if not values:
        raise ValueError("Empty list provided.")
    return values


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Genetic Algorithm for evolving NN controllers in ARGoS."
    )
    parser.add_argument(
        "--config",
        type=str,
        default=None,
        help="Optional JSON config file. CLI args override config values.",
    )
    parser.add_argument("--genome-length", type=int, default=50)
    parser.add_argument("--pop-size", type=int, default=20)
    parser.add_argument("--elite-size", type=int, default=5)
    parser.add_argument("--generations", type=int, default=10)
    parser.add_argument("--mutation-rate", type=float, default=0.1)
    parser.add_argument("--cx-rate", type=float, default=1.0)
    parser.add_argument("--mutation-intensity", type=float, default=1.0)
    parser.add_argument("--n-eval", type=int, default=3)
    parser.add_argument(
        "--fitness-aggregate",
        choices=["mean", "min", "median"],
        default="mean",
        help="How to aggregate N_EVAL fitness values for one individual.",
    )
    parser.add_argument(
        "--selection",
        choices=["roulette", "tournament"],
        default="roulette",
    )
    parser.add_argument("--tournament-size", type=int, default=2)
    parser.add_argument(
        "--survivor",
        choices=["replacement", "elitism"],
        default="replacement",
    )
    parser.add_argument("--workers", type=int, default=default_workers())
    parser.add_argument("--eval-workers", type=int, default=1)
    parser.add_argument("--timeout", type=float, default=60.0)
    parser.add_argument("--argos-cmd", type=str, default="argos3")
    parser.add_argument(
        "--argos-config",
        type=str,
        default=str(Path(__file__).resolve().with_name("evaluate-controller-nn.argos")),
    )
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--runs", type=int, default=1)
    parser.add_argument(
        "--cache-fitness",
        action="store_true",
        help="Reuse previously computed fitness for identical genomes.",
    )
    parser.add_argument("--quiet", action="store_true")
    parser.add_argument(
        "--sweep-cx",
        type=str,
        default=None,
        help="Comma-separated crossover rates, e.g. 0,0.5,1",
    )
    parser.add_argument(
        "--sweep-selection",
        type=str,
        default=None,
        help="Comma-separated selections, e.g. roulette,tournament",
    )
    parser.add_argument(
        "--sweep-survivor",
        type=str,
        default=None,
        help="Comma-separated survivor operators, e.g. replacement,elitism",
    )
    parser.add_argument(
        "--json-out",
        type=str,
        default=None,
        help="Optional path to save complete run summaries in JSON format.",
    )
    parser.add_argument(
        "--best-out",
        type=str,
        default=None,
        help="Optional path to save best-genome report as JSON.",
    )
    parser.add_argument(
        "--best-txt-out",
        type=str,
        default=None,
        help="Optional path to save the overall best GENOME as CSV text.",
    )
    parser.add_argument(
        "--best-lua-out",
        type=str,
        default=None,
        help="Optional path to save the overall best GENOME in Lua format.",
    )
    return parser


def _normalize_config_data(config_data: dict, config_path: Path) -> dict:
    normalized = dict(config_data)

    for key in ("sweep_cx", "sweep_selection", "sweep_survivor"):
        value = normalized.get(key)
        if isinstance(value, list):
            normalized[key] = ",".join(str(item) for item in value)

    for key in ("argos_config", "json_out", "best_out", "best_txt_out", "best_lua_out"):
        value = normalized.get(key)
        if isinstance(value, str) and value:
            value_path = Path(value)
            if not value_path.is_absolute():
                normalized[key] = str((config_path.parent / value_path).resolve())

    return normalized


def _apply_config_defaults(parser: argparse.ArgumentParser, argv: list[str]) -> str | None:
    pre_parser = argparse.ArgumentParser(add_help=False)
    pre_parser.add_argument("--config", type=str, default=None)
    pre_args, _ = pre_parser.parse_known_args(argv)

    if pre_args.config is None:
        return None

    config_path = Path(pre_args.config).expanduser().resolve()
    if not config_path.exists():
        raise ValueError(f"Config file not found: {config_path}")

    try:
        raw = config_path.read_text(encoding="utf-8")
        loaded = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in config file: {config_path}") from exc

    if not isinstance(loaded, dict):
        raise ValueError("Config JSON root must be an object.")

    valid_keys = {action.dest for action in parser._actions if action.dest != "help"}
    valid_keys.discard("config")
    unknown_keys = sorted(set(loaded.keys()) - valid_keys)
    if unknown_keys:
        raise ValueError(f"Unknown config keys: {', '.join(unknown_keys)}")

    normalized = _normalize_config_data(loaded, config_path)
    parser.set_defaults(**normalized)
    return str(config_path)


def validate_config(cfg: GAConfig) -> None:
    if cfg.genome_length <= 0:
        raise ValueError("genome_length must be > 0")
    if cfg.pop_size <= 1:
        raise ValueError("pop_size must be > 1")
    if cfg.elite_size < 0:
        raise ValueError("elite_size must be >= 0")
    if cfg.generations <= 0:
        raise ValueError("generations must be > 0")
    if not 0 <= cfg.mutation_rate <= 1:
        raise ValueError("mutation_rate must be in [0,1]")
    if not 0 <= cfg.cx_rate <= 1:
        raise ValueError("cx_rate must be in [0,1]")
    if cfg.mutation_intensity < 0:
        raise ValueError("mutation_intensity must be >= 0")
    if cfg.n_eval <= 0:
        raise ValueError("n_eval must be > 0")
    if cfg.tournament_size <= 0:
        raise ValueError("tournament_size must be > 0")
    if cfg.workers <= 0:
        raise ValueError("workers must be > 0")
    if cfg.eval_workers <= 0:
        raise ValueError("eval_workers must be > 0")
    if cfg.timeout_s <= 0:
        raise ValueError("timeout must be > 0")
    if not Path(cfg.argos_config).exists():
        raise ValueError(f"ARGoS config not found: {cfg.argos_config}")


def create_individual(rng: random.Random, genome_length: int) -> list[float]:
    return [rng.uniform(-1, 1) for _ in range(genome_length)]


def genome_cache_key(individual: list[float], decimals: int = 8) -> tuple[float, ...]:
    return tuple(round(x, decimals) for x in individual)


def parse_fitness_from_stdout(stdout: str) -> float:
    found = None
    for line in stdout.splitlines():
        if "FITNESS:" in line:
            raw = line.split("FITNESS:", 1)[1].strip()
            found = float(raw.replace(",", "."))
    if found is None:
        raise RuntimeError("FITNESS line not found in ARGoS output.")
    return found


def evaluate_once(individual: list[float], cfg: GAConfig) -> float:
    env = os.environ.copy()
    env["GENOME"] = ",".join(f"{g:.12g}" for g in individual)
    cmd = [cfg.argos_cmd, "-c", cfg.argos_config]

    try:
        completed = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env=env,
            timeout=cfg.timeout_s,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(
            f"ARGoS timeout after {cfg.timeout_s}s. cmd={' '.join(cmd)}"
        ) from exc

    if completed.returncode != 0:
        raise RuntimeError(
            "ARGoS failed. "
            f"returncode={completed.returncode}\n"
            f"STDERR:\n{completed.stderr.strip()}"
        )

    return parse_fitness_from_stdout(completed.stdout)


def aggregate(values: list[float], mode: str) -> float:
    if mode == "mean":
        return statistics.fmean(values)
    if mode == "median":
        return statistics.median(values)
    return min(values)


def evaluate_individual(individual: list[float], cfg: GAConfig) -> float:
    if cfg.n_eval == 1:
        return evaluate_once(individual, cfg)

    if cfg.eval_workers == 1:
        values = [evaluate_once(individual, cfg) for _ in range(cfg.n_eval)]
    else:
        max_workers = min(cfg.eval_workers, cfg.n_eval)
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(evaluate_once, individual, cfg) for _ in range(cfg.n_eval)]
            values = [future.result() for future in futures]
    return aggregate(values, cfg.fitness_aggregate)


def _evaluate_individual_worker(args: tuple[list[float], GAConfig]) -> float:
    individual, cfg = args
    return evaluate_individual(individual, cfg)


def evaluate_population(
    population: list[list[float]],
    cfg: GAConfig,
    cache: dict[tuple[float, ...], float] | None = None,
) -> list[float]:
    if cache is None:
        if cfg.workers == 1:
            return [evaluate_individual(individual, cfg) for individual in population]

        with ThreadPoolExecutor(max_workers=cfg.workers) as executor:
            args = [(individual, cfg) for individual in population]
            return list(executor.map(_evaluate_individual_worker, args))

    values: list[float | None] = [None] * len(population)
    to_evaluate: dict[tuple[float, ...], list[int]] = {}
    representatives: dict[tuple[float, ...], list[float]] = {}

    for index, individual in enumerate(population):
        key = genome_cache_key(individual)
        if key in cache:
            values[index] = cache[key]
        else:
            to_evaluate.setdefault(key, []).append(index)
            representatives[key] = individual

    if to_evaluate:
        keys = list(to_evaluate.keys())
        individuals = [representatives[key] for key in keys]

        if cfg.workers == 1:
            computed = [evaluate_individual(individual, cfg) for individual in individuals]
        else:
            with ThreadPoolExecutor(max_workers=cfg.workers) as executor:
                args = [(individual, cfg) for individual in individuals]
                computed = list(executor.map(_evaluate_individual_worker, args))

        for key, fit in zip(keys, computed):
            cache[key] = fit
            for index in to_evaluate[key]:
                values[index] = fit

    return [float(v) for v in values]


def select_proportional(
    population: list[list[float]],
    fitness_values: list[float],
    rng: random.Random,
) -> list[float]:
    min_fitness = min(fitness_values)
    if min_fitness < 0:
        adjusted = [fit - min_fitness + 1e-12 for fit in fitness_values]
    else:
        adjusted = fitness_values

    total_fitness = sum(adjusted)
    if total_fitness <= 0:
        return population[rng.randrange(len(population))]

    threshold = rng.random() * total_fitness
    acc = 0.0
    for individual, fit in zip(population, adjusted):
        acc += fit
        if acc >= threshold:
            return individual
    return population[-1]


def select_tournament(
    population: list[list[float]],
    fitness_values: list[float],
    rng: random.Random,
    tournament_size: int,
) -> list[float]:
    size = min(tournament_size, len(population))
    candidates = rng.sample(range(len(population)), size)
    best_index = max(candidates, key=lambda idx: fitness_values[idx])
    return population[best_index]


def select_parent(
    population: list[list[float]],
    fitness_values: list[float],
    cfg: GAConfig,
    rng: random.Random,
) -> list[float]:
    if cfg.selection == "tournament":
        return select_tournament(
            population,
            fitness_values,
            rng,
            cfg.tournament_size,
        )
    return select_proportional(population, fitness_values, rng)


def crossover(
    parent1: list[float],
    parent2: list[float],
    cx_rate: float,
    rng: random.Random,
) -> list[float]:
    if rng.random() <= cx_rate:
        alpha = rng.random()
        return [alpha * x + (1 - alpha) * y for x, y in zip(parent1, parent2)]
    chosen = parent1 if rng.random() <= 0.5 else parent2
    return chosen[:]


def mutate(
    individual: list[float],
    mutation_rate: float,
    mutation_intensity: float,
    rng: random.Random,
) -> list[float]:
    child = individual[:]
    for i in range(len(child)):
        if rng.random() <= mutation_rate:
            child[i] += rng.gauss(0, mutation_intensity)
            child[i] = max(-1.0, min(1.0, child[i]))
    return child


def create_next_population(
    population: list[list[float]],
    fitness_values: list[float],
    cfg: GAConfig,
    rng: random.Random,
) -> list[list[float]]:
    new_population: list[list[float]] = []

    if cfg.survivor == "elitism":
        elite_count = min(cfg.elite_size, cfg.pop_size)
        if elite_count > 0:
            elite_indices = sorted(
                range(len(population)),
                key=lambda idx: fitness_values[idx],
                reverse=True,
            )[:elite_count]
            new_population.extend(population[idx][:] for idx in elite_indices)

    while len(new_population) < cfg.pop_size:
        parent1 = select_parent(population, fitness_values, cfg, rng)
        parent2 = select_parent(population, fitness_values, cfg, rng)
        child = crossover(parent1, parent2, cfg.cx_rate, rng)
        child = mutate(child, cfg.mutation_rate, cfg.mutation_intensity, rng)
        new_population.append(child)

    return new_population


def summarize_fitness_values(fitness_values: list[float]) -> dict[str, float]:
    summary = {
        "best": max(fitness_values),
        "worst": min(fitness_values),
        "mean": statistics.fmean(fitness_values),
        "median": statistics.median(fitness_values),
        "std": statistics.pstdev(fitness_values) if len(fitness_values) > 1 else 0.0,
    }
    return summary


def run_ga(cfg: GAConfig, seed: int, verbose: bool = True) -> dict:
    rng = random.Random(seed)
    population = [create_individual(rng, cfg.genome_length) for _ in range(cfg.pop_size)]
    fitness_cache: dict[tuple[float, ...], float] | None = {} if cfg.cache_fitness else None

    best_fitness = float("-inf")
    best_genome: list[float] | None = None
    best_generation = -1
    history = []

    start = time.perf_counter()
    for generation in range(cfg.generations):
        fitness_values = evaluate_population(population, cfg, cache=fitness_cache)
        summary = summarize_fitness_values(fitness_values)
        best_idx = max(range(len(population)), key=lambda idx: fitness_values[idx])

        if fitness_values[best_idx] > best_fitness:
            best_fitness = fitness_values[best_idx]
            best_genome = population[best_idx][:]
            best_generation = generation

        history.append(
            {
                "generation": generation,
                **summary,
            }
        )

        if verbose:
            print(
                f"Gen {generation:03d} | "
                f"best={summary['best']:.4f} "
                f"mean={summary['mean']:.4f} "
                f"median={summary['median']:.4f} "
                f"std={summary['std']:.4f}"
            )

        if generation < cfg.generations - 1:
            population = create_next_population(population, fitness_values, cfg, rng)

    elapsed = time.perf_counter() - start
    return {
        "seed": seed,
        "elapsed_s": elapsed,
        "best_fitness": best_fitness,
        "best_generation": best_generation,
        "best_genome": best_genome,
        "history": history,
    }


def run_replicas(cfg: GAConfig, runs: int, base_seed: int | None, verbose: bool) -> list[dict]:
    results = []
    rng = random.Random(base_seed)

    for i in range(runs):
        if base_seed is None:
            seed = rng.randint(1, 2_147_483_647)
        else:
            seed = base_seed + i

        run_verbose = verbose and runs == 1
        result = run_ga(cfg, seed, verbose=run_verbose)
        results.append(result)

        if runs > 1:
            print(
                f"Run {i + 1}/{runs} | "
                f"seed={seed} | "
                f"best={result['best_fitness']:.4f} | "
                f"time={result['elapsed_s']:.1f}s"
            )

    return results


def summarize_runs(runs: list[dict]) -> dict[str, float]:
    best_values = [run["best_fitness"] for run in runs]
    times = [run["elapsed_s"] for run in runs]
    return {
        "mean_best": statistics.fmean(best_values),
        "median_best": statistics.median(best_values),
        "std_best": statistics.pstdev(best_values) if len(best_values) > 1 else 0.0,
        "min_best": min(best_values),
        "max_best": max(best_values),
        "mean_time_s": statistics.fmean(times),
    }


def print_summary(label: str, runs: list[dict]) -> dict[str, float]:
    s = summarize_runs(runs)
    print(f"\n=== {label} ===")
    print(
        "best fitness | "
        f"mean={s['mean_best']:.4f} "
        f"median={s['median_best']:.4f} "
        f"std={s['std_best']:.4f} "
        f"min={s['min_best']:.4f} "
        f"max={s['max_best']:.4f}"
    )
    print(f"mean runtime per run: {s['mean_time_s']:.2f}s")
    return s


def build_variants(cfg: GAConfig, args: argparse.Namespace) -> list[tuple[str, GAConfig]]:
    active_sweeps = [
        args.sweep_cx is not None,
        args.sweep_selection is not None,
        args.sweep_survivor is not None,
    ]
    if sum(active_sweeps) > 1:
        raise ValueError("Use only one sweep option at a time.")

    if args.sweep_cx is not None:
        cx_values = parse_float_list(args.sweep_cx)
        variants = []
        for cx in cx_values:
            if not 0 <= cx <= 1:
                raise ValueError("All sweep cx rates must be in [0,1].")
            variants.append((f"cx_rate={cx}", replace(cfg, cx_rate=cx)))
        return variants

    if args.sweep_selection is not None:
        selection_values = parse_str_list(args.sweep_selection)
        valid = {"roulette", "tournament"}
        variants = []
        for selection in selection_values:
            if selection not in valid:
                raise ValueError(f"Invalid selection in sweep: {selection}")
            variants.append((f"selection={selection}", replace(cfg, selection=selection)))
        return variants

    if args.sweep_survivor is not None:
        survivor_values = parse_str_list(args.sweep_survivor)
        valid = {"replacement", "elitism"}
        variants = []
        for survivor in survivor_values:
            if survivor not in valid:
                raise ValueError(f"Invalid survivor in sweep: {survivor}")
            variants.append((f"survivor={survivor}", replace(cfg, survivor=survivor)))
        return variants

    return [("baseline", cfg)]


def genome_to_csv(genome: list[float]) -> str:
    return ", ".join(f"{gene:.12g}" for gene in genome)


def collect_best_report(all_results: dict[str, dict]) -> dict:
    report = {
        "best_overall": None,
        "variants": {},
    }

    best_overall = None
    for label, data in all_results.items():
        runs = data["runs"]
        best_run = max(runs, key=lambda run: run["best_fitness"])

        run_entries = []
        for run in runs:
            run_entries.append(
                {
                    "seed": run["seed"],
                    "best_fitness": run["best_fitness"],
                    "best_generation": run["best_generation"],
                    "genome": run["best_genome"],
                    "genome_csv": genome_to_csv(run["best_genome"]),
                }
            )

        best_entry = {
            "variant": label,
            "seed": best_run["seed"],
            "best_fitness": best_run["best_fitness"],
            "best_generation": best_run["best_generation"],
            "genome": best_run["best_genome"],
            "genome_csv": genome_to_csv(best_run["best_genome"]),
        }
        report["variants"][label] = {
            "best": best_entry,
            "runs": run_entries,
        }

        if best_overall is None or best_entry["best_fitness"] > best_overall["best_fitness"]:
            best_overall = best_entry

    report["best_overall"] = best_overall
    return report


def save_best_artifacts(best_report: dict, args: argparse.Namespace) -> None:
    best_overall = best_report["best_overall"]
    if best_overall is None:
        return

    if args.best_out:
        output_path = Path(args.best_out)
        output_path.write_text(json.dumps(best_report, indent=2), encoding="utf-8")
        print(f"Saved best-genome JSON report to: {output_path}")

    if args.best_txt_out:
        txt_path = Path(args.best_txt_out)
        txt_path.write_text(best_overall["genome_csv"] + "\n", encoding="utf-8")
        print(f"Saved best GENOME text to: {txt_path}")

    if args.best_lua_out:
        lua_path = Path(args.best_lua_out)
        escaped_genome = best_overall["genome_csv"].replace("\\", "\\\\").replace('"', '\\"')
        escaped_variant = best_overall["variant"].replace("\\", "\\\\").replace('"', '\\"')
        lua_content = (
            "return {\n"
            f"  GENOME = \"{escaped_genome}\",\n"
            f"  FITNESS = {best_overall['best_fitness']:.12g},\n"
            f"  SEED = {best_overall['seed']},\n"
            f"  VARIANT = \"{escaped_variant}\",\n"
            "}\n"
        )
        lua_path.write_text(lua_content, encoding="utf-8")
        print(f"Saved best GENOME Lua file to: {lua_path}")


def main() -> None:
    parser = build_parser()
    loaded_config_path = _apply_config_defaults(parser, sys.argv[1:])
    args = parser.parse_args()

    cfg = GAConfig(
        genome_length=args.genome_length,
        pop_size=args.pop_size,
        elite_size=args.elite_size,
        generations=args.generations,
        mutation_rate=args.mutation_rate,
        cx_rate=args.cx_rate,
        mutation_intensity=args.mutation_intensity,
        n_eval=args.n_eval,
        fitness_aggregate=args.fitness_aggregate,
        selection=args.selection,
        tournament_size=args.tournament_size,
        survivor=args.survivor,
        workers=args.workers,
        eval_workers=args.eval_workers,
        timeout_s=args.timeout,
        argos_cmd=args.argos_cmd,
        argos_config=args.argos_config,
        cache_fitness=args.cache_fitness,
    )
    validate_config(cfg)

    if loaded_config_path is not None:
        print(f"Loaded config from: {loaded_config_path}")

    variants = build_variants(cfg, args)
    print("Base GA configuration:")
    print(asdict(cfg))
    print(f"Runs per variant: {args.runs}")

    all_results: dict[str, dict] = {}
    summaries: dict[str, dict[str, float]] = {}

    for label, variant_cfg in variants:
        print(f"\nRunning variant: {label}")
        runs = run_replicas(
            variant_cfg,
            runs=args.runs,
            base_seed=args.seed,
            verbose=not args.quiet,
        )
        summary = print_summary(label, runs)
        summaries[label] = summary
        all_results[label] = {
            "config": asdict(variant_cfg),
            "summary": summary,
            "runs": runs,
        }

    if len(variants) > 1:
        best_label = max(summaries, key=lambda key: summaries[key]["median_best"])
        print(
            "\nBest variant by median(best_fitness) across runs: "
            f"{best_label} "
            f"(median={summaries[best_label]['median_best']:.4f})"
        )

    if args.json_out:
        output_path = Path(args.json_out)
        output_path.write_text(
            json.dumps(all_results, indent=2),
            encoding="utf-8",
        )
        print(f"\nSaved JSON results to: {output_path}")

    best_report = collect_best_report(all_results)
    print("\nBest overall genome summary:")
    print(
        f"variant={best_report['best_overall']['variant']} "
        f"seed={best_report['best_overall']['seed']} "
        f"fitness={best_report['best_overall']['best_fitness']:.4f}"
    )
    print("GENOME:")
    print(best_report["best_overall"]["genome_csv"])

    save_best_artifacts(best_report, args)


if __name__ == "__main__":
    main()