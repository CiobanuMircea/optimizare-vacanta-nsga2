
import matplotlib.pyplot as plt

from src.fitness import evaluate_vacation
from src.vacation import load_destinations


def plot_pareto_front(pareto_front):
    destinations = load_destinations()

    # Eliminam solutiile duplicate
    unique_solutions = {}

    for vacation in pareto_front:
        key = (vacation.destination_index, vacation.days)
        unique_solutions[key] = vacation

    solutions = list(unique_solutions.values())

    costs = []
    satisfactions = []
    labels = []

    for vacation in solutions:
        cost, satisfaction = evaluate_vacation(vacation)

        destination = destinations[vacation.destination_index]

        costs.append(cost)
        satisfactions.append(satisfaction)
        labels.append(
            f"{destination['name']} ({vacation.days} zile)"
        )

    plt.figure(figsize=(12, 7))

    plt.scatter(
        costs,
        satisfactions,
        s=90,
        alpha=0.8
    )

    for i, label in enumerate(labels):
        plt.annotate(
            label,
            (costs[i], satisfactions[i]),
            xytext=(5, 6),
            textcoords="offset points",
            fontsize=8
        )

    plt.title("Frontul Pareto - Optimizarea unei vacante cu NSGA-II")
    plt.xlabel("Cost total (EUR) - minimizare")
    plt.ylabel("Satisfactie turistica - maximizare")
    plt.grid(True, linestyle="--", alpha=0.5)

    plt.tight_layout()
    plt.savefig("results/pareto_front.png", dpi=300)
    plt.show()
