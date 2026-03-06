# %% [markdown]
# # Import

# %%
import time
import math
import timeit
import random
import numpy as np
import pandas as pd
from random import randint
from collections import deque, defaultdict
import matplotlib.pyplot as plt
import matplotlib.lines as mlines
from queue import PriorityQueue
from itertools import combinations
import panel as pn #for user interface
import csv
import glob
from datetime import datetime
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import threading
import multiprocessing
import sys
import gc
import os
#default recursion limit=1000
#increased for top-down (and ftpas)
sys.setrecursionlimit(10000) 




# %% [markdown]
# # Classes and knapsack generator 

# %%
#class used to store an item with its value and weight
class Item:
    def __init__(self, value, weight):
        self.value = value
        self.weight = weight
    def __str__(self):
        return f"({self.value},{self.weight})"
    def __repr__(self):
        return f"({self.value},{self.weight})"
    
#class used for the ant colony
class Ant:
    def __init__(self):
        self.solution=[]
        self.total_value=0
        self.total_weight=0
        self.is_valid=True
        
#class used for the Branch and Bound
class Node:
    def __init__(self,level,t_value,t_weight,prev_items):
        self.level=level
        self.t_value=t_value
        self.t_weight=t_weight
        self.prev_items=prev_items

#extended node for priority queue
class BoundedNode(Node):
    def __init__(self,node,bound=0):
        super().__init__(node.level,node.t_value,node.t_weight,node.prev_items)
        self.bound=bound

    def __lt__(self,other):
        return self.bound>other.bound

#Use by the differents algorithms at the end, they return the result as a Class (easier to manipulate)
class Results:
    def __init__(self, items_selected:list[Item], execution_time, total_value, capacity_left):
        self.items_selected = items_selected
        self.execution_time = execution_time
        self.total_value = total_value
        self.capacity_left = capacity_left
        
    def __repr__(self):
        return f"items: {self.items_selected}, tot value:{self.total_value}, capacity left:{self.capacity_left} in {self.execution_time}s"
    def __str__(self):
        return f"items: {self.items_selected}, tot value:{self.total_value}, capacity left:{self.capacity_left} in {self.execution_time}s"

#class used for the genetics knapsack
#class used for the genetics knapsack
class Sample:
    weights = [] 
    values = []
    max_weight = 0
    strategy = "ratio"
    
    #For the threads
    tab_weights = []
    tab_values = []
    tab_max_weight = []
    
    
    def __init__(self, nb_bits, bits = None):
        if isinstance(bits, np.ndarray):
            self.bits = bits
        else:
            self.bits = np.random.randint(0, 2, nb_bits)
        
    def fitness(self, weights, values, max_weight):
        total_value = np.sum(self.bits * values)
        total_weight = np.sum(self.bits * weights)
        
        if (total_weight <= max_weight):
            return total_value
        else:
            return 0
            
    #the 2 fonction are method for the class used to change what is print instead of <__main__.Item object at 0x........> when we want to print the objet or print a list of this objetc
    def __repr__(self):
        return f"{self.bits}"
    def __str__(self):
        return f"{self.bits}"

class BnB_Results:
    #biggest value: float, best_solution: list of tuples value weight, nb_nodes_explored:int
    def __init__(self, total_value, items_selected: list[Item], nb_nodes_explored, execution_time, capacity_left):
        self.total_value = total_value
        self.items_selected = items_selected
        self.nb_nodes_explored = nb_nodes_explored
        self.execution_time = execution_time
        self.capacity_left = capacity_left 
          
    def __repr__(self):
        return f"----------\nMax value : {self.total_value}\nBest solution : {self.items_selected}\nnb nodes explored = {self.nb_nodes_explored}\n----------\n",
    
    def __str__(self):
        return f"----------\nMax value : {self.total_value}\nBest solution : {self.items_selected}\nnb nodes explored = {self.nb_nodes_explored}\n----------\n"


class Benchmark:
    def __init__(self):
        self.nb_items = 0 #number of items
        self.capacity = 0 #max capacity 
        self.items = [] #items of the test
        self.optimal_value = 0 #value of optimal solution

    def __repr__(self): #for when we just call the class
        return f" Number of items: {self.nb_items} \n Capacity: {self.capacity} \n Optimal value: {self.optimal_value} \n Items: {'too long to show' if len(self.items) > 20 else self.items} \n"
        
    def __str__(self): #for when we print the class
        return f" Number of items: {self.nb_items} \n Capacity: {self.capacity} \n Optimal value: {self.optimal_value} \n Items: {'too long to show' if len(self.items) > 20 else self.items} \n"

#for pareto frontier and analysis
class Pareto:
    def __init__(self, algoName, optimalValue, referenceTime, valueGap, timeGap):
        self.algo = algoName
        self.optV = optimalValue
        self.refT = referenceTime
        self.gapV = valueGap
        self.gapT = timeGap

    def __str__(self):
        return f" algorithm : '{self.algo}'\n optimal value : '{self.optV}'\n reference time : '{self.refT}'\n value gap : '{self.gapV}'\n time gap : '{self.gapT}'\n"
        
        
def generator_aux(dist, param, nb_items):
    match dist:
        case 'uniform':
            min_param = param['min']
            max_param = param['max']
            list_of_values = np.random.randint(min_param, max_param, nb_items)

        case 'normal':
            mean = param['mean']
            std_dev = param['std_dev']
            list_of_values = []
            while len(list_of_values) < nb_items:
                tmp = np.random.normal(mean, std_dev)
                if tmp >= 1: #we want only positive value
                    list_of_values.append(int(tmp)) #python list
        case _:
            raise ValueError(f"DISTRIBUTION : Only 'normal' and 'uniform' are supported.")

    return list_of_values

        
def generator(nb_items, weight_distrib, weight_param, value_distrib, value_param, alpha=None):
    """
    Item Generator

    Parameters
    ----------
        nb_items   : number of items generated
        weight_distrib & value_distrib : uniform | normal | exponential | pareto
        weight_param & value_param  : {"min": ... , "max: ...}
        alpha : if a value of alpha is passed in parameter, return (alpha * Σpoids) as the capacity of the knapsack

    Returns
    -------
        a list of class Item with the items generated 
    """
    
    values = generator_aux(value_distrib, value_param, nb_items)
    weights = generator_aux(weight_distrib, weight_param, nb_items)
    
    if (alpha == None):
        return [Item(value, weight) for value, weight in zip(values, weights)]
    else:
        return ([Item(value, weight) for value, weight in zip(values, weights)],  int(alpha*np.sum(weights)))

#print(generator(10, 50, 'uniform', {'min':2, 'max': 20}, 'uniform', {'min':2, 'max': 20})) #@main


# %% [markdown]
# # Brute force

