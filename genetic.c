#include <stdio.h>
#include <stdlib.h>

typedef int **population;
typedef struct {
    int nb_objects;
    int population_size;
    int *weights;
    int *values;
    int max_weight;

    float mutation_rate;
} parameters;

typedef int value;
typedef int weight;
typedef int* sample;
void create_populations(int nb_objects, int population_size, population *p, population *p_storage) {
    *p = (int**) malloc(population_size*sizeof(int*));
    *p_storage = (int**) malloc(population_size*sizeof(int*));

    for (int i = 0; i < population_size; i++) {
        (*p)[i] = (int*) malloc(nb_objects*  sizeof(int));
        (*p_storage)[i] = (int*) malloc(nb_objects*  sizeof(int));
    }
} 

void free_populations(int ***p1, int ***p2, int population_size) {
    for (int i = 0; i < population_size; i++) {
        free((*p1)[i]);
        free((*p2)[i]);
    }

    free(*p1);
    free(*p2);

    *p1 = NULL;
    *p2 = NULL;

}



value fitness(int *sample, parameters *p) {
    value total_value = 0;
    weight total_weight = 0;


    for (int i = 0; i < p->nb_objects; i++) {
        if (sample[i] == 1) {
            total_value += p->values[i];
            total_weight += p->weights[i];
        }
    }

    if (total_weight <= p->max_weight) {
        return total_value;
    }
    else {
        return 0;
    }
}

void generate_initial_population(population p, parameters *param) {
    for (int i = 0; i < param->population_size; i++) {
        for (int j = 0; j < param->nb_objects; j++) {
            p[i][j] = rand()%2;
        }
    }
}

void copy_sample(sample dest, sample src, int debut, int fin) {
    for (int i = debut; i < fin; i++) {
        dest[i] = src[i];
    }
}

void shuffle(population pop, parameters *param) {
    int tmp[param->nb_objects];
    
    size_t n = param->population_size;
    if (n > 1) 
    {
        size_t i;
        for (i = 0; i < n - 1; i++) 
        {
          size_t j = i + rand() / (RAND_MAX / (n - i) + 1);
          
          copy_sample(tmp, pop[j], 0, param->nb_objects);
          copy_sample(pop[j], pop[i], 0, param->nb_objects);
          copy_sample(pop[i], tmp, 0, param->nb_objects);
        }
    }
}


void selection(population pop, sample p1, sample p2, parameters *param) {

    shuffle(pop, param);

    if (fitness(pop[0], param) > fitness(pop[1], param)) {
        copy_sample(p1, pop[0], 0, param->nb_objects);
    }
    else {
        copy_sample(p1, pop[1], 0, param->nb_objects);
    }

    if (fitness(pop[2], param) > fitness(pop[3], param)) {
        copy_sample(p2, pop[2], 0, param->nb_objects);
    }
    else {
        copy_sample(p2, pop[3], 0, param->nb_objects);
    }

}

void crossover(sample p1, sample p2, sample c1, sample c2, parameters *p) {
    int cp = p->nb_objects / 2;

    copy_sample(c1, p1, 0, cp);
    copy_sample(c1, p2, cp, p->nb_objects);
    copy_sample(c2, p2, 0, cp);
    copy_sample(c2, p1, cp, p->nb_objects);
}

void mutate(population pop, parameters *param) {
    for (int i = 0; i < param->population_size; i++) {
        for (int j = 0; j < param->nb_objects; j++) {
            if ((rand()*1.0 / RAND_MAX) < param->mutation_rate) {
                pop[i][j] = 1-pop[i][j];
            }
        }
    }
}

void repair(sample s, parameters *param) {
    
}