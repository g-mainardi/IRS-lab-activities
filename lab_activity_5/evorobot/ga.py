import random
import math
import statistics
import os
import subprocess
import argparse

# Global parameters matching the original_ga.py structure
GENOME_LENGTH = 50
POP_SIZE = 10
ELITE_SIZE = 5
GENERATIONS = 5
MUTATION_RATE = 0.1 # prob of mutating each gene
CX_RATE = 1.0 # prob of applying crossover
MUTATION_INTENSITY = 1.0 # stddev of a Gaussian distribution with mean 0
N_EVAL = 3

# Extra parameters added for the experiments sweep
FITNESS_AGGREGATE = "mean"
SELECTION = "roulette"
SURVIVOR = "replacement"

# Create random individual
def create_individual():
    return [random.uniform(-1,1) for _ in range(GENOME_LENGTH)]

# Compute fitness by evaluating the robot (N_EVAL times)
def fitness(individual):
    os.environ["GENOME"] = ",".join(map(str,individual))
    fvalue = []
    for _ in range(N_EVAL):
        proc = subprocess.Popen(
            ["argos3", "-c", "evaluate-controller-nn.argos"],
            stdout=subprocess.PIPE,
            text=True
        )
        for line in proc.stdout:
            if "FITNESS:" in line:
                fitness_val = str(line.strip().split(":")[1])
                fitness_val = float(fitness_val.replace(",", "."))
        fvalue.append(fitness_val)
    if FITNESS_AGGREGATE == "min":
        return min(fvalue)
    return statistics.mean(fvalue)

# Selection: tournament
# Randomly pick 2 individuals and return the one with the highest fitness
def select_tournament(population, fitness_values):
    idx1 = random.randint(0, len(population) - 1)
    idx2 = random.randint(0, len(population) - 1)
    if fitness_values[idx1] > fitness_values[idx2]:
        return population[idx1]
    else:
        return population[idx2]

# Selection: roulette wheel (proportional)
def select_proportional(population, fitness_values):
    # Shift to handle potential negative fitness values
    min_fit = min(fitness_values)
    if min_fit < 0:
        adj_fits = [f - min_fit + 1e-12 for f in fitness_values]
    else:
        adj_fits = fitness_values
        
    total_fitness = sum(adj_fits)
    r = random.random() * total_fitness
    if r > total_fitness:
        r = total_fitness
    i = 0
    mysum = adj_fits[i]
    while mysum <= r and i < len(population) - 1:
        i += 1
        mysum += adj_fits[i]
    return population[i]

# Crossover: linear combination
def crossover(parent1, parent2):
    if random.random() <= CX_RATE:
        alpha = random.random()
        return [
            alpha * x + (1 - alpha) * y
            for x,y in zip(parent1,parent2)
        ]
    else:
        return parent1 if random.random() <= 0.5 else parent2

# Mutation: Gaussian noise
def mutate(individual):
    child = individual[:]
    for i in range(len(child)):
        if random.random() <= MUTATION_RATE:
            child[i] += random.gauss(0, MUTATION_INTENSITY)
            # Cap between -1 and 1
            if child[i] > 1.0: child[i] = 1.0
            if child[i] < -1.0: child[i] = -1.0
    return child

def print_stats(pop, fv, gen):
    idx = max(range(POP_SIZE), key=lambda i: fv[i])
    best = pop[idx]
    print("Gen", gen, ": Best fitness =", round(fv[idx],4))
    # print("Best solution:", best) # commented to reduce spam
    print("\n")

# Main GA loop wrapped in main() to parse args
def main():
    global GENOME_LENGTH, POP_SIZE, ELITE_SIZE, GENERATIONS
    global MUTATION_RATE, CX_RATE, MUTATION_INTENSITY, N_EVAL
    global FITNESS_AGGREGATE, SELECTION, SURVIVOR

    parser = argparse.ArgumentParser()
    parser.add_argument("--cx-rate", type=float, default=0.0)
    parser.add_argument("--n-eval", type=int, default=3)
    parser.add_argument("--fitness-aggregate", choices=["mean", "min"], default="mean")
    parser.add_argument("--survivor", choices=["replacement", "elitism"], default="replacement")
    parser.add_argument("--selection", choices=["roulette", "tournament"], default="roulette")
    parser.add_argument("--seed", type=int, default=12345)
    args = parser.parse_args()

    # Update globals
    CX_RATE = args.cx_rate
    N_EVAL = args.n_eval
    FITNESS_AGGREGATE = args.fitness_aggregate
    SURVIVOR = args.survivor
    SELECTION = args.selection
    random.seed(args.seed)

    population = [create_individual() for _ in range(POP_SIZE)]
    best_overall_fit = float('-inf')

    for gen in range(GENERATIONS):
        fitness_values = [fitness(i) for i in population]
        
        current_best = max(fitness_values)
        if current_best > best_overall_fit:
            best_overall_fit = current_best
            
        new_population = []
        
        # Elitism
        if SURVIVOR == "elitism":
            combined = list(zip(population, fitness_values))
            combined.sort(key=lambda x: x[1], reverse=True)
            for i in range(ELITE_SIZE):
                new_population.append(combined[i][0][:])
        
        # Generating children
        while len(new_population) < POP_SIZE:
            if SELECTION == "tournament":
                parent1 = select_tournament(population, fitness_values)
                parent2 = select_tournament(population, fitness_values)
            else:
                parent1 = select_proportional(population, fitness_values)
                parent2 = select_proportional(population, fitness_values)
                
            child = crossover(parent1, parent2)
            child = mutate(child)
            new_population.append(child)
            
        population = new_population
        # print_stats(population, fitness_values, gen)
        
    print(f"Evolution finished. Best overall fitness: {best_overall_fit:.4f}")

if __name__ == "__main__":
    main()