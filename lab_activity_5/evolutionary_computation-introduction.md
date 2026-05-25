# evolutionary_computation-introduction

An introduction

Andrea Roli
andrea.roli@unibo.it

DISI - Dept. of Computer Science and Engineering
Campus of Cesena
Alma Mater Studiorum Università di Bologna

Intelligent robotic systems

## Prologue

Problem one
- An artificial cell is composed of 3000 artificial genes, which can be either active or inactive (1/0)
- The behaviour of the cell is the result of non-linear relations among the genes
- Goal: find a gene setting that enables the cell to perform a given function (e.g. moving towards areas with high concentration of oxigen)
- The only feedback you have is the result of a cell simulation, that can be measured by means of an evaluation function
- You can try as much configurations as you want, but there is no time enough to try all configurations and simulations are costly

## Problem two

- An artificial creature is composed of sticks connected by motorised junctions. Motors are controlled by networks of artificial neurons
- Goal: find a morphology of the creature and a neurons configuration such that it is able to move on
- The only feedback you have is the result of behaviour simulation, that can be measured by means of an evaluation function
- You can try as much configurations as you want, but the set of configurations is huge (if not infinite) and simulations are costly

## Problem three

- You have a huge set of data of which you have to find a fitting
- No model is available. You just know that any elementary function can be involved in the model and the combination can be arbitrarily complex
- Goal: find a function that fits the data
- The only feedback you have is the error evaluation of your candidate fitting
- You can try as much fitting functions as you want, but the set of possible functions is infinite

## Summarising

- The problems involve a huge—if not uncountable—set of possible configurations
- The relations among solution components or decision variables are non-linear
- The performance (quality) of the system is not a well-defined mathematical function. Hence, there are no heuristics for estimating the impact of a change in the value of a decision variable on the quality of the system
- A solution process should not only explore the search space, but at the same time it should also learn what are good partial configurations, so as to reduce the number of tested configurations

Designer bias Designers frequently add extra constraints so as to reduce the search space

More importantly, they are often biased by implicit assumptions and requirements

## Example:

Design the curvature of the pipe such that it minimizes the turbulence. The first designer choice would be a quarter circle, which is not optimal

(From Pfeifer & Bongard, How the body shapes the way we think, The MIT Press, 2007)

Evolution provides useful metaphors to tackle these problems

## Main applications

- System design
- Neural network training (currently named Neuroevolution)
- Signal processing
- Optimization
- Robotics
- Time series analysis and forecasting
- Artificial Life
- Games

## Inspiring principle

Evolutionary Computation draws inspiration from biological evolution

- Three observations:
  - Adaptation: organisms are suited to their habitats
  - Inheritance: offspring resemble their parents
  - Natural selection: new, adapted types of organisms emerge and those that fail to change adequately are subject to extinction

## Key concepts

- The fittest individuals have a high chance of having a numerous offspring
- Children are similar, but not equal, to their parents
- The traits characterizing the fittest individuals spread across the population, generation by generation
- Selection acts on the individuals as they appear and behave, but it indirectly acts on their heritable traits

## Remark

Evolutionary computation techniques are not meant to model or simulate biological evolutionary processes, but are rather aimed at exploiting these key concepts for problem solving. Natural evolution is in fact much more than that

The idea, as anticipated by Turing A.M. Turing, Computing Machinery and Intelligence, Mind, 1950

“[...] why not rather try to produce one which simulates a child’s [mind]? [...] We cannot expect to find a good child-machine at the first attempt. One must experiment with teaching one such machine and see how well it learns. One can try another and see if it is better or worse. There is an obvious connection between this process and evolution [...]

Structure of the child machine = Hereditary material Changes = Mutations Natural selection = Judgement of the experimenter

## The metaphor

BIOLOGICAL EVOLUTION ARTIFICIAL EVOLUTION Environment ↔ Problem Individual ↔ A possible solution Fitness ↔ Quality

- Observations:
  - In evolution the environment is changing, and individuals and species interact; conversely, in EC methods we often suppose the environment is constant and the evaluation of the individuals only depends upon external functions
  - A possible solution to the problem is in general encoded in a kind of genetic code, i.e. a data structure that can be manipulated by suitable operators

## Evolutionary Computation

- Evolutionary Computation encompasses:
  - Genetic algorithms
  - Genetic programming
  - Evolution strategies
  - Estimation of distribution algorithms
  - ...

Different names for different implementations of the same overall scheme

## The Evolutionary Cycle

SELECTION PARENTS

RECOMBINATION POPULATION MUTATION

OFFSPRING SURVIVOR OPERATOR

Main genetic operators Selection: acts in the choice of parents whose genetic material is then reproduced with variations. Recombination: combines the genetic material of the parents. Mutation: introduces variability in the genotypes. Survivor operator: defines the new population from the new and the old one

