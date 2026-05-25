# experimental_evaluation

control software for robots: practical guidelines

Andrea Roli
andrea.roli@unibo.it

DISI - Dept. of Computer Science and Engineering
Campus of Cesena
Alma Mater Studiorum Università di Bologna

Intelligent robotic systems

Experimental analysis

## Context

- Robot’s behaviour emerges from the interaction of three components: the control software, the physical structure of the robot and the environment
- Even in the extreme case of static environments and deterministic conditions, robot’s behaviour cannot be fully predicted (e.g. the initial condition might impact the final result)
- The evaluation of a control software must be statistically assessed—as for any experiment in science

## Ingredients

- Some control software instances: P1 , P2 , . . . , Pn 
- An evaluation function F that implements a merit factor for the behaviour. Depending on the case, F is either maximised or minimised
- Description of the environment (in particular, is it known in advance? If not, what characteristics are known?)
- Description of the initial condition of the robot (in particular, does it always start in the same position and orientation?)

## Observation

The experimental evaluation of a robot’s control software is analogous to the validation phase in a machine learning context: unless both initial conditions and environment are always exactly the same, the validation phase is carried out considering a different set wrt that of the training phase

## Example

- Setting:
  - Task: phototaxis with collision avoidance
  - Environment: static, but unknown, and noisy. We only know in advance type and number of obstacles, but not their position
  - Robot initial placement and orientation: unknown
  - F : distance from the light after T seconds. (Remark: the choice of the merit factor should quantitatively capture the criteria we think are important for evaluating the behaviour. In this case, we assume that T seconds is the time we allow in our real-world application.)

## A practical approach

- Environment and robot placement: according to all the pieces of information we have, we devise a model for instantiating the objects. This way we can generate as much instances of the environment as we want, i.e. samples from a given distribution
- We run m independent experiments and collect the relevant information. In this case, only the value of the evaluation function
- In general, we have to state in advance the subject of our investigation, i.e. what is our scientific hypothesis. If we want to assess which is the best control software we have to be clear in what exactly our final goal is: best performance on average? Minimal guaranteed quality? Best achievable result?

## Data comparison

- In our example:
  - Five control software instances: P1 , P2 , . . . , P5 
  - 100 independent replicas for each → 100 evaluations each

Observation: For the sake of simplicity, let’s suppose that we generate a random setting for each run of the single control programs; this inevitably introduces variance in the results because the different control programs are evaluated across different conditions. However, if the number of runs is sufficiently high, the procedure returns robust results

## A simple comparison

- Let’s suppose that the average distance is: 0.79, 0.76, 0.26, 0.42, 2.92 for P1 , . . . , P5 , respectively
- Just by looking at the average values, can we assert with certainty that P3 is the best? And that P5 is the worst? Without analysing the date and make statistical tests, we cannot

To assess the significance of a difference we must apply a statistical test

## Scientific method

- In any experimental science, we perform experiments designed to test our hypothesis
- The experiment is run, and data describing the relevant aspects of the experiments are logged and subsequently analysed
- One typically wants to answer some of these questions: Is there a statistically significant correlation between input and output variables? Is there a statistically significant difference between the experimental results obtained and some “baseline” (either another method to achieve the same task, or a well-established mechanism that is well understood)?
  - Alternatively: could the experimental results be explained by random events? Are they a fluke?

## Steps of experimental analysis

1 Define the objectives of the analysis and formulate the hypotheses of the investigation 2 Define the experimental setting 3 Analyse the results (with statistics and plots) 4 Statistically assess the hypotheses

## Statistical significance

Null hypothesis: the hypothesis that the observed outcome of an experiment is due to chance alone, and not due to a systematic cause

Statistically significant is a precisely defined technical expression, meaning that the outcome of an experiment differs from the null hypothesis by more than what could be attributed to random fluctuations

## Statistical tests

Statistical tests involve:

1 determining what kind of data are to be analysed; 2 determining what kind of questions are being asked; 3 selecting an appropriate test; 4 performing the analysis

- Several kinds, depending on the type and properties of data collected
- If we know the distribution of data (e.g. data are normally distributed) then a parametric test (e.g. t-test) can be applied
- Otherwise, non-parametric tests should be applied (e.g. Wilcoxon test)

Parametric tests can be applied to data with a known distribution. Typical case: Normal. Non-parametric tests can be applied to any set of data. More robust but less powerful than parametric tests

Distribution of results: Histograms

## Medians

“If the values of the sample are sorted into a nondecreasing order, the median is the value that splits the distribution in half. If the number of values is even, the sample has two middle values, and the median can be found by interpolating between them or by selecting one of them arbitrarily” (from: Cohen, Empirical methods for AI, The MIT Press)

median(P1 ) = 0.118 median(P2 ) = 0.118 median(P3 ) = 0.023 median(P4 ) = 0.023 median(P5 ) = 2.994

## Quartiles

Quantiles that partition the values of the distribution into four parts (approx equal)
- 1st: the value x of the distribution such that the 25% of values is ≤ x
- 2nd: the median
- 3rd: value x such that the 75% of the values are ≤ x

Boxplots Boxplots provide a graphical view of the important parameters of the distributions

Central segment: median Edges: 1st and 3rd quartiles Whiskers: computed as function of 1st and 3rd quartile, mark the limits of outlier values in the distribution Circles: outliers

Note that in empirical computer science an outlier is usually not produced by noise, a mistake in running a replica or a fluctuation in the experimental equipment. Therefore, it should attract our attention instead of being discarded

