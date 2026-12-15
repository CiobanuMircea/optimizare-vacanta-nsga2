#aici evaluam calitatea unei vacante
from src.vacation import Vacation, load_destinations



def evaluate_vacation(vacation: Vacation):
    destinations = load_destinations()
    destination = destinations[vacation.destination_index]
    days = vacation.days
    total_cost = (
        destination["transport"]
        + days * (
            destination["accommodation_per_night"]
            + destination["activities_per_day"]
        )
    )
    rating = destination["satisfaction"]
    total_satisfaction = (
        rating * days - 0.2 * (days - 1) ** 2 #scade satisfactie pe masura ce vacanta e mai lung
    )
    return total_cost, round(total_satisfaction, 2)



def get_objectives(vacation: Vacation):
    cost, satisfaction = evaluate_vacation(vacation)

    # NSGA-II va minimiza ambele valori.
    # De aceea transformam satisfactia in valoare negativa.
    return cost, -satisfaction


def filter_by_budget(pareto_front, budget):
    affordable_vacations = []

    for vacation in pareto_front:
        cost, satisfaction = evaluate_vacation(vacation)

        if cost <= budget:
            affordable_vacations.append(vacation)

    return affordable_vacations
