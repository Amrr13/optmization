import random
from train import train_and_evaluate
import database
import os
import torch

GENE_SPACE = {
    'conv_layers': [1, 2, 3],
    'kernel_size': [3, 5],
    'dropout': [0.1, 0.2, 0.3, 0.4, 0.5],
    'fc_layers': [1, 2],
    'channels': [16, 32, 64],
    'learning_rate': [0.01, 0.005, 0.001, 0.0005, 0.0001]
}

def generate_random_genes():
    return {k: random.choice(v) for k, v in GENE_SPACE.items()}

def crossover(parent1, parent2):
    child_genes = {}
    for k in GENE_SPACE.keys():
        child_genes[k] = parent1[k] if random.random() > 0.5 else parent2[k]
    return child_genes

def mutate(genes, mutation_rate=0.2):
    new_genes = genes.copy()
    for k in GENE_SPACE.keys():
        if random.random() < mutation_rate:
            new_genes[k] = random.choice(GENE_SPACE[k])
    return new_genes

def run_evolution(run_id, dataset_path, generations=5, pop_size=6):
    population = [{'genes': generate_random_genes(), 'fitness': 0.0} for _ in range(pop_size)]
    
    os.makedirs('models_saved', exist_ok=True)

    for gen in range(1, generations + 1):
        print(f"Starting Generation {gen}")
        
        # Evaluate fitness
        for i, ind in enumerate(population):
            # Short training for fitness evaluation
            fitness, model = train_and_evaluate(ind['genes'], dataset_path, epochs=3)
            ind['fitness'] = fitness
            
            # Save the model
            if model:
                model_path = f"models_saved/run_{run_id}_gen_{gen}_ind_{i}.pt"
                torch.save(model.state_dict(), model_path)
                ind['model_path'] = model_path
            else:
                ind['model_path'] = ""

        # Sort by fitness descending
        population.sort(key=lambda x: x['fitness'], reverse=True)
        best_fitness = population[0]['fitness']
        avg_fitness = sum(ind['fitness'] for ind in population) / pop_size
        
        # Save to DB
        database.save_generation(run_id, gen, best_fitness, avg_fitness, population)
        print(f"Gen {gen}: Best Fitness = {best_fitness}, Avg = {avg_fitness}")
        
        if gen == generations:
            break
            
        # Selection & Next generation
        next_gen = []
        # Elitism: keep top 2
        next_gen.extend([population[0].copy(), population[1].copy()])
        
        # Crossover & Mutation
        while len(next_gen) < pop_size:
            # Tournament selection
            p1 = random.choice(population[:pop_size//2])
            p2 = random.choice(population[:pop_size//2])
            child_genes = crossover(p1['genes'], p2['genes'])
            child_genes = mutate(child_genes)
            next_gen.append({'genes': child_genes, 'fitness': 0.0})
            
        population = next_gen

    database.update_run_status(run_id, 'completed')