# %%
#If we suppose 1 possibility is test un 1ns (optimistic), it takes 2^n ns, so e limit so its doesn't take to much time
class Limit_bruteforce:
    value = 20
def knapsack_brut_force(items, capacity, verbose=False, only_one_res=True):
    """
    Knapsack Brut Force

    Parameters
    ----------
        items        : list of items (value, weight)
        capacity     : maximum weight capacity
        verbose      : writes in each step (False by default)
        only_one_res : return only one result (True by results)

    Returns
    -------
        res      : (by default) Results (items_selected, execution_time, total_value, capacity_left)
        OR 
        list_res : (if only_one_res=False) list of Results
    """

    # Start timer to measure execution time
    t_start = time.time()
    # List storing the best solutions found (several may have the same total value)
    best_solutions = []
    # Highest total value encountered so far
    best_total_value = 0 

    n = len(items) # Number of items 

    # we avoid brute force if the input size exceeds a defined limit
    # because brute force complexity is exponential: O(2^n)
    if (n > Limit_bruteforce.value):
        return Results([], -1, -1, -1)

    # Iterate over the number of items in each combination
    # First look at combinations of size 1, then size 2, ..., up to n
    for nb_items in range(1, n+1):

        # Generates a list of all possible tuples of size nb_items containing items
        possibilities = combinations(items, nb_items)

        if verbose : print("For", nb_items, "items :")

        # Check each possible combination of this size
        for p in possibilities:
            # Compute total weight and total value of the combination
            sum_w = sum(item.weight for item in p)
            sum_v = sum(item.value for item in p)
            
            # Keep only feasible combinations 
            if sum_w <= capacity :
                # If this combination has a strictly better total value
                # -> New best overall value
                if sum_v > best_total_value: 
                    if verbose : print("New best total value :", sum_v, "->", p) 
                    # Reset the best solution list and update best value
                    best_solutions = [p]
                    best_total_value = sum_v 
                elif sum_v == best_total_value: # If this combination is equal to the best current value
                    # Add a new solution with the best overall value
                    best_solutions.append(p)
    
    # Compute total execution time
    t_end = time.time()
    t_total = t_end - t_start

    if verbose : print("Solutions :", best_total_value, "->", best_solutions) 

    # Convert each best solution into a Results object
    list_results = []
    for i in range(len(best_solutions)):
        # Compute the total weight of this solution
        cap_tmp = 0
        for elem in best_solutions[i]:
            cap_tmp += elem.weight
        # Remaining capacity
        cap_left = capacity - cap_tmp
        # Build the Results object
        res = Results(best_solutions[i], t_total, best_total_value, cap_left)
        list_results.append(res)

    # If only one result is requested, return the first optimal solution (by default)
    if (only_one_res == True):
        return list_results[0]

    # Otherwise return all optimal solutions
    return list_results


# We test the exemple of the image from Wikipedia
#knapsack_brut_force([Item(4, 12), Item(2, 2), Item(10, 4), Item(2, 1), Item(1, 1)], 15, verbose=True) #@main


def test_brut_force(n=20, capacity=15):
    """
    Test of Knapsack Brut Force

    Parameters
    ----------
        n        : Test the algorithm with a number of objects between 1 and n inclusive
        capacity : Capacity of the Knapsack

    Returns
    -------
        nb_of_items : List of integers between 1 and n inclusive
        exec_times  : List of execution times
    """
    # List of item counts: 1, 2, 3, ..., n
    nb_of_items = [i for i in range(1, n + 1)]
    # List storing the execution time for each test
    exec_times = []
    # Test the brute force knapsack for each number of items
    for n in nb_of_items:
        # Generate a random list of items of size n
        # Each item has a random value (1–20) and a random weight (1–5)
        list_of_items = []
        for _ in range(n):
            list_of_items.append(Item(randint(1, 20), randint(1, 5)))
        # Run the brute force knapsack algorithm
        res = knapsack_brut_force(list_of_items, capacity)
        # Retrieve the execution time for this test
        exec_time = res.execution_time 
        exec_times.append(exec_time)
        print("Time for", n, "items :", exec_time, "s")
    # Return both x-axis values (number of items) and y-axis values (execution times)
    return (nb_of_items, exec_times)


def brut_force_graphe():
    """
    Plot the graph comparing:
      - the measured execution time of the brute force knapsack algorithm
      - the theoretical time complexity O(2^n)
    The theoretical curve is scaled so that both curves are comparable visually.
    """
    # Run the brute forc
    (nb_of_items, exec_times) = test_brut_force()
    # Theoretical complexity values: 2^1, 2^2, ..., 2^n
    comp_theoric = [2**i for i in nb_of_items]
    # Scaling factor so the theoretical curve fits approximately on the same plot
    scale = max(exec_times) / max(comp_theoric)
    # Apply scaling to make the theoretical curve comparable visually
    complexity = [i * scale for i in comp_theoric]
    # Plot and display the graph 
    plt.plot(nb_of_items, exec_times, 'bo-')
    plt.plot(nb_of_items, complexity, 'r')
    plt.xlabel('Number of items')
    plt.ylabel('Time (s)')
    #plt.title('')
    plt.show()




# %% [markdown]
# # Randomized approach

# %%
#@e @thomas commenter la fonction
def randomize_approach(data: list[Item], max_capacity:float, print_results=False):
    """
    Version based pn Randomize approach 

    Parameters
    ----------
        data            : A list of class Item containing the items
        max_capacity    : Capacity of the Knapsack
        print_results   : Set to true if we want to print the results

    Returns
    -------
        result  : a class result containing the results of the knapsack
    """
    
    #we start the timer to compute the execution time
    t_start = time.time()
    
    i = 0
    size = len(data)
    capacity_left = max_capacity
    items_selected = []
    total_value = 0
    
    shuffle_data = data.copy()
    random.shuffle(shuffle_data)
    
    #We choose one by one in order the item in the shuffled list, that correspond to choosing randomly an item at each step
    while capacity_left > 0 and i < size:
        current_weight = shuffle_data[i].weight
        if current_weight <= capacity_left : #enough space left
            items_selected.append(shuffle_data[i])
            total_value += shuffle_data[i].value #current value
            capacity_left -= current_weight
        i += 1

    #If we can, we print the results
    if print_results:
        print("Items selected")
        print("\n".join(list(map(lambda x: str(x), items_selected))))
        print(f"Total value : {total_value}, capacity_left : {capacity_left}")
        
    return Results(items_selected, time.time()-t_start, total_value, capacity_left)

#generate a certain number of test for the randomize approach with the specific seed
def generate_randomize_tests(nb_tests, seed=42):
    random.seed(seed)
    for _ in range(nb_tests):
        t = time.time()
        randomize_approach(generator(random.randint(0, 1000), 1000000), 100, random.randint(0, 1000))
        print(f"randomize_approach finished in {time.time() - t}s")
    

