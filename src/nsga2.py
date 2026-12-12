
import random

from src.vacation import (
    Vacation,
    load_destinations,
    MIN_DAYS,
    MAX_DAYS
)
from src.fitness import get_objectives

#verif daca sol a domina sol b
def dominates(a, b):
    obj_a = get_objectives(a)
    obj_b = get_objectives(b)

    return (
        all(x <= y for x, y in zip(obj_a, obj_b))
        and any(x < y for x, y in zip(obj_a, obj_b))
    )


def fast_non_dominated_sort(population):
    #impartim populatia in fronturi Pareto
    domination_count = {}
    dominated_solutions = {}
    fronts = [[]]

    for p in population:
        domination_count[id(p)] = 0
        dominated_solutions[id(p)] = []

        for q in population:
            if p is q:
                continue

            if dominates(p, q):
                dominated_solutions[id(p)].append(q)
            elif dominates(q, p):
                domination_count[id(p)] += 1

        if domination_count[id(p)] == 0:
            fronts[0].append(p)

    i = 0

    while i < len(fronts) and fronts[i]:
        next_front = []

        for p in fronts[i]:
            for q in dominated_solutions[id(p)]:
                domination_count[id(q)] -= 1

                if domination_count[id(q)] == 0:
                    next_front.append(q)

        if next_front:
            fronts.append(next_front)

        i += 1

    return fronts

#distanta de aglomerare pt frontul dat
def crowding_distance(front):
    distances = {id(ind): 0.0 for ind in front}

    if len(front) <= 2:
        for ind in front:
            distances[id(ind)] = float("inf")
        return distances

    for objective_index in range(2):
        sorted_front = sorted(
            front,
            key=lambda ind: get_objectives(ind)[objective_index]
        )

        distances[id(sorted_front[0])] = float("inf")
        distances[id(sorted_front[-1])] = float("inf")

        min_value = get_objectives(sorted_front[0])[objective_index]
        max_value = get_objectives(sorted_front[-1])[objective_index]

        if max_value == min_value:
            continue

        for i in range(1, len(sorted_front) - 1):
            previous_value = get_objectives(
                sorted_front[i - 1]
            )[objective_index]

            next_value = get_objectives(
                sorted_front[i + 1]
            )[objective_index]

            distances[id(sorted_front[i])] += (
                next_value - previous_value
            ) / (max_value - min_value)

    return distances


def create_population(population_size):
    destinations = load_destinations()
    population = []

    for _ in range(population_size):
        destination_index = random.randrange(len(destinations))
        days = random.randint(MIN_DAYS, MAX_DAYS)

        population.append(
            Vacation(destination_index, days)
        )

    return population


def tournament_selection(population, ranks, distances):
    a, b = random.sample(population, 2)

    if ranks[id(a)] < ranks[id(b)]:
        return a

    if ranks[id(b)] < ranks[id(a)]:
        return b

    if distances[id(a)] > distances[id(b)]:
        return a

    return b


def crossover(parent1, parent2):
    destination_index = random.choice([
        parent1.destination_index,
        parent2.destination_index
    ])

    days = round((parent1.days + parent2.days) / 2)

    return Vacation(
        destination_index=destination_index,
        days=max(MIN_DAYS, min(days, MAX_DAYS))
    )

#modif aleatoriu destinatia sau durata
def mutation(individual, mutation_rate=0.1):
    destinations = load_destinations()

    if random.random() < mutation_rate:
        individual.destination_index = random.randrange(
            len(destinations)
        )

    if random.random() < mutation_rate:
        individual.days = random.randint(MIN_DAYS, MAX_DAYS)

    return individual


def nsga2(population_size=50, generations=100,
          mutation_rate=0.1):
    population = create_population(population_size)

    for _ in range(generations):
        fronts = fast_non_dominated_sort(population)

        ranks = {}
        distances = {}

        for rank, front in enumerate(fronts):
            for individual in front:
                ranks[id(individual)] = rank

            distances.update(crowding_distance(front))

        offspring = []

        while len(offspring) < population_size:
            parent1 = tournament_selection(
                population, ranks, distances
            )
            parent2 = tournament_selection(
                population, ranks, distances
            )

            child = crossover(parent1, parent2)
            child = mutation(child, mutation_rate)

            offspring.append(child)

        combined_population = population + offspring
        fronts = fast_non_dominated_sort(combined_population)

        new_population = []

        for front in fronts:
            if len(new_population) + len(front) <= population_size:
                new_population.extend(front)
            else:
                distances = crowding_distance(front)

                sorted_front = sorted(
                    front,
                    key=lambda ind: distances[id(ind)],
                    reverse=True
                )

                remaining = population_size - len(new_population)
                new_population.extend(sorted_front[:remaining])
                break

        population = new_population

    final_fronts = fast_non_dominated_sort(population)
    unique_solutions = {}

    for individual in final_fronts[0]:
        key = (
            individual.destination_index,
            individual.days
        )
        unique_solutions[key] = individual

    return list(unique_solutions.values())
