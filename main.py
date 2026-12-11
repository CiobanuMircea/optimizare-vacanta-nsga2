
from src.nsga2 import nsga2
from src.vacation import load_destinations
from src.fitness import evaluate_vacation


def main():
    print("OPTIMIZAREA UNEI VACANTE CU NSGA-II")
    print("-" * 50)

    destinations = load_destinations()

    pareto_front = nsga2(
        population_size=50,
        generations=100,
        mutation_rate=0.1
    )

    print("\nSOLUTIILE OPTIME GASITE:\n")

    for index, vacation in enumerate(pareto_front, start=1):
        destination = destinations[vacation.destination_index]
        cost, satisfaction = evaluate_vacation(vacation)

        print(f"Solutia {index}:")
        print(f"  Destinatie: {destination['name']}")
        print(f"  Durata: {vacation.days} zile")
        print(f"  Cost total: {cost} EUR")
        print(f"  Satisfactie: {satisfaction} puncte")
        print("-" * 30)

    print(f"\nTotal solutii Pareto: {len(pareto_front)}")


if __name__ == "__main__":
    main()
