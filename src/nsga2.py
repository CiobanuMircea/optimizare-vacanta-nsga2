#algoritmul nsga genereaza o populatie de sol pe carre le evalueaza
#identifica cele dominante si genereaza noi solutii prin crossover


import math
import random

from src.vacation import Vacation, load_destinations
from src.fitness import get_objectives


def validate_parameters(population_size, generations, mutation_rate):
    if (
        not isinstance(population_size, int)
        or isinstance(population_size, bool)
        or population_size < 2
    ):
        raise ValueError("population_size trebuie sa fie un intreg >= 2")

    if (
        not isinstance(generations, int)
        or isinstance(generations, bool)
        or generations < 0
    ):
        raise ValueError("generations trebuie sa fie un intreg >= 0")

    if (
        not isinstance(mutation_rate, (int, float))
        or isinstance(mutation_rate, bool)
        or not math.isfinite(mutation_rate)
        or not 0 <= mutation_rate <= 1
    ):
        raise ValueError("mutation_rate trebuie sa fie intre 0 si 1")

#verif daca primul idivid il domina pe al doilea
def dominates(ind1, ind2):
    obj1 = get_objectives(ind1)
    obj2 = get_objectives(ind2)

    return (
        all(a <= b for a, b in zip(obj1, obj2))
        and any(a < b for a, b in zip(obj1, obj2))
    )

#sortare in fronturi pareto
#front 1,2,3: front 1 nedominate
def fast_non_dominated_sort(population):
    domination_count = {}
    dominated_solutions = {}
    fronts = [[]]

    for individual in population:
        individual_id = id(individual)

        domination_count[individual_id] = 0
        dominated_solutions[individual_id] = []

        for other in population:
            if individual is other:
                continue

            if dominates(individual, other):
                dominated_solutions[individual_id].append(other)

            elif dominates(other, individual):
                domination_count[individual_id] += 1

        if domination_count[individual_id] == 0:
            fronts[0].append(individual)

    i = 0

    while i < len(fronts) and fronts[i]:
        next_front = []

        for individual in fronts[i]:
            for other in dominated_solutions[id(individual)]:
                other_id = id(other)
                domination_count[other_id] -= 1

                if domination_count[other_id] == 0:
                    next_front.append(other)

        if next_front:
            fronts.append(next_front)

        i += 1

    return fronts


def crowding_distance(front):
    distances = {
        id(individual): 0.0
        for individual in front
    }

    if len(front) <= 2:
        for individual in front:
            distances[id(individual)] = float("inf")

        return distances

    number_of_objectives = len(get_objectives(front[0]))

    for objective_index in range(number_of_objectives):
        sorted_front = sorted(
            front,
            key=lambda individual: get_objectives(individual)[objective_index]
        )

        distances[id(sorted_front[0])] = float("inf")
        distances[id(sorted_front[-1])] = float("inf")

        min_value = get_objectives(sorted_front[0])[objective_index]
        max_value = get_objectives(sorted_front[-1])[objective_index]

        if max_value == min_value:
            continue

        for i in range(1, len(sorted_front) - 1):
            if distances[id(sorted_front[i])] == float("inf"):
                continue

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
    """
    Creeaza populatia initiala.
    """
    if (
        not isinstance(population_size, int)
        or isinstance(population_size, bool)
        or population_size < 2
    ):
        raise ValueError("population_size trebuie sa fie un intreg >= 2")

    destinations = load_destinations()

    if not destinations:
        raise ValueError("Lista destinatiilor este goala")

    population = []

    for _ in range(population_size):
        destination_index = random.randrange(len(destinations))
        days = random.randint(3, 14)

        population.append(
            Vacation(destination_index, days)
        )

    return population

#castiga solutia cu rang pareto mai mic daca e egal se trece la crowding distance
def tournament_selection(population, ranks, distances):
    if len(population) < 2:
        raise ValueError("Populatia trebuie sa contina cel putin 2 indivizi")

    first, second = random.sample(population, 2)

    rank_first = ranks[id(first)]
    rank_second = ranks[id(second)]

    if rank_first < rank_second:
        return first

    if rank_second < rank_first:
        return second

    if distances[id(first)] > distances[id(second)]:
        return first

    if distances[id(second)] > distances[id(first)]:
        return second

    return random.choice([first, second])


def crossover(parent1, parent2):
    destination_index = random.choice([
        parent1.destination_index,
        parent2.destination_index
    ])

    days = round((parent1.days + parent2.days) / 2)

    return Vacation(
        destination_index,
        max(3, min(14, days))
    )


def mutation(individual, mutation_rate):
    if (
        not isinstance(mutation_rate, (int, float))
        or isinstance(mutation_rate, bool)
        or not math.isfinite(mutation_rate)
        or not 0 <= mutation_rate <= 1
    ):
        raise ValueError("mutation_rate trebuie sa fie intre 0 si 1")

    destinations = load_destinations()

    if not destinations:
        raise ValueError("Lista destinatiilor este goala")

    destination_index = individual.destination_index
    days = individual.days

    if random.random() < mutation_rate:
        destination_index = random.randrange(len(destinations))

    if random.random() < mutation_rate:
        days = random.randint(3, 14)

    return Vacation(destination_index, days)


def select_next_generation(combined_population, population_size):
    fronts = fast_non_dominated_sort(combined_population)

    new_population = []

    for front in fronts:
        if len(new_population) + len(front) <= population_size:
            new_population.extend(front)

        else:
            distances = crowding_distance(front)

            sorted_front = sorted(
                front,
                key=lambda individual: distances[id(individual)],
                reverse=True
            )

            remaining = population_size - len(new_population)

            new_population.extend(
                sorted_front[:remaining]
            )

            break

    return new_population


def nsga2(
    population_size=50,
    generations=100,
    mutation_rate=0.1
):
    
    validate_parameters(
        population_size,
        generations,
        mutation_rate
    )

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

        population = select_next_generation(
            combined_population,
            population_size
        )

    final_fronts = fast_non_dominated_sort(population)

    # Eliminam solutiile duplicate din frontul Pareto.
    unique_solutions = {}

    for individual in final_fronts[0]:
        key = (
            individual.destination_index,
            individual.days
        )

        unique_solutions[key] = individual

    return list(unique_solutions.values())
