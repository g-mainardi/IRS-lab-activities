# lab-activity_5

– Intelligent Robotic Systems –

Andrea Roli - [andrea.roli@unibo.it](mailto:andrea.roli@unibo.it)
Dept. of Computer Science and Engineering (DISI)
Alma Mater Studiorum Università di Bologna

## Evolutionary robotics

Evolutionary robotics (ER) concerns the design of control software (and possibly the mor- phology) of robots by means of evolutionary computation techniques. In this activity you have the opportunity to experiment with ER in a simple scenario. Robots are controlled by an artificial neural network whose weights are tuned by means of a genetic algorithm (GA). The weights are encoded in a genome consisting of a vector of floating point numbers. The task the robot has to accomplish is phototaxis

## The code

In this activity you are not asked to program everything from scratch, but to complete and modify the code provided. A brief description of the files: ga.py: Python code that implements a GA suitable to work on arrays of numbers. This program writes the genome as a string into an environment variable, calls ARGoS to run the simulation and captures the stdout produced to assign a fitness value to the genome. nn.lua: basic implementation of a perceptron in Lua. controller-nn.lua: NN-based controller for the footbot. Input nodes are fed by the light sensors (24) and connected directly to the two output nodes, which control the velocity of the wheels. evaluate-controller-nn.argos: ARGoS file for running the simulation with controller-nn.lua. Note that the graphical interface is disabled. test-controller-nn.*: files for testing configurations of weights and observe the behavior in the graphical interface

## The assignment

The activity requires the accomplishment of the following tasks:

  1. Analyze the code in detail to understand how it works
  2. Generate a random solution and test it observing the behavior
  3. Implement the mutation operator as a Gaussian random number with mean 0 and standard deviation 1. The mutation has to be applied to each gene with probability pM ; therefore, if there are n genes, then n pM genes are mutated on average
  4. Run the code to make tests. You will just do a qualitative analysis to have an idea of how things work. If everything works fine, with the parameter setting already available in the code, you should get reasonably good behaviors (i.e. fitness values about 0.9) in a few generations
  5. Question: what is the role of n eval ? What happens if you set it to 1?
  6. What happens if you set n eval to 3 and use the min instead of the mean of the fitness values?
  7. Consider the following parameter configuration:

  ```lua
    GENOME_LENGTH = 50 
    POP_SIZE = 10 
    GENERATIONS = 5 
    MUTATION_RATE = 0.1 # prob of mutating each gene 
    CX_RATE = 0.5 # prob of applying crossover 
    MUTATION_INTENSITY = 1 # stddev of a Gaussian distribution with mean 0 
    n_eval = 3
  ```

  test and compare on 5 runs the cases with CX RATE ∈ {0, 0.5, 1} using median and means.
  8. Implement elitism (i.e. the k best individuals are kept from the previous population)
  9. Run with the following parameter setting:

  ```lua
    GENOME_LENGTH = 50 
    POP_SIZE = 10 
    ELITE_SIZE = 5 
    GENERATIONS = 5 
    MUTATION_RATE = 0.1 # prob of mutating each gene 
    CX_RATE = 0 # prob of applying crossover 
    MUTATION_INTENSITY = 1 # stddev of a Gaussian distribution with mean 0 
    n_eval = 3
  ```

  and compare replacement with elitism (5 replicas each and compare medians and means).
  10. Implement tournament selection (simple version: pick 2 individuals at random, com- pare and return the better.)
  11. Compare tournament selection and roulette wheel selection operators—using the pre- vious parameter and experimental setting

## Food for thought

- What are the lessons learnt from the (naive) comparisons made?
- How can the algorithm be further improved?
- Keep in mind that a principled experimental analysis usually need more replicas and statistical tests. Just to have an idea of the small distributions of results you have from the experiments, draw the boxplots and compare them
- How could you change the code with collision avoidance as target behavior?
- How could you change the code for the task phototaxis with collision avoidance?
