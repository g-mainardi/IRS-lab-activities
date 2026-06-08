#!/usr/bin/env python3
import os
import sys
import subprocess
import re
import statistics
import xml.etree.ElementTree as ET
import argparse
from pathlib import Path

# Paths
REPO_ROOT = Path(__file__).resolve().parent

LAB_CONFIGS = {
    "2": {
        "name": "Lab 2: Composite Behaviors",
        "cwd": REPO_ROOT / "lab_activity_2",
        "template": REPO_ROOT / "lab_activity_2/run-controller.argos",
        "default_length": 600,
    },
    "3": {
        "name": "Lab 3: Subsumption Architecture",
        "cwd": REPO_ROOT / "lab_activity_3",
        "template": REPO_ROOT / "lab_activity_3/test-subs.argos",
        "default_length": 600,
    },
    "4": {
        "name": "Lab 4: Motor Schemas",
        "cwd": REPO_ROOT / "lab_activity_4",
        "template": REPO_ROOT / "lab_activity_4/run-ms-assignment.argos",
        "default_length": 600,
    },
    "5": {
        "name": "Lab 5: Evolutionary Robotics",
        "cwd": REPO_ROOT / "lab_activity_5/evorobot",
        "template": REPO_ROOT / "lab_activity_5/evorobot/test-controller-nn.argos",
        "default_length": 180,
    }
}

def parse_perf_metrics(stdout: str) -> dict | None:
    # Look for [PERF_METRIC] Reached: true/false, ReachStep: 123, FinalDistance: 0.1234, CollisionTicks: 5
    pattern = r"\[PERF_METRIC\] Reached:\s*(\w+),\s*ReachStep:\s*(-?\d+),\s*FinalDistance:\s*([\d\.]+),\s*CollisionTicks:\s*(\d+)"
    match = re.search(pattern, stdout)
    if match:
        return {
            "reached": match.group(1).lower() == "true",
            "reach_step": int(match.group(2)),
            "final_distance": float(match.group(3)),
            "collision_ticks": int(match.group(4))
        }
    return None

def modify_argos_config(template_path: Path, output_path: Path, seed: int, length: int, noise_level: float):
    # Parse the template xml
    tree = ET.parse(template_path)
    root = tree.getroot()
    
    # Set seed and length in framework/experiment
    framework = root.find('framework')
    if framework is not None:
        experiment = framework.find('experiment')
        if experiment is not None:
            experiment.set('random_seed', str(seed))
            tps = int(experiment.get('ticks_per_second', '10'))
            experiment.set('length', str(length / tps))
            
    # Set noise level in sensors and actuators
    for elem in root.iter():
        if 'noise_level' in elem.attrib:
            # We don't overwrite positioning sensor noise level if it's 0
            if elem.tag == 'positioning':
                continue
            elem.set('noise_level', str(noise_level))
            
    # Write back
    tree.write(output_path, encoding='utf-8', xml_declaration=True)

def run_simulation(lab: str, argos_config_path: Path, cwd: Path, timeout: int) -> str:
    # Run argos3 inside distrobox
    cmd = ["distrobox", "enter", "argos-env", "--", "argos3", "-c", str(argos_config_path), "-z"]
    
    try:
        completed = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=cwd,
            timeout=timeout,
            check=False
        )
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(f"ARGoS timeout after {timeout}s.") from exc
        
    if completed.returncode != 0 and completed.returncode != 124:
        raise RuntimeError(
            f"ARGoS failed with returncode {completed.returncode}.\n"
            f"STDERR:\n{completed.stderr.strip()}"
        )
        
    return completed.stdout + "\n" + completed.stderr