random.seed(time.time())
#randomize_approach(generator(random.randint(0, 100), 10000), 100, random.randint(0, 100)) #@main
#generate_randomize_tests(10, 42) #@main



# %% [markdown]
# # Fractional knapsack

# %%
#@e @thomas commenter la fonction
def fractional_knapsack(data: list[Item], max_capacity, print_results=False):
    """
    Fractional Knapsack

    Parameters
    ----------
        data            : A list of class Item containing all the objects
        max_capacity    : Capacity of the Knapsack
        print_results   : set to true if we want to print the results

    Returns
    -------
        results : a class Results containing the results 
    """
    
    #we start the timer to compute the execution time
    t_start = time.time()
    
    i = 0
    size = len(data)
    capacity_left = max_capacity
    items_selected = []
    total_value = 0
    
    #We sort the data by their ratio (value/weight)
    sorted_data = sorted(data, key=lambda x: x.value/(x.weight if x.weight > 0 else 1e-8), reverse=True)


    #We choose one by one the item y decreasing order of ratio (value/weight),
    #and when there is not enough place for the last object, we add a piece of that object
    while capacity_left > 0 and i < size:
        if capacity_left < sorted_data[i].weight:
            fraction = capacity_left / sorted_data[i].weight
            items_selected.append((sorted_data[i], fraction))
            total_value += sorted_data[i].value * fraction
            capacity_left = 0
        else:
            items_selected.append((sorted_data[i], 1))
            total_value += sorted_data[i].value
            capacity_left -= sorted_data[i].weight
        
        i+=1
            
    if print_results:
        print("Items selected")
        print(",".join(list(map(lambda x: str(x), items_selected))))
        print(f"Total value : {total_value}, capacity_left : {capacity_left}")
        
    #return all the results
    return Results(items_selected, time.time()-t_start, round(total_value, 2), capacity_left)

#fractional_knapsack(generator(random.randint(0, 100), 20), 100, True) #@main


# %% [markdown]
# # Genetic Programming

# %%
def generate_initial_population(nb_initial, nb_objects):
    return [Sample(nb_objects) for _ in range(nb_initial)]

def selection(population: list[Sample], weights, values, max_weight):
    parents = []
    
    random.shuffle(population)
    if (population[0].fitness(weights, values, max_weight) > population[1].fitness(weights, values, max_weight)):
        parents.append(population[0])
    else:
        parents.append(population[1])
    
    if (population[2].fitness(weights, values, max_weight) > population[3].fitness(weights, values, max_weight)):
        parents.append(population[2])
    else:
        parents.append(population[3])


    return parents

def crossover(parents: list[Sample], nb_bits): 
    cp = nb_bits//2
    child1 = np.concatenate((parents[0].bits[:cp], parents[1].bits[cp:]), axis=None)
    child2 = np.concatenate((parents[1].bits[:cp], parents[0].bits[cp:]), axis=None)
    
    return [Sample(nb_bits, child1), Sample(nb_bits, child2)]

def mutate(population : list[Sample], nb_bits, mutation_rate):
    for p in population:
        for i in range(nb_bits):
            if random.random() < mutation_rate:
                # We flib the bit
                p.bits[i] = 1-p.bits[i]
        
        
    
#If the fitness for a children = 0 (unvalid solution), we repair it by removing objects according to the strategy     
def repair(childrens: list[Sample], weights, values, max_weight):
    n = len(childrens)
    for i in range(n):
        nb_objects_placed = np.count_nonzero(childrens[i].bits)
        
        if (childrens[i].fitness(weights, values, max_weight) == 0 and nb_objects_placed > 0): #If the child is not valid and we have place at least 1 object
            
            if Sample.strategy == "ratio":
                
                total_weight = np.sum(weights[childrens[i].bits == 1])
                while (total_weight > max_weight and nb_objects_placed != 0):
                    
                    #get the indexes of the objects
                    candidates = np.where(childrens[i].bits == 1)[0]
                
                    #compute the ratio of these objets
                    ratios = values[candidates] / np.where(weights[candidates] > 0, weights[candidates], 1e-8)
                    
                    #get the index of the object with the minimum ratio
                    idx = candidates[np.argmin(ratios)]
                    
                    childrens[i].bits[idx] = 0
                    nb_objects_placed -= 1
                    
                    total_weight -= weights[idx]
                    
                
            else:
                
                total_weight = np.sum(weights[childrens[i].bits == 1])
                while (total_weight > max_weight):
                    
                    #get the indexes of the objects
                    candidates = np.where(childrens[i].bits == 1)[0]
                
                    idx = np.random.choice(candidates)
                    
                    childrens[i].bits[idx] = 0
                    total_weight -= weights[idx]
           
        
        #If the children, does not contain an objects, we choose one
        if (nb_objects_placed == 0):
            non_greater = np.where(weights <= max_weight)[0]
            idx = np.random.choice(non_greater)
            childrens[i].bits[idx] = 1
            
def next_generation(population : list[Sample], reproduction_rate, crossover_rate, mutation_rate, nb_bits, weights, values, max_weight):
    next_gen = []
    n = len(population)
    
    while len(next_gen) < n:
        children = []
        
        parents = selection(population, weights, values, max_weight)
        
        if random.random() < reproduction_rate:
            children = parents
        else:
            if random.random() < crossover_rate:
                children = crossover(parents, nb_bits)
                
            if random.random() < mutation_rate:
                mutate(children, nb_bits, mutation_rate)
        
        repair(children, weights, values, max_weight)
        next_gen.extend(children)
    return next_gen[:len(population)]
    
    
def average_fitness(population: list[Sample], weights, values, max_weight):
    s = 0
    nb = 0
    for p in population:    
        s += p.fitness(weights, values, max_weight)
        nb += 1
    return s/nb



#@e @thomas commenter les fonctions sur le genetic programming
def genetic_knapsack(items:list[Item], max_capacity, nb_generations, nb_initial, reproduction_rate, crossover_rate, mutation_rate, strategy_repair="ratio"):
    """
    Genetic Knapsack

    Parameters
    ----------
        items               : a list of Class Item containing all the objects
        max_capacity        : the capacity of the Knapsack
        nb_generation       : the number of generation
        nb_initial          : the number of sample at the start
        reproduction_rate   : the rate for the reproduction
        crossover_rate      : the rate for the crossover
        mutation_rate       : the rate for the mutation
        id_thread           : the id of the thread in the case of multithreading bc the class variable of Sample are global and so overwritten
        strategy_repair     : "ratio" or "random"
    Returns
    -------
        results : a class Results containing the results 

    """
    
    t_start = time.time()
    
    nb_objects = len(items)
    weights = np.array([sample.weight for sample in items])
    values =  np.array([sample.value for sample in items])
    max_weight = max_capacity
    
    Sample.strategy = "ratio"
    
    population = generate_initial_population(nb_initial, nb_objects)
    repair(population, weights, values, max_weight)
    avg_fitnesses = []
    
    for i in range(nb_generations):
        avg_fitnesses.append(average_fitness(population, weights, values, max_weight))
        population = next_generation(population, reproduction_rate, crossover_rate, mutation_rate, nb_objects, weights, values, max_weight)
        #print(f"{i} generations computed\r", end="")
        
    population = sorted(population, key=lambda x: x.fitness(weights, values, max_weight), reverse=True)
    
    #When we know the result, we recompute it with the value, capacity left ect.
    res = population[0]
    total_value = np.sum(res.bits*values)
    capacity_left = max_capacity - np.sum(res.bits*weights)
    items_selected = []
    for i in range(nb_objects):
        if (res.bits[i] == 1):
            items_selected.append(items[i])
    
    return Results(items_selected, time.time() - t_start, total_value, capacity_left)