Crucial is the representation of the individuals—i.e. their syntactic representation, which can be manipulated by “genetic” operators

EC techniques define a computational procedure which uses the genetic operators. The definition of the genetic operators specifies the actual algorithm and depends upon the problem at hand

Simple Genetic Algorithm Developed by John Holland (early ’70)

Solutions are coded as bit strings. Usually, one string is divided into m blocks that codify m objects

CHROMOSOME Integers

Reals 0 1 1 0 0 1 0 1 1 1 Plan GENE Rules .....

## GENOTYPE                           PHENOTYPE

## Encoding examples

Sequence of moves: A block of genes can codify one move. E.g. 1000 → move ahead

Rules: We consider rules composed of condition and action, e.g. if obstacle in front then stop. A block of genes is split into two parts; the first part codifies the condition and the second the action

SGA genetic operators (1)

Mutation: each gene has probability pM of being modified (’flipped’)

0 1 1 0 0 1 0 1 1 1

0 1 1 0 0 1 0 0 1 1

SGA genetic operators (2)

Recombination or Crossover: cross-combination of two chromosomes

0 1 1 0 0 1 0 1 1 1 0 1 1 0 0 1 0 0 1 0

1 1 0 1 0 0 0 0 1 0 1 1 0 1 0 0 0 1 1 1

SGA genetic operators (3)

→ Proportional selection: the probability for an individual to be chosen is proportional to its fitness

Usually represented as a roulette wheel

5% 10% I1 50 10% I2 25 50% I3 10 I4 10 25% I5 5

Genetic operators (4)

Generational replacement: The new generation replaces entirely the old one

- Advantage: very simple, computationally not expensive, easier theoretical analysis
- Disadvantage: good solutions might not be maintained in the new population

## Termination conditions

- Execution time limit reached
- Satisfactory solution(s) have been obtained
- Stagnation (limit case: the population converged to the same individual)

SGA: High-level algorithm

Initialize Population Evaluate Population while Termination conditions not met do while New population not completed do Select two parents for mating Copy 1 their chromosomes Apply crossover to produce two new individuals Apply mutation to each new individual end while Population ← New population Evaluate Population end while

1 Note that the parents are not deleted from the population

## Observations

- Genetic operators are blind with respect to the goal
- Their role is to recombine and variate the genetic material so as to explore genetic combinations
- Favourable genetic variations are likely to be preserved by selection
- Nevertheless, because of generational replacement, it is possible that good individuals are not kept in the new population. Therefore, a kind of elitism is always used. For example, the best k individuals from the previous population are kept in the new one (discarding some individuals in the offspring in case the population must have always the same size)

Why does it work?

- Intuition:
  - Mutation introduces diversity
  - Selection drives the population toward high fitness values
  - Crossover might combine good parts from good solutions

Examples of alternative crossover operators

- Multi-point crossover (recombination of more than 2 “pieces” of chromosomes)
- Multi-parent crossover (the genetic material of a new individual is taken from more than 2 parents)
- Uniform crossover (children created by mixing parent’s gene: each parent k is associated a probability gk which is then used to pick the value of gene i in the child)

## Alternative selection operators

- Different probability distribution other than proportional (as in
the roulette wheel), e.g. probability distribution based on the ranking of individuals
- Advantage: it does not favour fittest individuals as much as the proportional rule

- Tournament Selection: iteratively picks two or more
individuals and put the best among them in the mating pool
- Advantage: less computation than previous methods, as not all the individuals are evaluated. Best choice when evaluation is costly. It also favours exploration

## Survivor operators

- Elitism: like replacement, but we keep the λ best individuals
from the current population (in case of fixed size populations, the worst λ individuals of the offspring are removed)

- Steady state scheme: the new population is composed of the
best individuals from the current population and the offspring

## Solution representation

Besides the simple binary representation, solutions can be encoded by means of any suitable data structure

- For example:
  - n-dimensional arrays of floating point numbers;
  - permutations;
  - finite state machines;
  - trees

## An abstract view of the search process

- The GA performs an iterative sampling over the search space
- Sampling is based on a probabilistic model
- The parameters of the model are tuned as a function of the population fitness, so as to intensify the sampling around promising regions

Process similar to importance sampling and model-based search

## Fitness landscape

Representation of the space of all possible genotypes, along with their fitness

The metaphor of landscape should be taken cum grano salis

- One operator, one landscape
- Landscape ‘intuition’ might be misleading, because it might implicitly suggest a metric in the search space that actually does not exist
- The search space is in fact a graph with very high dimension (a node represents an individual and its neighbouring nodes are the individuals that can be obtained from it by applying the genetic operators)

A pictorial representation

Initial generation

Generation in the middle of the process

Final generation

## Model-based search

