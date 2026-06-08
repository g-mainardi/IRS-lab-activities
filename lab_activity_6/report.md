# Lab Activity 6: Aggregation in Swarm Robotics

## 1. Probabilistic Aggregation Model

For the first exercise, I completed the implementation of a decentralized probabilistic aggregation model inspired by social insects. The controller functions as a two-state machine (`WANDERING` and `STOPPED`).

The transitions are governed by probabilities that dynamically scale based on the number of nearby stopped neighbors ($N$), detected using the range-and-bearing (RAB) communication system:

* **Stopping Probability:** $P_s = \min(P_{smax}, S + \alpha N)$
* **Walking Probability:** $P_w = \max(P_{wmin}, W - \beta N)$

The presence of stopped neighbors creates a **positive feedback** loop (increasing the probability of other robots stopping nearby). Simultaneously, robots on the edge of the cluster sense fewer neighbors than those in the center, increasing their chance to wander off, which introduces a necessary **negative feedback** to keep the cluster dynamic and avoid permanent deadlocks.

## 2. Aggregation on Black Spots

To solve Exercise 2 and bias the aggregation toward a specific environmental feature, I augmented the probability rules to include $D_s$ and $D_w$:

* $P_s = \min(P_{smax}, S + \alpha N + D_s)$
* $P_w = \max(P_{wmin}, W - \beta N - D_w)$

Using the `motor_ground` sensors, if a robot detects it is over a black spot, $D_s$ increases its stopping probability significantly, and $D_w$ strictly reduces its probability of leaving. I found that the ground sensor detection condition needed to be lenient (triggering if *any* of the 4 sensors detects the spot, rather than requiring all 4) so the robot is not "blind" to the spot. Furthermore, the spot modifiers needed to be strong enough ($D_s = 0.50$, $D_w = 0.10$) to effectively overpower the high base spontaneous walking probability ($W = 0.1$). With these adjustments, clusters overwhelmingly form directly over the environmental feature. I created `test-aggregation_one_spot.argos` to validate this configuration.

## 3. Collective Decision Making (Two Spots)

For Exercise 3, I evaluated the modified controller in an arena with two identical black areas (`test-aggregation_two_spots.argos`).

Initially, sub-clusters form independently on both spots due to the localized positive feedback. However, because the system is stochastic, one cluster inevitably experiences a slight fluctuation, losing robots slightly faster than the other. Once a cluster's size dips below a critical mass, the positive feedback weakens, causing it to dissolve. Those wandering robots eventually encounter the larger, more stable cluster and join it. This exhibits classic **symmetry-breaking** in a dynamical system, leading the swarm to a consensus where the vast majority of robots aggregate on a single spot.

## 4. Food for Thought

* **Parameter Robustness:** The behavior is extremely sensitive to parameter variations. Slight adjustments to $S$ or $\alpha$ can shift the swarm from never aggregating to instantly freezing in place.
* **Collective Choice (Pros/Cons):** Collective choice is highly robust to individual failures and doesn't require global knowledge. However, convergence is often slow, non-deterministic, and sub-optimal clusters can sometimes become "stubbornly" stable.
* **Biasing Aggregation:** As demonstrated, modifying the intrinsic state-transition probabilities based on local sensory cues (like detecting the black floor) effectively shifts the equilibrium point, biasing the macroscopic aggregate to the desired area.
* **Distributed vs. Centralised Solutions:**
  * *Distributed Pros:* Massive scalability, fault tolerance (no single point of failure), and simple individual robot hardware.
  * *Distributed Cons:* Global behavior is difficult to design predictively (it relies on emergent properties), debugging is challenging, and absolute guarantees of task completion are hard to prove mathematically.