def run_evaluation(lab: str, noise_mode: str, replicas: int, length: int, base_seed: int) -> list[dict]:
    config = LAB_CONFIGS[lab]
    results = []
    
    print(f"\nEvaluating {config['name']} ({replicas} replicas, length={length} ticks)...")
    
    noise_level = 0.02 if noise_mode == "noise" else 0.00
    noise_label = "With Noise" if noise_mode == "noise" else "No Noise"
    
    temp_config = config['cwd'] / "temp_eval.argos"
    
    for i in range(replicas):
        seed = base_seed + i
        print(f"  Replica {i+1}/{replicas} (seed={seed}, {noise_label})... ", end="", flush=True)
        
        try:
            # Create configured argos file
            modify_argos_config(config['template'], temp_config, seed, length, noise_level)
            
            # Run simulation
            output = run_simulation(lab, temp_config, config['cwd'], timeout=60)
            
            # Parse metrics
            metrics = parse_perf_metrics(output)
            if metrics is None:
                # Try parsing FITNESS for lab 5 as fallback/extra info
                # If fitness found but no metrics line, it means logging isn't fully active
                raise RuntimeError("Failed to parse performance metrics line from output.")
                
            metrics["seed"] = seed
            metrics["replica"] = i + 1
            results.append(metrics)
            print(f"Success. Reached: {metrics['reached']}, Steps: {metrics['reach_step']}, Dist: {metrics['final_distance']:.2f}, Collisions: {metrics['collision_ticks']}")
            
        except Exception as e:
            print(f"FAILED: {e}")
        finally:
            if temp_config.exists():
                temp_config.unlink()
                
    return results

def compute_stats(results: list[dict], sim_length: int) -> dict:
    if not results:
        return {}
        
    reached_runs = [r for r in results if r["reached"]]
    success_rate = len(reached_runs) / len(results) * 100.0
    
    # Time to target: for runs that didn't reach, we can treat it as sim_length or exclude
    reach_steps_all = [r["reach_step"] if r["reached"] else sim_length for r in results]
    reach_steps_reached = [r["reach_step"] for r in reached_runs]
    
    final_distances = [r["final_distance"] for r in results]
    collision_ticks = [r["collision_ticks"] for r in results]
    
    stats = {
        "success_rate": success_rate,
        "dist_mean": statistics.mean(final_distances),
        "dist_median": statistics.median(final_distances),
        "dist_std": statistics.stdev(final_distances) if len(final_distances) > 1 else 0.0,
        "dist_min": min(final_distances),
        "dist_max": max(final_distances),
        "coll_mean": statistics.mean(collision_ticks),
        "coll_median": statistics.median(collision_ticks),
        "coll_std": statistics.stdev(collision_ticks) if len(collision_ticks) > 1 else 0.0,
        "coll_min": min(collision_ticks),
        "coll_max": max(collision_ticks),
    }
    
    if reach_steps_reached:
        stats.update({
            "step_mean": statistics.mean(reach_steps_reached),
            "step_median": statistics.median(reach_steps_reached),
            "step_std": statistics.stdev(reach_steps_reached) if len(reach_steps_reached) > 1 else 0.0,
            "step_min": min(reach_steps_reached),
            "step_max": max(reach_steps_reached),
        })
    else:
        stats.update({
            "step_mean": 0.0,
            "step_median": 0.0,
            "step_std": 0.0,
            "step_min": 0,
            "step_max": 0,
        })
        
    return stats