## MODEL            SAMPLE

AUXILIARY LEARNING MEMORY

## The realm of EC techniques

- Black art problems: automated synthesis of analog electrical circuits, controllers, antennas, and other areas of design
- Programming the unprogrammable: automatic creation of computer programs for unconventional computing devices (e.g. cellular automata, computation in materia)
- Overcome designer bias and explore novel solutions

→ Suitable solution coding and genetic operators have to be defined

## Genetic Programming

- Can be seen as a ‘variant’ of GA: individuals are programs
- Used to build programs that solve the problem at hand (⇒ specialized programs)
- Extended to automatic design in general (e.g., controllers and electronic circuits)
- Fitness is given by evaluating the performance of the program (based upon some defined criterion)

In most of the cases, individuals are represented as trees, which encode programs

+

1 2 IF

> 3 4

T 6

## Operators

Mutation: Random selection of a subtree which is substituted by a well formed random generated subtree

- +

1 2 IF 1 2 IF

> 3 4 > 3 4

T 6 * 6

Y 2

Crossover: Swap two randomly picked subtrees

- +

1 2 IF 1 2 +

> 3 4 5 4

T 6

## IF                                IF

< 2 + < 2 IF

5 4 > 3 4

T 6

Example: NASA antenna design

- Space Technology 5 Project
- Antennas are defined through a LOGO-like programming language
- Antenna construction programs are evolved by means of an EC technique

Notable applications

## Artificial evolution and artificial life

- Many of the phenomena we observe in nature are not preprogrammed in the genes but emerge in an organism’s interaction with the environment as it develops
- Behaviour can often be produced in simple, cheap, and elegant ways by exploiting emergence
- Artificial evolution allows to study embodied cognition in artificial agents

## Evolutionary robotics

Evolutionary robotics can automatically generate solutions to robotic problems

- no a priori assumptions
- exploitation of dynamical coupling between robot and environment
- bottom-up approach
- can result in solutions not imagined by the designer

## Motivations

- Available technique might not be suitable for some kinds of goals (e.g., tasks in swarm robotics)
- It is not possible to formally and precisely define the robot system task
- The task can vary in time
- Dynamic and uncertain environment
- The designer wants to explore new solutions
- The scientist wants to investigate the emergence of some kinds of behaviour

## Robot program/control representation

Robot program is encoded in any formal representation suited for an evolutionary processing

- Examples:
  - Artificial neural network
  - Finite state automaton
  - Gene regulatory network
  - Special purpose language

## The Evolutionary Robotics Cycle

(From Pfeifer & Scheier, ‘Understanding intelligence’, The MIT Press, 1999)

## Main features of evolutionary robotics

- Robot sensory-motor system
- Genotype to phenotype mapping
- Explicit selective pressures (fitness)
- Robot ecology

## Evolution of a neural controller

(taken from D. Floreano and L. Keller, Evolution of Adaptive Behaviour in Robots by Means of Darwinian Selection, PLOS Biology, Jan. 2010, Vol. 8, Issue 1)

Example: collision-free navigation

Example taken from D. Floreano and F. Mondada, Automatic creation of an autonomous agent: genetic evolution of a neural network driven robot, Proceedings of third International Conference on Simulation of Adaptive Behavior: From Animals to Animats 3. CambridgeMA: MIT Press. pp 421–430

Robot sensory-motor system

## Robot controller

- ANN with fixed connections
- single layer of synaptic weights from eight input units (clamped to the sensors) to two output units (directly connected to the motors)
- recurrent connections only within the output layer
- logistic activation functions

Robot controller

## Genome

- Only network weights and thresholds are tuned
- Chromosome: array of floating point numbers

Note: direct encoding of the controller

Fitness (1/2)

Goal: develop a robot that could learn to maximize some sort of exploration measure while accurately avoiding all the obstacles on its way

- The performance criterion for an autonomous agent should rely solely on a set of variables that can be measured within the frame of interaction between the robot and the environment

Fitness (2/2)

- Fitness Φ composed √ of three pieces: Φ = V (1 − ∆v ) (1 − i)
  - V : average rotation speed (absolute value) of the two wheels
  - ∆v : absolute value of the algebraic sum of the signed speed values of the wheels
  - i: activation value of the proximity sensor with the highest activity
- The robot is run for a certain number of steps and the overall fitness is the sum of the values of Φ recorded during the run

## Robot ecology

- The environment is a looping maze with corridors and narrow passages
- Different starting positions and orientation

## Experimental setting of the GA

- Population of 50 individuals
- 100 generations
- Roulette-wheel selection
- Mutation (P = 0.2)
- One-point crossover (P = 0.1)

## More examples

Examples taken from D. Floreano and L. Keller, Evolution of Adaptive Behaviour in Robots by Means of Darwinian Selection, PLOS Biology, Jan. 2010, Vol. 8, Issue 1

