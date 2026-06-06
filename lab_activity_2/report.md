# Lab Activity 2: Composite Behaviors Report

## 1. Solution & Hypothesis

I combined obstacle avoidance and photo-taxis using a priority-based arbitration scheme. If proximity sensors detect an obstacle, avoidance takes priority; otherwise, the robot steers towards the strongest light. Wheel velocity is constrained to a maximum of 15 cm/s.

**Hypothesis:** I expect the robot to efficiently reach the light in sparse environments. In complex setups (e.g., walls with doors), the purely reactive controller might get stuck in local minima, though I hypothesize that noise will help break symmetry.

## 2. Experimental Setup

I measured performance using three metrics over 1000-tick simulations:

- **Reach Step:** Steps needed to reach within 0.25m of the target.
- **Final Distance:** Distance from the light at the end of the simulation.
- **Collision Ticks:** Total simulation steps with proximity values $\ge 0.99$.

## 3. Observations

- **Noise Impact:** Without noise, the robot failed to reach the target, getting trapped in symmetric oscillations. With noise (0.02), it reached the light in 1013 steps, proving that noise helps break symmetry and prevents getting stuck.
- **Environments:** The robot easily navigated randomly distributed boxes. However, a wall with a thin door significantly increased the reaching time (3980 steps) and collisions, confirming my hypothesis that reactive controllers struggle with narrow passages.
- **Light Variations:** Higher and brighter lights altered sensor vectors, changing the approach trajectory but still resulting in successful target acquisition.
- **Multi-Robot:** Deploying 7 robots caused heavy interference. Only 3 reached the target because the robots near the light created a "traffic jam" that blocked the others.

## 4. Food for Thought

- **Development:** Developing and testing basic behaviors separately before combining them is far more efficient than building a composite behavior from scratch.
- **Memory:** Adding memory (e.g., state variables for sustained wall-following) would vastly improve escaping local minima compared to purely reactive behavior.
- **Alternatives:** A cooperative scheme (like Vector Addition) could blend attraction and repulsion vectors, creating smoother paths rather than jerky switching.
- **Metrics:** A single trial is insufficient. Statistical significance requires multiple runs with different random seeds to evaluate mean and variance properly.