def enumerate_parameters(l1, l2, l3, l4, l5):
    for e1 in l1:
        for e2 in l2:
            for e3 in l3:
                for e4 in l4:
                    for e5 in l5:
                        yield (e1,e2,e3,e4,e5)



#input : a list of items = data, the maximum capacity
#Function that test for differents rates, number of generations and initial, the output or efficacity of the model
def test_genetics_knapsack_parameters(items:list[Item], max_capacity):
    """
    Tests for the Genetic Knapsack

    Parameters
    ----------
        items               : a list of Class Item containing all the objects
        max_capacity        : the capacity of the Knapsack

    Compute
    ----------
        Test the genetics Knapsack on diffents number of generation, initial and rates
        

    """
    

    nb_repro_rates = 10
    nb_cross_rates = 10
    nb_mut_rates = 10
    nb_gen = 20
    nb_init = 3
    
    
    reproduction_rates = np.linspace(0.1, 1, nb_repro_rates)
    crossover_rates = np.linspace(0.1, 1, nb_cross_rates)
    mutation_rates = np.linspace(0.1, 1, nb_mut_rates)
    
    numbers_of_generations = np.linspace(10, 500, nb_gen).astype(int)
    number_initial = np.array([4, 5, 6])
    
    total = nb_repro_rates*nb_cross_rates*nb_mut_rates*nb_gen*nb_init
    
    i=0
    print("We start", end="")
    for (repro, cross, mut, nb_gen, nb_init) in enumerate_parameters(reproduction_rates, crossover_rates, mutation_rates, numbers_of_generations, number_initial):
        #print(f"\r{repro} {cross} {mut} {nb_gen} {nb_init}")
        genetic_knapsack(items, max_capacity, nb_gen, nb_init, repro, cross, mut)
        print(f"\r{i}/{total} tests done", end="")
        i+=1
    
    print("\rEnd of the tests")
    
    
    
#test_genetics_knapsack_parameters(generator(random.randint(0, 100), 20), 100) #@main

def fprintg(filename, g: list[Item], nb_items):
    file = open("generator.txt", "w+")
    file.write(f"{nb_items}\n")
    
    for i in g:
        file.write(f"{i.value} {i.weight}\n")

    file.close()

 
# REMARQUE : To test this function, convert the ipynb to a python file using the
def generate_random_genetics():
    """
    Test the genetics knapsack on a set of item
    
    Remarque
    ----------
        To execute this function, convert the .ipynb to a .py using : 
        "jupyter nbconvert --to script knapsack.ipynb" then run it on python, its much faster
    
    """
    nb_objects = 20
    nb_initial = 10
    g = generator(nb_objects, 100, "uniform", {"min":1, "max":30}, "uniform", {"min":1, "max":100})
    mw = 100
    fprintg("generator.txt", g, nb_objects)
    
    res = test_genetics_knapsack_parameters(g, mw)
    #the result return is a type Sample
    #res = genetic_knapsack(g, mw, 500, nb_initial, 0.5, 0.5, 0.5)
    
    print(res)
    
#generate_random_genetics() #@main

# %% [markdown]
# # Branch And Bound : DFS

# %%
#too optimistic upper bound
def upper_bound(node,items,capacity):
    if node.t_weight>=capacity:
        return 0
    
    upper_b=node.t_value
    remaining_w=capacity-node.t_weight
    level=node.level+1
    while level<len(items) and remaining_w>0:
        #enough space to take the object
        item_weight=items[level].weight
        if item_weight<=remaining_w:
            #we take the whole item
            upper_b+=items[level].value
            remaining_w-=item_weight
        else:
            #fraction of the item
            upper_b+=items[level].value*(remaining_w/item_weight)
            break
        level+=1
    return upper_b



#dfs is used, so we explore evry branch level by level
def knapsack_branch_and_bound_dfs(items,capacity):
    start_time=time.time()
    #obligatory for the actual upper bound
    items=sorted(items,key=lambda item:item.value/(item.weight if item.weight > 0 else 1e-8),reverse=True)
    explored_nodes=0
    biggest_value=0
    items_nb=len(items)
    best_solution=[]

    #queue for bfs
    queue=deque()
    root=Node(-1,0,0,[])
    #"right" append
    queue.append(root)
    while queue:
        #replace with popleft to switch back to dfs
        #switched to dfs because he was much more fatser in every test, and his memory use doesn't explode
        current=queue.pop()
        explored_nodes+=1

        #if we don't exceed the (too) optimistic upper bound, we continue (as the bound is based on the fractionnal problem)
        #it is necessarly bigger than the best solution for the 0/1
        if upper_bound(current,items,capacity)<=biggest_value:
            continue

        #no more object to try in items
        if current.level==items_nb-1:
            if current.t_value>biggest_value and current.t_weight<=capacity:
                biggest_value=current.t_value
                best_solution=current.prev_items
            continue
        
        next_level=current.level+1

        #we don't take the object
        new_not_taken_node=Node(next_level,current.t_value,current.t_weight,current.prev_items)
        #we go further with the node only if the solution is feasible
        if upper_bound(new_not_taken_node,items,capacity)>biggest_value:
            queue.append(new_not_taken_node)

        #we try to take the object
        if current.t_weight+items[next_level].weight <=capacity:
            item_value=items[next_level].value
            item_weight=items[next_level].weight
            new_value=current.t_value+item_value
            #update of the best solution
            if(new_value>biggest_value):
                biggest_value=new_value
                best_solution=current.prev_items+[items[next_level]]

            new_node=Node(next_level,new_value,current.t_weight+item_weight,current.prev_items+[items[next_level]])
            #same as the first case (object not taken)
            if upper_bound(new_node,items,capacity)>biggest_value:
                queue.append(new_node)
                
    try:
        queue.clear()
        del queue
    except Exception:
        pass
    gc.collect()
    return BnB_Results(biggest_value, best_solution, explored_nodes, time.time()-start_time, capacity-sum([item.weight for item in best_solution]))


