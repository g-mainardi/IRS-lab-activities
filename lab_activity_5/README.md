# Lab Activity 5: Evorobot

This folder contains the evolutionary robotics experiment for phototaxis with a neural controller.

## 1. What Is In This Activity

- `evorobot/ga.py`: genetic algorithm runner.
- `evorobot/evaluate-controller-nn.argos`: headless evaluation scenario used by `ga.py`.
- `evorobot/test-controller-nn.lua`: controller used for visual/manual testing.
- `evorobot/test-controller-nn.argos`: ARGoS scenario for testing fixed genomes.
- `evorobot/ga_config.standard.json`: standard parameter configuration.
- `evorobot/best_genome.lua`: the best genome generated during the experiments.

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

## 4. Quick Validation Commands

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
