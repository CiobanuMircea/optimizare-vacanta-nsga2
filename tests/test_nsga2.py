
from src.vacation import Vacation
from src.fitness import evaluate_vacation, get_objectives


def test_vacation_evaluation():
    vacation = Vacation(destination_index=0, days=7)

    cost, satisfaction = evaluate_vacation(vacation)

    assert cost == 985
    assert satisfaction == 63


def test_objectives():
    vacation = Vacation(destination_index=0, days=7)

    objectives = get_objectives(vacation)

    assert objectives == (985, -63)
