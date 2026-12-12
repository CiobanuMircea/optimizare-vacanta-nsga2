
from src.nsga2 import nsga2
from src.vacation import load_destinations
from src.fitness import evaluate_vacation, filter_by_budget
from src.visualization import plot_pareto_front


def main():
    print("OPTIMIZAREA UNEI VACANTE CU NSGA-II")
    print("-" * 50)

    try:
        budget = float(input("Introdu bugetul maxim (EUR): "))

        if budget <= 0:
            print("Bugetul trebuie sa fie pozitiv.")
            return

    except ValueError:
        print("Introdu o valoare numerica valida.")
        return

    destinations = load_destinations()

    pareto_front = nsga2(
        population_size=50,
        generations=100,
        mutation_rate=0.1
    )

    affordable = filter_by_budget(pareto_front, budget)

    print("\nSOLUTIILE PARETO:\n")

    for index, vacation in enumerate(pareto_front, start=1):
        destination = destinations[vacation.destination_index]
        cost, satisfaction = evaluate_vacation(vacation)

        print(
            f"{index}. {destination['name']} - "
            f"{vacation.days} zile | "
            f"{cost} EUR | "
            f"{satisfaction} puncte"
        )

    print("\nVACANTE CARE SE INCADREAZA IN BUGET:\n")

    if not affordable:
        print("Nu exista solutii Pareto in bugetul introdus.")
    else:
        for vacation in affordable:
            destination = destinations[vacation.destination_index]
            cost, satisfaction = evaluate_vacation(vacation)

            print(
                f"{destination['name']} - {vacation.days} zile | "
                f"{cost} EUR | {satisfaction} puncte"
            )

    print(f"\nTotal solutii Pareto: {len(pareto_front)}")
    print(f"Solutii in buget: {len(affordable)}")

    plot_pareto_front(pareto_front)


if __name__ == "__main__":
    main()