# %% [markdown]
# # Branch and Bound : Priority Queue

# %%

#same principle as the previous version, but with a priority queue

def knapsack_branch_and_bound_priorityqueue(items,capacity):
    start_time=time.time()
    #obligatory for the actual upper bound
    items=sorted(items,key=lambda item:item.value/(item.weight if item.weight > 0 else 1e-8),reverse=True)
    explored_nodes=0
    biggest_value=0
    items_nb=len(items)
    best_solution=[]

    #priority queue
    p_queue=PriorityQueue()

    root=Node(-1,0,0,[])
    root_bounded=BoundedNode(root,upper_bound(root,items,capacity))
    p_queue.put(root_bounded)
    while not p_queue.empty():
        
        current=p_queue.get()
        explored_nodes+=1

        if current.bound<=biggest_value:
            continue

        #no more object to try in items
        if current.level==items_nb-1:
            if current.t_value>biggest_value and current.t_weight<=capacity:
                biggest_value=current.t_value
                best_solution=current.prev_items
            continue
        
        next_level=current.level+1

        #we don't take the object
        new_not_taken_node=Node(next_level,current.t_value,current.t_weight,current.prev_items)
        new_not_taken_boundednode=BoundedNode(new_not_taken_node,bound=upper_bound(new_not_taken_node,items,capacity))
        #we go further with the node only if the solution is feasible
        if new_not_taken_boundednode.bound>biggest_value:
            p_queue.put(new_not_taken_boundednode)

        #we try to take the object
        if current.t_weight+items[next_level].weight <=capacity:
            item_value=items[next_level].value
            item_weight=items[next_level].weight
            new_value=current.t_value+item_value
            #update of the best solution
            if(new_value>biggest_value):
                biggest_value=new_value
                best_solution=current.prev_items+[items[next_level]]

            new_node=Node(next_level,new_value,current.t_weight+item_weight,current.prev_items+[items[next_level]])
            new_boundednode=BoundedNode(new_node,upper_bound(new_node,items,capacity))
            #same as the first case (object not taken)
            if new_boundednode.bound>biggest_value:
                p_queue.put(new_boundednode)
    
    try:
        p_queue.queue.clear()
        del p_queue
    except Exception:
        pass
    gc.collect()
    return BnB_Results(biggest_value, best_solution, explored_nodes, time.time()-start_time, capacity-sum([item.weight for item in best_solution]))

# %% [markdown]
# ## Tests

# %%
def bandb_main():
    items=[
        Item(7, 3),
        Item(5, 2), 
        Item(8, 4),
        Item(6, 3),
        Item(4, 1),
        Item(9, 5)
    ]
    capacity=10
    res=knapsack_branch_and_bound_dfs(items,capacity)
    print("Max value: "+str(res.total_value))
    print("exec time: "+str(res.execution_time))
    for item in res.items_selected:
        print(item.value,item.weight)
    
    capacity2=54005
    items2=generator(5000, 'uniform', {'min':1, 'max':20}, 'uniform', {'min':1, 'max':10})
    print("\noptimized branch and bound :")
    res=knapsack_branch_and_bound_dfs(items2,capacity2)
    print("Max value: "+str(res.total_value))
    print("exec time: "+str(res.execution_time))

    """for item in res.items_selected:
        print(item.value,item.weight)"""
    #old branch and bound, for comparison
    print("\nbranch and bound with priority queue :")
    res=knapsack_branch_and_bound_priorityqueue(items2,capacity2)
    print("Max value: "+str(res.total_value))
    print("exec time: "+str(res.execution_time))

    """for item in res.items_selected:
        print(item.value,item.weight)"""
#bandb_main() #@main

# %% [markdown]
# # Branch and Bound : Monte Carlo

# %%
#Instead of using global variables, we store the variables depending of this algorithm in a class, so we can access and modify them easely
class BnB_monte_carlo_parameter:
    nb_samples = 1000
  

# input : all the items, the index of the next item we need to know whether we want to place it or not, with the current data and max_capacity 
# output : 0 or 1 depending of if we choose the next item or not
# depending of the item already choosen, finished to place the item randomly on multiple example, then return the choice that maximize as the maximum score (of the one with the maximum mean)
def monte_carlo_choice(items:list[Item], i_next_item:int, current_weight, current_value, max_capacity):
    """
    Compute the choice sith the monte carlo method
    
    Parameters
    ----------
        items: a list of class Item storing the objects
        i_next_item: the index of the item we need to know whether we want to place it or not
        
    Return
    ----------
        0 or 1 depending of if we choose the next item or not
    
    """
    
    nb_items = len(items)
    
    #we generate placement for all the remaining items with n samples
    samples_generated = np.random.randint(0, 2, (BnB_monte_carlo_parameter.nb_samples, nb_items-i_next_item))
    
    #We compute the weight and the values all the samples generated
    weights_of_samples = np.array([item.weight for item in items[i_next_item:]])
    values_of_samples = np.array([item.value for item in items[i_next_item:]])
    
    weights = np.dot(samples_generated, weights_of_samples) + current_weight
    values = np.dot(samples_generated, values_of_samples) + current_value

        
        
    #all the weight which are greater that the max capacity have a value of 0
    values[weights > max_capacity] = 0
    
    #We choose the placement of the next item that miximize the value
     
    max_value = np.max(values)
    
    #We gather indices which have the max value
    indexes_max = np.where(values == max_value)
    
    
    
    #We computed the choices of the next item made by the max samples
    choices_max = samples_generated[indexes_max[0], 0]
    
    #We get the choice which is represented the most among the maxes
    choices, number_by_choice = np.unique(choices_max, return_counts=True)
    
    # print(choices, number_by_choice)
    if (len(number_by_choice) == 1):
        return choices[0]
    
    #else : 
    if number_by_choice[0] == number_by_choice[1]: 
        return 2
    elif number_by_choice[0] > number_by_choice[1]:
        return choices[0]
    else:
        return choices[1]
    
    
    
    


