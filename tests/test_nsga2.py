
import src.nsga2 as nsga2_module
import pytest

from src.vacation import Vacation
from src.fitness import evaluate_vacation
from src.fitness import get_objectives
from src.fitness import filter_by_budget

def test_dominates(monkeypatch):
    objectives = {
        0: (1, 3),
        1: (4, 4)
    }

    monkeypatch.setattr(
        nsga2_module,
        "get_objectives",
        lambda individual: objectives[individual.destination_index]
    )

    a = Vacation(0, 7)
    b = Vacation(1, 7)

    assert nsga2_module.dominates(a, b)
    assert not nsga2_module.dominates(b, a)


def test_non_dominated_sort(monkeypatch):
    objectives = {
        0: (1, 3),
        1: (2, 2),
        2: (3, 1),
        3: (4, 4)
    }

    monkeypatch.setattr(
        nsga2_module,
        "get_objectives",
        lambda individual: objectives[individual.destination_index]
    )

    population = [
        Vacation(i, 7) for i in range(4)
    ]

    fronts = nsga2_module.fast_non_dominated_sort(population)

    assert len(fronts) == 2
    assert {x.destination_index for x in fronts[0]} == {0, 1, 2}
    assert {x.destination_index for x in fronts[1]} == {3}


def test_crowding_distance(monkeypatch):
    objectives = {
        0: (1, 3),
        1: (2, 2),
        2: (3, 1)
    }

    monkeypatch.setattr(
        nsga2_module,
        "get_objectives",
        lambda individual: objectives[individual.destination_index]
    )

    front = [Vacation(i, 7) for i in range(3)]

    distances = nsga2_module.crowding_distance(front)

    assert distances[id(front[0])] == float("inf")
    assert distances[id(front[2])] == float("inf")
    assert distances[id(front[1])] > 0


def test_nsga2_execution():
    result = nsga2_module.nsga2(
        population_size=10,
        generations=5,
        mutation_rate=0.1
    )

    assert len(result) > 0
    assert len(result) <= 10

    for vacation in result:
        assert 0 <= vacation.destination_index < 6
        assert 3 <= vacation.days <= 14

        cost, satisfaction = evaluate_vacation(vacation)

        assert cost > 0
        assert satisfaction > 0

def test_vacation_evaluation():
    vacation = Vacation(destination_index=0, days=7)
    cost, satisfaction = evaluate_vacation(vacation)
    assert cost == 985
    assert satisfaction == 55.8

def test_objectives():
    vacation = Vacation(destination_index=0, days=7)

    assert get_objectives(vacation) == (985, -55.8)

def test_final_front_contains_only_non_dominated_solutions():
    result = nsga2_module.nsga2(
        population_size=30,
        generations=20,
        mutation_rate=0.1
    )

    for i, solution_a in enumerate(result):
        for j, solution_b in enumerate(result):
            if i != j:
                assert not nsga2_module.dominates(
                    solution_a,
                    solution_b
                )
    
def test_filter_by_budget():
    population = [
        Vacation(4, 3),   # Budapesta, 3 zile: 315 EUR
        Vacation(4, 7),   # Budapesta, 7 zile: 615 EUR
        Vacation(0, 7)    # Roma, 7 zile: 985 EUR
    ]

    result = filter_by_budget(population, 600)

    assert len(result) == 1
    assert result[0].destination_index == 4
    assert result[0].days == 3


def test_filter_by_budget_empty():
    population = [
        Vacation(1, 14)  # Paris, 14 zile
    ]

    result = filter_by_budget(population, 1000)

    assert result == []

@pytest.mark.parametrize(
    "population_size, generations, mutation_rate",
    [
        (1, 100, 0.1),
        (0, 100, 0.1),
        (50, -1, 0.1),
        (50, 100, -0.1),
        (50, 100, 1.1),
        (50, 100, float("nan")),
        (50, 100, float("inf"))
    ]
)
def test_invalid_nsga2_parameters(
    population_size,
    generations,
    mutation_rate
):
    with pytest.raises(ValueError):
        nsga2_module.nsga2(
            population_size,
            generations,
            mutation_rate
        )


def test_valid_zero_generations():
    result = nsga2_module.nsga2(
        population_size=10,
        generations=0,
        mutation_rate=0.1
    )

    assert len(result) > 0


def test_invalid_mutation_rate():
    individual = Vacation(0, 7)

    with pytest.raises(ValueError):
        nsga2_module.mutation(individual, -0.5)



def test_elitist_selection_preserves_best_front(monkeypatch):
    first = object()
    second = object()
    third = object()
    fourth = object()

    def fake_sort(population):
        return [
            [first, second],
            [third, fourth]
        ]

    def fake_crowding(front):
        return {
            id(individual): 1.0
            for individual in front
        }

    monkeypatch.setattr(
        nsga2_module,
        "fast_non_dominated_sort",
        fake_sort
    )

    monkeypatch.setattr(
        nsga2_module,
        "crowding_distance",
        fake_crowding
    )

    selected = nsga2_module.select_next_generation(
        [first, second, third, fourth],
        1
    )

    assert len(selected) == 1
    assert selected[0] is first

