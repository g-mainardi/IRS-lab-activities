# Lab Activity 3: Subsumption Architecture

## 1. Competences and Stack Architecture

I defined the basic task-achieving behaviors (competences) and arranged them into the following stack, from lowest to highest priority:

- **Level 0 (Wander):** Outputs a default random forward velocity to explore.
- **Level 1 (Phototaxis):** Steers towards the strongest light source, suppressing Level 0.
- **Level 2 (Collision Avoidance):** Steers away from obstacles, suppressing lower levels when proximity exceeds a safety threshold.
- **Level 3 (Halt):** Stops the robot upon detecting the black spot under the light bulb, suppressing all lower behaviors.

## 2. Coordination Design

To implement subsumption without a centralized dispatcher, I used a **priority chain** mechanism. Since the Lua environment is sequential, the levels communicate via nested input/output arguments in the `step()` loop:

`v = L3_Halt(L2_CollisionAvoidance(L1_Phototaxis(L0_Wander({left=0, right=0}))))`

Each level takes the motor command proposed by the layer below. If triggered, it discards the input and substitutes its own command; otherwise, it passes the lower layer's command up the chain. Adding a new behavior (e.g., `L4`) requires only wrapping the existing chain with the new function.

## 3. Experimental Testing

I tested the controller using 2000-tick simulations:

- **Without Noise:** Purely reactive rules caused the robot to get stuck in symmetric situations (e.g., oscillating endlessly facing a flat wall), failing to reach the target.
- **With Noise (0.02):** Inherent noise broke these symmetries, allowing the robot to slide past obstacles and successfully reach the light spot.
- **Multi-Robot (10 robots):** Robots successfully avoided each other. However, robots that reached the black spot halted (via Level 3) and acted as static barricades, physically blocking the rest from finishing.

## 4. Performance Evaluation

To statistically estimate the controller's true performance, a single trial is insufficient due to stochastic elements (random placements, noise). A sound approach is:

1. Run the simulation $N$ times (e.g., $N \ge 30$) with different random seeds.
2. Record metrics for each run: task success, steps taken, and final distance.
3. Compute the mean and standard deviation of successful runs.