#Be carefull Theo, it return a class instead of the 3 parameters (a class is easier to manipulate than 3 values)
#same principle as the priotity queue version, but the choice to chose an item or not is determined using the monte carlo method
def knapsack_branch_and_bound_priorityqueue_monte_carlo(items,capacity):
    """
    Knapsack using Monte carlo method in a Branch and Bound version
    
    Parameters
    ----------
        items       : a list of Class Item containing all the objects
        max_capacity: the capacity of the Knapsack
        
    Returns
    -------
        results : a class Results containing the results 
        
    """
    
    t_start = time.time()
    
    #obligatory for the actual upper bound
    items=sorted(items,key=lambda item:item.value/(item.weight if item.weight > 0 else 1e-8),reverse=True)
    # print(items)
    explored_nodes=0
    biggest_value=0
    items_nb=len(items)
    best_solution=[]

    #priority queue
    p_queue=PriorityQueue()

    root=Node(-1,0,0,[])
    root_bounded=BoundedNode(root,upper_bound(root,items,capacity))
    p_queue.put(root_bounded)
    while not p_queue.empty():
        
        current=p_queue.get()
        explored_nodes+=1

        if current.bound<=biggest_value:
            continue

        #no more object to try in items
        if current.level==items_nb-1:
            if current.t_value>biggest_value and current.t_weight<=capacity:
                biggest_value=current.t_value
                best_solution=current.prev_items
            continue
        
        next_level=current.level+1

        #we computed the choice made by the monte carlo method on the current data
        choice = monte_carlo_choice(items, next_level, current.t_weight, current.t_value, capacity)
        
        if choice == 0 or choice == 2: #We don't take the object
            # print(f"We dont take {items[next_level]}\n----------\n")
            new_not_taken_node=Node(next_level,current.t_value,current.t_weight,current.prev_items)
            new_not_taken_boundednode=BoundedNode(new_not_taken_node,bound=upper_bound(new_not_taken_node,items,capacity))
            #we go further with the node only if the solution is feasible
            if new_not_taken_boundednode.bound>biggest_value:
                p_queue.put(new_not_taken_boundednode)
        
        elif choice == 1 or choice == 2: #we try to take the object    
            # print(f"We take {items[next_level]}\n----------\n")
            if current.t_weight+items[next_level].weight <=capacity:
                item_value=items[next_level].value
                item_weight=items[next_level].weight
                new_value=current.t_value+item_value
                #update of the best solution
                if(new_value>biggest_value):
                    biggest_value=new_value
                    best_solution=current.prev_items+[items[next_level]]

                new_node=Node(next_level,new_value,current.t_weight+item_weight,current.prev_items+[items[next_level]])
                new_boundednode=BoundedNode(new_node,upper_bound(new_node,items,capacity))
                #same as the first case (object not taken)
                if new_boundednode.bound>biggest_value:
                    p_queue.put(new_boundednode)

    return BnB_Results(biggest_value, best_solution, explored_nodes, time.time()-t_start, capacity-sum([item.weight for item in best_solution]))



# %% [markdown]
# ## Test the algorithm

# %%
#test for nb_tests number of test the differences between the 2 knapsack, with nd without 
def test_bnb_queue_monte_carlo(nb_tests):
    """
    items=[
        Item(7, 3),
        Item(5, 2), 
        Item(8, 4),
        Item(6, 3),
        Item(4, 1),
        Item(9, 5)
    ]
    
    """
    values_with = np.zeros(nb_tests)
    values_without = np.zeros(nb_tests)
    time_with = np.zeros(nb_tests)
    time_without = np.zeros(nb_tests)
    nb_nodes_explored_with = np.zeros(nb_tests)
    nb_nodes_explored_without = np.zeros(nb_tests)
    print("start the tests", end="")
    #maybe use thread to optimize that part
    for i in range(nb_tests):
        
        nb_objects = 100
        capacity = 500
        g = generator(nb_objects, capacity, "uniform", {"min":1, "max":20}, "uniform", {"min":1, "max":10})
    
        t = time.time()
        #the result return is a type Sample
        res_mc = knapsack_branch_and_bound_priorityqueue_monte_carlo(g, capacity)
        t1 = time.time()-t
        #print(res)    
        
        t = time.time()
        res = knapsack_branch_and_bound_priorityqueue(g, capacity)
        t2 = time.time()-t
        #print(a, b, c)

        values_with[i] = res_mc.total_value
        values_without[i] = res.total_value
        time_with[i] = t1
        time_without[i] = t2
        nb_nodes_explored_with[i] = res_mc.nb_nodes_explored
        nb_nodes_explored_without[i] = res.nb_nodes_explored
        print(f"\r{i}/{nb_tests} done", end="")
    
    
    
    value_diff = values_with-values_without
    time_diff = time_with-time_without
    nb_nodes_explored_diff = nb_nodes_explored_with - nb_nodes_explored_without
    print("\rend tests")
    # print(value_diff)
    # print(time_diff)
    print(f"mean of the difference value_without_mc - value_with_mc = {np.mean(value_diff)}")
    print(f"mean of the difference time_without_mc - time_with_mc = {np.mean(time_diff)}")
    print(f"mean of the difference nb_node_explored_without_mc - nb_node_explored_with_mc = {np.mean(nb_nodes_explored_diff)}")
    print(nb_nodes_explored_with)
    # plt.scatter(np.arange(0, nb_tests), values_with)
    # plt.scatter(np.arange(0, nb_tests), values_without)

    # "data" to plot, on 3 differents graphics the time, values, and number of nodes explored, with Monte-Carlo and without (with in red and without en blue)
    # "difference" to plot on 3 differents graphic the difference of time, value and number of node explored between using Monte-carlo and without using it
    type_plot = "data"
    
    if type_plot == "data":
        #plot the results 
        fig, axes = plt.subplots(1, 3, figsize=(15,5))
        x = np.arange(0, nb_tests)
        sc1 = axes[0].scatter(x, time_with, color="red", label="With Monte-Carlo")
        sc2 = axes[0].scatter(x, time_without, color="blue", label="Without Monte-Carlo")
        axes[0].set_title("time")
        
        axes[1].scatter(x, values_with, color="red")
        axes[1].scatter(x, values_without, color="blue")
        axes[1].set_title("values")
        
        axes[2].scatter(x, nb_nodes_explored_with, color="red")
        axes[2].scatter(x, nb_nodes_explored_without, color="blue")
        axes[2].set_title("nb nodes explored")
        
        fig.legend(handles=[sc1, sc2],
                labels=["With Monte-Carlo", "Without Monte-Carlo"],
                loc="lower center",
                ncol=2)

        plt.show()

    
    elif type_plot == "difference":
    
        #plot the results 
        fig, axes = plt.subplots(1, 3, figsize=(15,5))
        x = np.arange(0, nb_tests)
        sc1 = axes[0].scatter(x, time_diff, color="red", label="time with - time without")
        axes[0].set_title("time")
        
        axes[1].scatter(x, value_diff, color="red", label="value with - value without")
        axes[1].set_title("values")
        
        axes[2].scatter(x, time_diff, color="red", label="nb nodes with - nb_nodes without")
        axes[2].set_title("nb nodes explored")
        
        fig.legend(handles=[sc1],
                   labels=["difference : with Monte-Carlo - without Monte-Carlo"],
                   loc="lower center",
                   ncol=2)

        
        plt.show()

    
    #@e @thomas Try to understand why the monte carlo method returns just bad values and bad results
    

    # plt.scatter(np.arange(0, nb_tests), time_with, color="red")
    # plt.scatter(np.arange(0, nb_tests), time_without, color="blue")

    
    #plot also the nb nodes explored of differents graphs (one per parameter) and label ect.
    
