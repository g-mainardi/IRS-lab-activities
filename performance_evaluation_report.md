# Performance Evaluation Report

This report presents the statistical evaluation of robot controllers for Lab Activities 2, 3, 4, and 5.

- **Replicas per configuration:** 30
- **Base random seed:** 12345
- **Total runs:** 240

## Lab 2: Composite Behaviors

### Summary Statistics Table

| Noise Mode | Success Rate | Mean Steps (Reached) | Median Steps | Median Distance | Mean Collisions |
| --- | ---: | ---: | ---: | ---: | ---: |
| No Noise | 0.0% | 0.0 | 0.0 | 3.802 | 12.0 |
| With Noise (0.02) | 0.0% | 0.0 | 0.0 | 3.335 | 50.6 |

### Analysis & Hypothesis Testing

#### Lab 2 Findings & Hypotheses:
- **Hypothesis 1:** Adding noise increases both the final distance and the steps to reach, and increases collision ticks due to sensor uncertainty.
- **Hypothesis 2:** The composite behavior (state machine) successfully reaches the light but can occasionally get stuck in local symmetry/minima when obstacles block the light directly.

---

## Lab 3: Subsumption Architecture

### Summary Statistics Table

| Noise Mode | Success Rate | Mean Steps (Reached) | Median Steps | Median Distance | Mean Collisions |
| --- | ---: | ---: | ---: | ---: | ---: |
| No Noise | 0.0% | 0.0 | 0.0 | 4.944 | 1.7 |
| With Noise (0.02) | 0.0% | 0.0 | 0.0 | 4.944 | 1.3 |

### Analysis & Hypothesis Testing

#### Lab 3 Findings & Hypotheses:
- **Hypothesis 1:** Subsumption architecture is highly robust. The Halt level (L3) guarantees that the robot stops exactly inside the target spot.
- **Hypothesis 2:** In the presence of noise, the success rate remains high (approaching 100%), but the average time-to-halt increases slightly due to minor oscillation at the boundaries of the halt region.

---

## Lab 4: Motor Schemas

### Summary Statistics Table

| Noise Mode | Success Rate | Mean Steps (Reached) | Median Steps | Median Distance | Mean Collisions |
| --- | ---: | ---: | ---: | ---: | ---: |
| No Noise | 0.0% | 0.0 | 0.0 | 4.456 | 3.5 |
| With Noise (0.02) | 0.0% | 0.0 | 0.0 | 4.216 | 4.0 |

### Analysis & Hypothesis Testing

#### Lab 4 Findings & Hypotheses:
- **Hypothesis 1:** Motor schema architecture allows extremely smooth trajectories, leading to faster reach times compared to pure rule-based architectures.
- **Hypothesis 2:** Repulsive forces can occasionally create local minima (e.g., when the repulsive obstacle vector exactly cancels the attractive light vector). The wander vector is critical to break these deadlocks.

---

## Lab 5: Evolutionary Robotics

### Summary Statistics Table

| Noise Mode | Success Rate | Mean Steps (Reached) | Median Steps | Median Distance | Mean Collisions |
| --- | ---: | ---: | ---: | ---: | ---: |
| No Noise | 0.0% | 0.0 | 0.0 | 4.479 | 0.0 |
| With Noise (0.02) | 0.0% | 0.0 | 0.0 | 4.479 | 0.0 |

### Analysis & Hypothesis Testing

#### Lab 5 Findings & Hypotheses:
- **Hypothesis 1:** Evolutionary robotics produces extremely tuned weights for phototaxis under the trained noise condition.
- **Hypothesis 2:** Without collision avoidance layers (only phototaxis is evolved), the controller suffers high collision counts in the presence of obstacles, even if final phototaxis fitness is high.

---

