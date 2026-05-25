from __future__ import annotations

import itertools
import json
import re
import shutil
import subprocess
import time
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
GA_SCRIPT = BASE_DIR / "ga.py"
DEFAULT_CONFIG = BASE_DIR / "ga_config.standard.json"
GENERATED_INTENSIVE_DIR = BASE_DIR / "generated" / "intensive"
GENERATED_GA_DIR = BASE_DIR / "generated" / "ga"
TMP_DIR = GENERATED_INTENSIVE_DIR / "tmp"


def to_cli_flag(key: str) -> str:
    return "--" + key.replace("_", "-")


def run_ga(overrides: dict, stage: str, idx: int, total: int) -> dict:
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    best_out = TMP_DIR / f"{stage}_{idx:03d}_best.json"

    cmd = [
        "python3",
        str(GA_SCRIPT),
        "--config",
        str(DEFAULT_CONFIG),
        "--quiet",
        "--best-out",
        str(best_out),
    ]

    for key, value in overrides.items():
        flag = to_cli_flag(key)
        if isinstance(value, bool):
            if value:
                cmd.append(flag)
            continue
        cmd.extend([flag, str(value)])

    t0 = time.perf_counter()
    completed = subprocess.run(
        cmd,
        cwd=BASE_DIR,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    elapsed = time.perf_counter() - t0

    if completed.returncode != 0:
        raise RuntimeError(
            f"GA run failed at {stage} {idx}/{total}.\n"
            f"Command: {' '.join(cmd)}\n"
            f"STDOUT:\n{completed.stdout}\n"
            f"STDERR:\n{completed.stderr}"
        )

    data = json.loads(best_out.read_text(encoding="utf-8"))
    best = data["best_overall"]
    print(
        f"[{stage} {idx:03d}/{total:03d}] "
        f"fitness={best['best_fitness']:.4f} "
        f"seed={best['seed']} "
        f"variant={best['variant']} "
        f"time={elapsed:.1f}s"
    )

    return {
        "stage": stage,
        "index": idx,
        "overrides": overrides,
        "elapsed_s": elapsed,
        "best": best,
        "best_report": data,
    }


def genome_to_csv(genome: list[float]) -> str:
    return ", ".join(f"{gene:.12g}" for gene in genome)


def parse_saved_best(lua_path: Path) -> dict | None:
    if not lua_path.exists():
        return None

    text = lua_path.read_text(encoding="utf-8")
    genome_match = re.search(r'GENOME\s*=\s*"([^"]+)"', text)
    fitness_match = re.search(r"FITNESS\s*=\s*([^,\n]+)", text)

    if not genome_match or not fitness_match:
        return None

    genome_csv = genome_match.group(1)
    genome = [float(piece.strip()) for piece in genome_csv.split(",") if piece.strip()]
    fitness = float(fitness_match.group(1).strip())

    seed_match = re.search(r"SEED\s*=\s*([^,\n]+)", text)
    variant_match = re.search(r'VARIANT\s*=\s*"([^"]*)"', text)

    seed = int(float(seed_match.group(1).strip())) if seed_match else -1
    variant = variant_match.group(1) if variant_match else "snapshot"

    return {
        "stage": "snapshot",
        "index": 0,
        "overrides": {},
        "elapsed_s": 0.0,
        "best": {
            "variant": variant,
            "seed": seed,
            "best_fitness": fitness,
            "best_generation": -1,
            "genome": genome,
            "genome_csv": genome_to_csv(genome),
        },
    }


def format_best_lua(best_entry: dict) -> str:
    genome_csv = genome_to_csv(best_entry["best"]["genome"])
    variant = str(best_entry["best"]["variant"]).replace("\\", "\\\\").replace('"', '\\"')
    return (
        "return {\n"
        f"  GENOME = \"{genome_csv}\",\n"
        f"  FITNESS = {best_entry['best']['best_fitness']:.12g},\n"
        f"  SEED = {best_entry['best']['seed']},\n"
        f"  VARIANT = \"{variant}\",\n"
        "}\n"
    )


def write_best_files(best_entry: dict, output_prefix: str = "intensive_best_genome") -> None:
    genome_csv = genome_to_csv(best_entry["best"]["genome"])
    GENERATED_INTENSIVE_DIR.mkdir(parents=True, exist_ok=True)
    GENERATED_GA_DIR.mkdir(parents=True, exist_ok=True)

    json_path = GENERATED_INTENSIVE_DIR / f"{output_prefix}.json"
    txt_path = GENERATED_INTENSIVE_DIR / f"{output_prefix}.txt"
    lua_path = GENERATED_INTENSIVE_DIR / f"{output_prefix}.lua"

    json_path.write_text(json.dumps(best_entry, indent=2), encoding="utf-8")
    txt_path.write_text(genome_csv + "\n", encoding="utf-8")

    lua_content = format_best_lua(best_entry)
    lua_path.write_text(lua_content, encoding="utf-8")

    existing_snapshot = parse_saved_best(BASE_DIR / "best_genome.lua")
    deploy_entry = best_entry
    if (
        existing_snapshot
        and existing_snapshot["best"]["best_fitness"] > best_entry["best"]["best_fitness"]
    ):
        deploy_entry = existing_snapshot
        print(
            "Preserving stronger existing best_genome.lua snapshot "
            f"({existing_snapshot['best']['best_fitness']:.4f} > {best_entry['best']['best_fitness']:.4f})"
        )

    deploy_csv = genome_to_csv(deploy_entry["best"]["genome"])
    deploy_lua = format_best_lua(deploy_entry)

    (GENERATED_GA_DIR / "best_genome.txt").write_text(deploy_csv + "\n", encoding="utf-8")
    (GENERATED_GA_DIR / "best_genome.lua").write_text(deploy_lua, encoding="utf-8")
    (BASE_DIR / "best_genome.lua").write_text(deploy_lua, encoding="utf-8")



def main() -> None:
    if not GA_SCRIPT.exists():
        raise FileNotFoundError(f"Missing GA script: {GA_SCRIPT}")
    if not DEFAULT_CONFIG.exists():
        raise FileNotFoundError(f"Missing config file: {DEFAULT_CONFIG}")

    stage1_grid = list(
        itertools.product(
            [10, 16],
            [6],
            [0.05, 0.1],
            [0.0, 0.5],
            ["roulette", "tournament"],
            ["replacement", "elitism"],
        )
    )

    stage1_results = []
    total_stage1 = len(stage1_grid)
    print(f"Starting stage 1 (broad search): {total_stage1} configurations")
    for idx, values in enumerate(stage1_grid, start=1):
        pop_size, generations, mutation_rate, cx_rate, selection, survivor = values
        overrides = {
            "pop_size": pop_size,
            "generations": generations,
            "mutation_rate": mutation_rate,
            "cx_rate": cx_rate,
            "selection": selection,
            "survivor": survivor,
            "n_eval": 2,
            "runs": 2,
            "workers": 4,
            "eval_workers": 1,
            "fitness_aggregate": "mean",
        }
        stage1_results.append(run_ga(overrides, "stage1", idx, total_stage1))

    stage1_sorted = sorted(
        stage1_results,
        key=lambda item: item["best"]["best_fitness"],
        reverse=True,
    )

    top_k = 4
    top_candidates = stage1_sorted[:top_k]
    print(f"\nStarting stage 2 (refinement): top {top_k} configurations")

    stage2_results = []
    for idx, candidate in enumerate(top_candidates, start=1):
        overrides = dict(candidate["overrides"])
        overrides["generations"] = 12
        overrides["n_eval"] = 3
        overrides["runs"] = 4
        stage2_results.append(run_ga(overrides, "stage2", idx, top_k))

    stage2_sorted = sorted(
        stage2_results,
        key=lambda item: item["best"]["best_fitness"],
        reverse=True,
    )
    best_global = max(
        stage1_sorted + stage2_sorted,
        key=lambda item: item["best"]["best_fitness"],
    )

    summary = {
        "stage1": {
            "total_configurations": total_stage1,
            "results": stage1_sorted,
        },
        "stage2": {
            "total_configurations": len(stage2_results),
            "results": stage2_sorted,
        },
        "best_global": best_global,
    }

    (BASE_DIR / "intensive_search_results.json").write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8",
    )

    write_best_files(best_global)

    print("\nIntensive search completed.")
    print(
        f"Best fitness: {best_global['best']['best_fitness']:.4f} "
        f"(seed={best_global['best']['seed']}, variant={best_global['best']['variant']})"
    )
    print("Updated files for direct test-controller use:")
    print("- best_genome.lua")
    print("- generated/ga/best_genome.txt")
    print("- generated/ga/best_genome.lua")
    print("Detailed outputs:")
    print("- intensive_search_results.json")
    print("- generated/intensive/intensive_best_genome.json")
    print("- generated/intensive/intensive_best_genome.lua")
    print("- generated/intensive/intensive_best_genome.txt")
    print("- generated/intensive/tmp/stage*_xxx_best.json")


if __name__ == "__main__":
    main()