#test_bnb_queue_monte_carlo(1000) #@main


# %% [markdown]
# # Ant Colony

# %%
#ant colony optimization for 0/1 knapsackimport random
#alapha:weight of the pheromone, beta the weight of the heuristic
#evaopration: we decrease the level of pheormone on paths that are no longer choosen
#ant colony optimization for 0/1 knapsack
def knapsack_aco(items,capacity, nb_ants=20, nb_iterations=100, alpha=1.0, beta=2.0, evaporation=0.2):
    nb_items=len(items)
    #pheromone initialization (all items start with same pheromone level)
    pheromones=[1.0]*nb_items
    #heuristic info (value/weight ratio)
    heuristics=[]
    for item in items:
        if item.weight>0:
            heuristics.append(item.value/item.weight)
        else:
            heuristics.append(0)
    best_value=0
    best_solution=[]
    
    for iteration in range(nb_iterations):
        ants=[]
        #each ant constructs a solution
        for ant_id in range(nb_ants):
            ant=Ant()
            remaining_capacity=capacity
            available_items=list(range(nb_items))
            
            #ant constructs solution item by item
            while available_items:
                #calculate probabilities for each available item
                probabilities=[]
                sum_prob=0
                
                for idx in available_items:
                    item=items[idx]
                    #only consider items that fit
                    if item.weight<=remaining_capacity:
                        prob=math.pow(pheromones[idx],alpha)*math.pow(heuristics[idx],beta)
                        probabilities.append((idx,prob))
                        sum_prob+=prob
                
                #no more items can fit
                if sum_prob==0:
                    break
                
                #normalize probabilities
                probabilities=[(idx,prob/sum_prob) for idx,prob in probabilities]
                
                #roulette wheel selection (works better than "rank-based selection")
                #like a ponderate random select
                rand=random.random()
                cumulative=0
                selected_idx=None
                for idx,prob in probabilities:
                    cumulative+=prob
                    if rand<=cumulative:
                        selected_idx=idx
                        break
                
                #add selected item to solution
                if selected_idx is not None:
                    selected_item=items[selected_idx]
                    ant.solution.append(selected_idx)
                    ant.total_value+=selected_item.value
                    ant.total_weight+=selected_item.weight
                    remaining_capacity-=selected_item.weight
                    available_items.remove(selected_idx)
                else:
                    break
            
            #validate solution
            if ant.total_weight<=capacity:
                ant.is_valid=True
                ants.append(ant)
                
                #update best solution
                if ant.total_value>best_value:
                    best_value=ant.total_value
                    best_solution=[items[idx] for idx in ant.solution]
        
        #pheromone evaporation (to no longer consider paths that are no longer choosen)
        for i in range(nb_items):
            pheromones[i]*=(1-evaporation)
        
        #pheromone deposit
        for ant in ants:
            if ant.is_valid:
                #deposit pheromone proportional to solution quality
                delta_pheromone=ant.total_value
                for idx in ant.solution:
                    pheromones[idx]+=delta_pheromone
    
    try:
        del ants
        del pheromones
        del heuristics
    except Exception:
        pass
    gc.collect()
    
    return best_value,best_solution

#wrapper  for knapsack ACO
def knapsack_aco_wrapper(items, capacity, nb_ants=20, nb_iterations=30):
    start_time = time.time()
    best_value, best_solution = knapsack_aco(items,capacity,nb_ants,nb_iterations)
    #print("Nodes explored: "+str(nb_ants*nb_iterations))
    return Results(best_solution, time.time()-start_time, best_value, capacity-sum(item.weight for item in best_solution))

def ant_main():
    items=[
    Item(7, 3),
    Item(5, 2), 
    Item(8, 4),
    Item(6, 3),
    Item(4, 1),
    Item(9, 5)
    ]
    capacity=10
    res=knapsack_aco_wrapper(items,capacity)
    print("Max value: "+str(res.total_value))
    print("exec time: "+str(res.execution_time))

    """for item in res.items_selected:
        print(item.value,item.weight)"""


    capacity=170
    items=generator(610, 'uniform', {'min':1, 'max':20}, 'uniform', {'min':1, 'max':10})
    res=knapsack_aco_wrapper(items,capacity)
    print("Max value: "+str(res.total_value))
    print("exec time: "+str(res.execution_time))

    """for item in res.items_selected:
        print(item.value,item.weight)"""

#ant_main() #@main


# %% [markdown]
# # Greedy 0/1 : 3 approaches

# %%
#each item is represented by it's (value, weight) couple, we will consider them in the order of the data
# i.e : data[0] is item 1, data[1] is item 2 ...
#input : list of item, max capacity, type of greedy
def greedy(data, max_capacity, type_of_greedy):
    start = time.time()
    i = 0
    size = len(data)
    capacity_left = max_capacity
    items_selected = []
    total_value = 0

    if max_capacity < 1:
        raise ValueError("Weight limit should be higher than 0")
        
    match type_of_greedy:
        case 'value':
            sorted_data = sorted(data, key=lambda x: x.value, reverse=True) #by value in decreasing order
        case 'weight':
            sorted_data = sorted(data, key=lambda x: x.weight) #by weight in increasing order
        case 'ratio':
            sorted_data = sorted(data, key=lambda x: x.value/(x.weight if x.weight > 0 else 1e-8), reverse=True) #by decreasing ratio of value/weight, 
        case _:
            raise ValueError("Type of greedy can only be 'value', 'weight', 'ratio'")
                
    while capacity_left > 0 and i < size : #we stop either bc there are no more space or we've seen all the object
        current_weight = sorted_data[i].weight
        if current_weight <= capacity_left : #enough space left
            items_selected.append(sorted_data[i])
            total_value += sorted_data[i].value #current value
            capacity_left -= current_weight
        i += 1
        
    #print("Item selected :")
    #for i in items_selected:
    #    print(f"({i.value},{i.weight})", end="")
    #print("\nTotal value :", total_value)

    end = time.time() - start
    return Results(items_selected, end, total_value, capacity_left)


# %% [markdown]
# # Dynamic Programming

# %% [markdown]
# ## Top - Down

