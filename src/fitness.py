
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

    total_satisfaction = destination["satisfaction"] * days

    return total_cost, total_satisfaction


def get_objectives(vacation: Vacation):
    cost, satisfaction = evaluate_vacation(vacation)

    # NSGA-II va minimiza ambele valori.
    # De aceea transformam satisfactia in valoare negativa.
    return cost, -satisfaction