## Boxplots of the results

5 ●
- ●

- ● ●
●
- ●
  - ●
- ●
- ●
4
- ● ●
●
- ● ●
- ● ●
● ● ● ● ●
- ●
- ●
3

● ● ●
- ● ●

● ● ● 2

●
- ●
- ●
● ● ● ● 1

●
- ● ● ● ●
  - ●

- ●
0

P1 P2 P3 P4 P5

## Non-parametric tests

Usually, results from robots’ dynamics are not normally distributed or samples are so few that it is not possible to apply a parametric test, therefore we often resort to non-parametric tests

A very frequent choice is to apply the Wilcoxon test (aka Mann-Whitney test)

## Wilcoxon test

The null hypothesis of this test is that the median of the two distributions is the same, the alternative hypothesis that it is not. This is usually what we wish—maybe because we have designed a new controller that we expect to work better than the others—but we must avoid projecting our wishes to the interpretation of the data, and we should ask the same integrity to scientists presenting their own results. The most important value returned by the test is the p-value, on the basis of which we can reject the null hypothesis (i.e. stating that the results are not just a lucky sample, but the distributions are different)

## p-value

- The p-value is a measure of how likely the sample results are, assuming the null hypothesis is true
- The smaller the p-value, the less likely the sample results under the null hypothesis
- Usually, the sound approach is to set a parameter α: if p-value < α, then the null hypothesis can be rejected; otherwise, the null hypothesis cannot be rejected—typically, α = 0.05 or 0.01

## Remarks

The fact that the null hypothesis cannot be rejected does not imply that the two distributions are equal, but just that we have no evidence to state that they differ

The p-value is used to assess the significance of the difference observed (compared to α), but it does not provide an estimation of the strength of the difference. In other words, the medians of two distributions can differ significantly but their numerical difference might be rather small

Statistical test (1/2)

Let’s choose α = 0.01

wilcox.test(res P1 ,res P2 ) returns p-value = 0.661 → we cannot reject the null hypothesis, i.e. we have not sufficient data to claim that P1 and P2 produce different behaviours

We apply the test to each pair of control programs and obtain a triangular matrix of results

Statistical test (2/2)

## p-values returned by the Wilcoxon test

P2 P3 P4 P5 P1 0.661 < 10−15 < 10−15 < 10−15 P2 – < 10−15 < 10−15 < 10−15 P3 – – 0.04 < 10−15 P4 – – – < 10−15 (p-values < α highlighted in red)

For the cases in which p-value < α we can reject the null hypothesis

We obtain the following ranking: {P3 , P4 } ≺ {P1 , P2 } ≺ P5

- The final ranking refers to the choice of the statistical parameter (median), the statistical test (Wilcoxon) and α (0.01)
- P5 seems to be the worst (and it must be... as it’s just a random walk!)
- The relation between P1 and P2 seems quite clear (in fact, they are the same subsumption controller implemented just with different BTs)
- The relation between P3 and P4 is maybe less clear (two different versions of motor schema controller: the former equipped with a tangential field), but there are no elements suggesting that they might differ significantly

Parameter tuning

## Parameter tuning

- Typical of most fields of AI
- Often still addressed via manual trial and error (mostly ineffective!)
- Automatic techniques exist and are undoubtedly effective
- A principled and theoretically grounded approach is provided by M. Birattari (see refs. at the end of these slides)

F-race (1/3)

- F-Race is a method for offline configuration of parameterised algorithms
- In the training phase of offline tuning, a parameter configuration is to be determined in a limited amount of time that optimizes some measure of algorithm performance
- The final algorithm configuration is then deployed in a production phase where the algorithm is used to solve previously unseen instances

F-race (2/3)

- A crucial aspect of this algorithm configuration problem is that it is a problem of generalisation, as occurs in other fields such as machine learning
- Based on a given set of training instances, the goal is to find high-performing algorithm configurations that perform well on (a potentially infinite set of) unseen instances that are not available when assigning values to the parameters of the algorithm

F-race (3/3) Main idea: given all the instances of the algorithm θ1 , θ2 , . . . , θm ∈ Θ (i.e. parameter configurations) run them iteratively on new sampled problem instances i and progressively discard the configurations that are statistically significantly worse; this way we don’t waste computational time to test bad configurations

Dashed area: all configurations tested. Green area: only better performing con- figurations are still tested

R code: https://cran.r-project.org/package=irace

Covariance Matrix Adaptation Evolution Strategy
- The parameters are considered as variables of an optimisation problem whose objective function is the performance of the resulting control program;
- the variables are iteratively sampled according to a distribution that is adapted on the basis of the most promising previous samples

- http://cma.gforge.inria.fr/
- https://en.wikipedia.org/wiki/CMA-ES

## Suggested bibliography

- U. Nehmzow, Robot Behaviour: Design, Description, Analysis and Modelling, Springer, 2009
- M. Birattari, Tuning Metaheuristics: A machine learning perspective, Springer, 2009
- M. Birattari, T. Stützle, L. Paquete, and K. Varrentrapp, A Racing Algorithm for Configuring Metaheuristics. In W. B. Langdon et al. (Eds.) GECCO 2002: Proceedings of the Genetic and Evolutionary Computation Conference, pp. 11-18. Morgan Kaufmann, San Francisco, CA, USA, 2002
- T. Bartz-Beielstein, M. Chiarandini, L. Paquete, M. Preuss, editors. Experimental methods for the analysis of optimization algorithms. Springer, Berlin, 2010
- See also works by Holger Hoos, Leiden University