# %%
def dp_top_down(items, capacity, verbose=False):
    """ 
    Knapsack 
    Dynamic Programming (Top-Down / Memoized Recursion)

    Parameters 
    ----------
        items    : list of items (value, weight)
        capacity : maximum weight capacity
        verbose  : writes the dictionnaries (False by default)
                   and the share of the DP table that was effectively explored (alpha)

    Returns
    -------
        res : Results (items_selected, execution_time, total_value, capacity_left)
    """
    # Start the execution timer
    time_start = time.time()
    n = len(items) 

    # Memoization dictionary: stores results of subproblems
    # Keys are (i, W) → (item index, remaining weight)
    m = {}

    # Choice dictionary:
    # choice[(i, W)] = 1 if the item i is taken when remaining capacity is W, else 0
    choice = {} 

    # Recursive auxiliary function
    # dp_top_down_aux(i, W) returns the maximum value that can be obtained
    # from items[i:] with the remaining capacity W.
    def dp_top_down_aux(i, W): 
        
        # Base case : no items left or no capacity left
        if (i == n or W == 0): 
            return 0
        
        # If the subproblem was already solved, return the stored result
        if (i, W) in m:
            return m[(i, W)]
        
        wi = items[i].weight
        vi = items[i].value

        # Case 1 : item is too heavy : cannot include it
        if (wi > W):
            r = dp_top_down_aux(i+1, W)
            m[(i, W)] = r
            choice[(i, W)] = 0 # item not selected
            return r
        
        # Case 2 : choice between taking and not taking the item
        # Value obtained if we take the item
        take = dp_top_down_aux(i+1, W - wi) + vi
        # Value obtained if we skip the item
        leave = dp_top_down_aux(i+1, W)
        # Choose the optimal option
        if leave >= take:
            r = leave
            choice[(i, W)] = 0
        else:
            r = take
            choice[(i, W)] = 1
        # Store result in memo table
        m[(i, W)] = r
        return r
    
        
    
    try:
        # Solve the top-level problem: consider item 0 with full capacity
        best_total_value = dp_top_down_aux(0, capacity)
        if verbose :
            print("States of the reasoning :")
            print(m)
            print("Choices for the solution :")
            print(choice)
            # Alpha: ratio of explored states over all possible DP states
            print("Percentage of states treated (alpha) :", len(m) / (n * (capacity + 1)))

        # Reconstruction of the chosen items after the DP computation

        solution = []
        i = 0
        W = capacity
        # Walk through the DP choices from (0, capacity)
        while (i < n) and (W > 0):
            # If the DP says item i was taken, add it to the solution
            if choice[(i, W)] == 1: 
                solution.append(items[i])
                W -= items[i].weight
            i += 1

        # Compute total execution time
        time_end = time.time()
        total_time = time_end - time_start

        # W is now the remaining capacity after building the solution
        return Results(solution, total_time, best_total_value, W)
    
    # Handle very deep recursion (rare unless n is extremely large (possible in tests))
    except RecursionError:
        return Results([], -1, -1, -1)
    


# %% [markdown]
# ### Examples (to remove maybe)

# %%
# Exemple 
#expl1 = ([Item(5,4), Item(4,3), Item(3,2), Item(2,1)], 6,)
#dp_top_down(expl1[0], expl1[1], verbose=True) #@main

# %%
# Exemple
#expl2 = ([Item(4, 12), Item(2, 2), Item(10, 4), Item(2, 1), Item(1, 1)], 15)
#dp_top_down(expl2[0], expl2[1], verbose=True) #@main

# %% [markdown]
# ## Bottom - Up

# %%
#copy paste from david, adapted for items
"""
def generator(seed=42, nb_object=10, min_value=1, max_value=10, min_weight=1, max_weight=10):
    random.seed(seed)
    items=[]
    for _ in range(nb_object):
        value=random.randint(min_value,max_value)
        weight=random.randint(min_weight,max_weight)
        items.append(Item(value,weight))
    return items
"""

def knapsack_bottom_up(items,capacity):
    start_time=time.time()
    n=len(items)
    #n+1 for the intial line (max value=0)
    dp_tab=[(capacity+1)*[0] for i in range(n+1)]
    #tab to reconstruct the solution at the end (we memorize the best choice of the "max of the recursion")
    choices=[[False]*(capacity+1) for i in range(n+1)]
    for i in range(1,n+1):
        for w in range(1,capacity+1):
            c_value=items[i-1].value
            c_weight=items[i-1].weight
            if(c_weight<=w):
                #we can take to object
                dp_tab[i][w]=max(dp_tab[i-1][w],c_value+dp_tab[i-1][w-c_weight])
                if(dp_tab[i][w]!=dp_tab[i-1][w]):
                    #we jave choosen to take the object
                    choices[i][w]=True
            else:
                #impossible to take it
                dp_tab[i][w]=dp_tab[i-1][w]

    #reconstructing the solution 
    selected_items=[]
    w=capacity
    for i in range(n,0,-1):
        if(choices[i][w]):
            selected_items.append(items[i-1])
            w-=items[i-1].weight

    items_chosen = list(reversed(selected_items))
    end = time.time()-start_time
    max_value = dp_tab[n][capacity]
    capacity_left = capacity-sum(item.weight for item in selected_items)
    
    try:
        del dp_tab
        del choices
    except Exception:
        pass
    gc.collect()
    
    
    return Results(items_chosen, end, max_value, capacity_left)

def bottom_up_main():
    items=[
    Item(7, 3),
    Item(5, 2), 
    Item(8, 4),
    Item(6, 3),
    Item(4, 1),
    Item(9, 5)
    ]
    capacity=10
    res=knapsack_bottom_up(items,capacity)
    print("Max value: "+str(res.total_value))
    print("exec time: "+str(res.execution_time))

    for item in res.items_selected:
        print(item.value,item.weight)

    capacity=170
    items=generator(610, 'uniform', {'min':1, 'max':20}, 'uniform', {'min':1, 'max':10})
    res=knapsack_bottom_up(items,capacity)
    print("Max value: "+str(res.total_value))
    print("exec time: "+str(res.execution_time))

    """for item in res.items_selected:
        print(item.value,item.weight)"""
#bottom_up_main() #@main


# %% [markdown]
# # Fully Polynomial Time Approximation

# %%
def fptas(items: list[Item], max_capacity, epsilon, verbose=False):
    """ 
    Knapsack 
    Fully Polynomial Time Approximation 
    principle : rescale the values item and compute the dynamic programmin using these rescale values 

    Parameters 
    ----------
        items nnnn   : list of items (value, weight)
        max_capacity : maximum weight capacity
        epsilon
        verbose 

    Returns
    -------
        res : Results (items_selected, execution_time, total_value, capacity_left)
    """

    n = len(items)
    values = np.array([i.value for i in items])
    weights = np.array([i.weight for i in items])
    
    max_value = np.max(values)
    k = (epsilon * max_value) / n
    
    scaled_values = np.floor(values / k)
    
    new_items = [Item(v, w) for (v, w) in zip(scaled_values, weights)]
    
    if verbose :
        print(items)
        print(new_items)
    
    
    result = dp_top_down(new_items, max_capacity)
    items_results = result.items_selected
    for i in items_results:
        i.value *= k
    
    return Results(items_results, result.execution_time, result.total_value*k, result.capacity_left)
