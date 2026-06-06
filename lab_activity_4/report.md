# Lab Activity 4: Motor Schemas Architecture

## 1. Behaviors and Potential Fields

I implemented the controller using a **Motor Schemas** architecture. The final behavior is the continuous result of summing three independent potential fields (schemas):

1. **Phototaxis (Attractive Field):** Computes a vector pointing towards the perceived light source. Its magnitude is proportional to the light sensor reading, generating a force that pulls the robot toward the target.
2. **Obstacle Avoidance (Repulsive Field):** Computes a vector pointing directly away from nearby obstacles. Its magnitude is proportional to the square of the proximity sensor reading, creating a strong repulsive force that grows rapidly as the robot nears an object.
3. **Wander (Uniform Random Field):** Generates a weak, randomly directed exploratory vector that changes periodically. It acts as a continuous symmetry breaker to prevent deadlocks.

The individual vectors are summed using polar coordinates, and the resultant vector is mathematically translated into differential wheel velocities.

## 2. Experimental Testing & Observations

- **Navigation:** The continuous nature of vector summation produces smoother, sweeping trajectories around obstacles compared to the jerky movements of strict IF-THEN subsumption rules.
- **Multi-Robot Scenario (10 robots):** The repulsive fields dynamically push the robots away from one another during transit. However, near the goal, robots that have already stopped exert strong repulsive forces on incoming robots, creating a chaotic "bouncing" or "orbiting" effect where latecomers struggle to settle on the target.
- **Stopping Challenge:** The assignment asks if it is possible to stop on the black spot using a *pure* Motor Schema approach. In pure MS, a robot only halts if the resultant vector sum is exactly zero. Because the attractive and repulsive fields rarely cancel each other out perfectly over a specific physical spot without severe oscillations, achieving a guaranteed halt using pure vector summation is extremely difficult. Consequently, my controller uses a procedural override (`if is_on_black_spot() then v=0`) to ensure a definitive stop.

## 3. Performance & Statistical Estimation

Performance is evaluated by logging the "Reach Step" (the simulation tick when the target is acquired). Because the environment and robot behaviors are stochastic (influenced by noise and random spawn points), a sound statistical estimation requires:

1. Running multiple independent trials with different random seeds.
2. Calculating the mean and standard deviation of the Reach Steps.
3. Using statistical hypothesis testing (e.g., Student's t-test or the Mann-Whitney U test) to rigorously verify if performance differences between various weight tunings or architectures are statistically significant.

## 4. Food for Thought

- **Advantages & Disadvantages of MS:**
  - *Advantages:* Highly modular, easy to extend, and generates smooth, continuous motion since multiple behaviors contribute simultaneously.
  - *Disadvantages:* Highly susceptible to local minima (where opposing forces cancel out to zero), and finding the correct balance of gains (weights) for the various fields is notoriously tedious.
- **Getting Stuck:** Yes, the robot can get trapped in local minima—particularly in U-shaped concave obstacles or when an obstacle lies directly on the vector path to the light. The random `schema_wander()` vector is specifically designed to inject enough noise to bump the robot out of these zero-force equilibrium points.
- **Subsumption vs. Motor Schemas:**
  - *Implementation Ease:* Subsumption is often easier to implement initially because discrete rules map well to human logic. MS requires vector math and difficult parameter tuning.
  - *Performance Assessment:* Subsumption is easier to debug and trace. MS requires extensive statistical tuning to validate.
  - *Extendibility:* MS is superior for composition; adding a new behavior simply means adding its vector to the final sum. Subsumption requires carefully inserting the new rule into the rigid priority chain.
  - *Hybrid Architecture:* Yes, a hybrid approach is very powerful. A common paradigm uses Subsumption or finite state machines for high-level discrete decision making (e.g., switching between "Explore Mode" and "Docking Mode") and Motor Schemas for the low-level, continuous navigation within those states.