- Homing
- Predator-pray coevolution
- Evolution of Cooperation

## Evolving both morphology and control

- The morphology of the robot can be subjected to evolution as well
- The genome should encode also development information
- The more is left to evolution, the larger the space of possibilities searched —but the higher the computation time needed to find a good solution

## Karl Sims’ virtual creatures

From Sims, K. (1994b). Evolving 3D morphology and behavior by competition. In R. Brooks and P. Maes (Eds.), Artificial Life IV Proceedings (pp. 28–39). Cambridge, MA: MIT Press

## Hod Lipson’s real robots

From Lipson H. (2005), Evolutionary Robotics and Open-Ended Design Automation, Biomimetics, CRC Press (Bar Cohen, Ed.) pp. 129-155

## Eggenberger’s organisms

- Organisms controlled by gene expression
- Genes control both development and behaviour

See Eggenberger, P. (1997). Evolving morphologies of simulated 3-D organisms based on differential gene expression. In P. Husbands and I. Harvey (Eds.), Fourth European Conference on Artificial Life (pp. 205–213). Cambridge MA: MIT Press

- ER can be also seen as an instance of automatic generation of robot programs
- It heavily relies on simulation, but there are also some attempts to achieve on-board evolution algorithms
- So far, only rather simple behaviours could be achieved
- Best results attained in those cases in which the behaviour of the robot emerges from a complex dynamics

## Applications

Swarm robotics Modular robotics Soft robotics

Evolving both morphology and control

(From Pfeifer & Bongard, How the body shapes the way we think, The MIT Press, 2007)

Evolving morphology and control: examples

- Karl Sims’s work
- Framestcks
- The Golem project
- Eggenberger’s work (genetic regulatory networks)
- Xenobots

## Xenobot

1. Blackiston, E. Lederer, S. Kriegman, S. Simon, J. Bongard, L
Michael (31 March 2021). A cellular platform for the development of synthetic living machines. Science Robotics. 6 (52):1853–1859

## Evolution in materia

Natural evolution exploits the physical properties of materials. Such an exploitation of the physical characteristics has been demonstrated in intrinsic evolution of electronic circuits (see Thompson’s work)

Intuition: put under artificial evolution the control signals of a material characterized by rich dynamical responses. The material, biased by the control signals, is stimulated by actions that encode the inputs of the problem and some of its physical features are translated into digital outputs. The problem is to find control signals such that the material is able to work as a computing device and solve the problem at hand

(Miller, Harding, Tufte. Evolution-in-materio: evolving computation in materials. Evol. Intel. (2014) 7:49–67)

## EC for testing and repairing

- EC can be applied to generate sets of tests for system testing and verification. E.g.: create hard test instances for optimisation algorithms or tests for circuits; test simulators

- EC can also be used to repair software, as in GenProg (http://dijkstra.cs.virginia.edu/genprog/)

## Evolutionary art

- The Genetic Jammer by Al Biles See genjam.org
- Evolutionary visual art and design See www.asc.ohio-state.edu/lewis.239
- Robot choreographies See Barbaresi, M., Bernagozzi, S., & Roli, A. (2020). Robot choreographies: artificial evolution between novelty and similarity. AIRO 2020

## Design guidelines

- Always use mutation and make this operator tunable so as to introduce controlled randomness
- Use recombination operators only if they are expected to combine good solution parts
- Prefer tournament selection first, then try other mechanism
- Use elitism or analogous mechanisms in survivor operators
- Carefully design the fitness function so as to attain a fitness-distance correlation (i.e., nearby solutions should have close fitness values)
- Novelty search might be extremely useful. The fitness function rewards novel solutions. This approach can be combined with a task-oriented fitness function

## Suggested bibliography

- M.Mitchell. Genetic Algorithms. MIT Press, 1999
- R. Poli, W.B. Langdon, N.F. McPhee, J. Koza. A Field Guide to Genetic Programming, 2008, http://www.gp-field-guide.org.uk/ (free download –Creative Commons)
- S. Nolfi and D. Floreano, Evolutionary robotics. The MIT Press, 2000
- A.E. Eiben and J.E. Smith, Introduction to evolutionary computing. Springer, 2nd. edition, 2015
- K.O. Stanley and J. Lehman, Why Greatness Cannot Be Planned. Springer, 2015

## Further readings

- R. Pfeifer and J. Bongard. How the body shapes the way we think. The MIT Press, 2007
- B. Goodwin, How the Leopard Changed Its Spots — The evolution of complexity, Princeton University Press, 2nd ed., 2001
- S.A. Kauffman, A World Beyond Physics — The emergence and evolution of life, Oxford University Press, 2019
- F. Capra and P.L. Luisi. The systems view of life. CUP, 2014