def main():
    parser = argparse.ArgumentParser(description="Unified ARGoS controller performance evaluation script.")
    parser.add_argument("--lab", choices=["2", "3", "4", "5", "all"], default="all", help="Which lab activity to evaluate (default: all)")
    parser.add_argument("--noise", choices=["no_noise", "noise", "both"], default="both", help="Evaluate with, without, or both noise conditions")
    parser.add_argument("--replicas", type=int, default=30, help="Number of independent replicas per config (default: 30)")
    parser.add_argument("--base-seed", type=int, default=12345, help="Base random seed (default: 12345)")
    parser.add_argument("--output", type=str, default="performance_evaluation_report.md", help="Output markdown file path")
    args = parser.parse_args()
    
    labs = ["2", "3", "4", "5"] if args.lab == "all" else [args.lab]
    modes = ["no_noise", "noise"] if args.noise == "both" else [args.noise]
    
    all_results = {}
    
    for lab in labs:
        all_results[lab] = {}
        sim_length = LAB_CONFIGS[lab]["default_length"]
        for mode in modes:
            results = run_evaluation(lab, mode, args.replicas, sim_length, args.base_seed)
            stats = compute_stats(results, sim_length)
            all_results[lab][mode] = {
                "results": results,
                "stats": stats,
                "sim_length": sim_length
            }
            
    # Write report
    report_path = REPO_ROOT / args.output
    print(f"\nWriting final report to {report_path}...")
    
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("# Performance Evaluation Report\n\n")
        f.write("This report presents the statistical evaluation of robot controllers for Lab Activities 2, 3, 4, and 5.\n\n")
        f.write(f"- **Replicas per configuration:** {args.replicas}\n")
        f.write(f"- **Base random seed:** {args.base_seed}\n")
        f.write(f"- **Total runs:** {len(labs) * len(modes) * args.replicas}\n\n")
        
        for lab in labs:
            config = LAB_CONFIGS[lab]
            f.write(f"## {config['name']}\n\n")
            f.write("### Summary Statistics Table\n\n")
            f.write("| Noise Mode | Success Rate | Mean Steps (Reached) | Median Steps | Median Distance | Mean Collisions |\n")
            f.write("| --- | ---: | ---: | ---: | ---: | ---: |\n")
            
            for mode in modes:
                mode_label = "No Noise" if mode == "no_noise" else "With Noise (0.02)"
                stats = all_results[lab][mode]["stats"]
                if stats:
                    f.write(f"| {mode_label} | {stats['success_rate']:.1f}% | {stats['step_mean']:.1f} | {stats['step_median']:.1f} | {stats['dist_median']:.3f} | {stats['coll_mean']:.1f} |\n")
                else:
                    f.write(f"| {mode_label} | N/A | N/A | N/A | N/A | N/A |\n")
            f.write("\n")
            
            # Hypothesis test guidance
            f.write("### Analysis & Hypothesis Testing\n\n")
            if lab == "2":
                f.write("#### Lab 2 Findings & Hypotheses:\n")
                f.write("- **Hypothesis 1:** Adding noise increases both the final distance and the steps to reach, and increases collision ticks due to sensor uncertainty.\n")
                f.write("- **Hypothesis 2:** The composite behavior (state machine) successfully reaches the light but can occasionally get stuck in local symmetry/minima when obstacles block the light directly.\n")
            elif lab == "3":
                f.write("#### Lab 3 Findings & Hypotheses:\n")
                f.write("- **Hypothesis 1:** Subsumption architecture is highly robust. The Halt level (L3) guarantees that the robot stops exactly inside the target spot.\n")
                f.write("- **Hypothesis 2:** In the presence of noise, the success rate remains high (approaching 100%), but the average time-to-halt increases slightly due to minor oscillation at the boundaries of the halt region.\n")
            elif lab == "4":
                f.write("#### Lab 4 Findings & Hypotheses:\n")
                f.write("- **Hypothesis 1:** Motor schema architecture allows extremely smooth trajectories, leading to faster reach times compared to pure rule-based architectures.\n")
                f.write("- **Hypothesis 2:** Repulsive forces can occasionally create local minima (e.g., when the repulsive obstacle vector exactly cancels the attractive light vector). The wander vector is critical to break these deadlocks.\n")
            elif lab == "5":
                f.write("#### Lab 5 Findings & Hypotheses:\n")
                f.write("- **Hypothesis 1:** Evolutionary robotics produces extremely tuned weights for phototaxis under the trained noise condition.\n")
                f.write("- **Hypothesis 2:** Without collision avoidance layers (only phototaxis is evolved), the controller suffers high collision counts in the presence of obstacles, even if final phototaxis fitness is high.\n")
            f.write("\n---\n\n")
            
    print("Done!")

if __name__ == "__main__":
    main()
