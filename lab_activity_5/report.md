# Lab Activity 5: Evolutionary Robotics

## 1. Algorithm Overview & Initial Testing (Questions 1-4)

I analyzed and modified the provided Python Genetic Algorithm (GA) to evolve the Artificial Neural Network (ANN) controller for the phototaxis task. The GA pipeline initializes a population of genomes (arrays of floats representing NN weights), evaluates them via ARGoS simulation, selects parents, and applies crossover and mutation to produce the next generation.

I implemented a Gaussian mutation operator (`mu=0, sigma=1`), capping the resulting gene values between -1 and 1. When testing random initial solutions, the robot generally exhibited erratic, undirected movements (fitness near zero). However, after a few generations, the GA successfully discovered behaviors that efficiently drove the robot toward the light, eventually producing a high-performing genome with a fitness of **0.984** (saved in `best_genome.lua`).

## 2. Experimental Comparisons

To systematically evaluate the GA components, I ran 5 replicas for each configuration across different random seeds.

### 2.1 The Role of `n_eval` (Questions 5-6)

`n_eval` determines how many times a single genome is simulated (with different starting conditions) to calculate its final fitness.

- **`n_eval = 1`:** The evaluation is fast, but the fitness score is noisy. The robot might get a lucky starting position, leading to "false positives" (overfitting to that specific start). The mean best fitness was artificially high (0.92) but fragile.
- **`n_eval = 3` (using mean):** Evaluates robustness. The mean best fitness dropped (0.77) because the genome had to perform well across multiple starting positions, heavily penalizing fragile solutions.
- **`n_eval = 3` (using min):** Aggregating by `min` instead of `mean` focuses on the *worst-case* scenario. It is a highly conservative metric that forces the GA to evolve solutions that never fail completely, though it introduces higher variance early in the evolution.

![Comparison of Evaluation Schemes](./evorobot/boxplot_neval.png)

### 2.2 Operator Comparisons

- **Crossover (`CX_RATE` ∈ {0, 0.5, 1}) (Question 7):** Comparing the metrics across runs using the authentic baseline script, a `CX_RATE` of 0.0 actually performed best (Mean: 0.90, Median: 0.86), followed by 0.5 (Mean: 0.81, Median: 0.80), and 1.0 (Mean: 0.80, Median: 0.77). For small, highly coupled ANNs, crossover can be excessively disruptive (destroying functional subnetworks), making pure mutation more effective in this specific setup.

![Crossover Rate Comparison](./evorobot/boxplot_cx_rate.png)

- **Survivor Selection (Replacement vs. Elitism) (Questions 8-9):** Replacing the entire population (`replacement`) yielded better results (Mean: 0.88, Median: 0.88) compared to keeping the top 5 individuals (`elitism`) (Mean: 0.78, Median: 0.80). In this small population setting, heavy elitism likely caused premature convergence to local optima.

![Survivor Selection Comparison](./evorobot/boxplot_survivor.png)

- **Parent Selection (Tournament vs. Roulette) (Questions 10-11):** A simple Tournament selection significantly outperformed Roulette wheel selection (Mean: 0.89 vs 0.76; Median: 0.91 vs. 0.78), likely because it maintains stronger selection pressure without being overly sensitive to fitness scaling.

![Parent Selection Comparison](./evorobot/boxplot_selection.png)

## 3. Food for Thought

- **Lessons Learnt:** Naive assumptions (e.g., "crossover and elitism always help") do not necessarily hold true for specific, highly stochastic robotics tasks. Manual parameter tuning is extremely tedious and problem-dependent.
- **Further Algorithm Improvements:** The GA could be improved by using principled, automated offline tuning algorithms like **F-Race** or **CMA-ES** to efficiently explore the parameter space.
- **Collision Avoidance Target Behavior:** To evolve collision avoidance, I would change the fitness function to penalize proximity sensor activation and reward forward translational speed (e.g., $F = v_{forward} \times (1 - max\_prox)$).
- **Phototaxis with Collision Avoidance:** I could modify the fitness function to be a weighted combination: reward approaching the light while heavily penalizing proximity to obstacles. I might also need to increase the complexity of the neural network (e.g., adding a hidden layer) to process the conflicting sensor modalities effectively.
- **Rigorous Statistical Evaluation:** As noted in the theory documents, to truly validate these comparisons, I must run more replicas (e.g., 30+) and apply non-parametric statistical tests (like the Wilcoxon/Mann-Whitney test) to confirm the observed median differences are statistically significant.
