
import os
import matplotlib.pyplot as plt

from src.fitness import evaluate_vacation
from src.vacation import load_destinations


def plot_pareto_front(pareto_front):
    destinations = load_destinations()

    unique_solutions = {}

    for vacation in pareto_front:
        key = (vacation.destination_index, vacation.days)
        unique_solutions[key] = vacation

    solutions = list(unique_solutions.values())

    if not solutions:
        print("Nu exista solutii pentru afisare.")
        return

    # Pregatirea datelor
    destination_data = {}

    for vacation in solutions:
        cost, satisfaction = evaluate_vacation(vacation)
        name = destinations[vacation.destination_index]["name"]

        if name not in destination_data:
            destination_data[name] = []

        destination_data[name].append(
            (cost, satisfaction)
        )

    # Paleta de culori
    palette = {
        "Budapesta": "#E69F00",
        "Praga": "#56B4E9",
        "Roma": "#009E73",
        "Paris": "#CC79A7",
        "Barcelona": "#D55E00",
        "Viena": "#0072B2"
    }

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 17,
        "axes.labelsize": 11,
        "legend.fontsize": 10
    })

    fig, ax = plt.subplots(figsize=(12, 7))

    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FAFBFD")

    # Unirea punctelor Pareto
    all_points = sorted(
        [
            point
            for points in destination_data.values()
            for point in points
        ],
        key=lambda point: point[0]
    )

    costs = [point[0] for point in all_points]
    satisfactions = [point[1] for point in all_points]

    ax.plot(
        costs,
        satisfactions,
        color="#667085",
        linewidth=1.5,
        linestyle="--",
        alpha=0.45,
        zorder=1
    )

    # Afisarea destinatiilor
    for name, points in destination_data.items():
        points.sort(key=lambda point: point[0])

        x = [point[0] for point in points]
        y = [point[1] for point in points]

        ax.scatter(
            x,
            y,
            s=95,
            color=palette.get(name, "#344054"),
            edgecolors="white",
            linewidths=1.5,
            alpha=0.95,
            label=name,
            zorder=3
        )

    # Titlu
    ax.set_title(
        "Frontul Pareto - Optimizarea vacantelor",
        loc="left",
        pad=22,
        fontweight="bold",
        color="#172B4D"
    )

    ax.text(
        0,
        1.015,
        "Algoritmul NSGA-II | Cost minim si satisfactie maxima",
        transform=ax.transAxes,
        fontsize=9,
        color="#667085"
    )

    # Axe
    ax.set_xlabel(
        "Cost total al vacantei (EUR)  →",
        labelpad=12,
        color="#344054",
        fontweight="medium"
    )

    ax.set_ylabel(
        "Satisfactie turistica  →",
        labelpad=12,
        color="#344054",
        fontweight="medium"
    )

    # Grila discreta
    ax.grid(
        True,
        color="#E4E7EC",
        linewidth=0.8,
        linestyle="-",
        alpha=0.8
    )

    ax.set_axisbelow(True)

    # Eliminarea marginilor inutile
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#D0D5DD")
    ax.spines["bottom"].set_color("#D0D5DD")

    ax.tick_params(colors="#667085")

    # Legenda
    ax.legend(
        title="Destinatie",
        loc="upper left",
        frameon=True,
        facecolor="white",
        edgecolor="#EAECF0",
        framealpha=0.95,
        borderpad=1,
        labelspacing=0.8
    )

    ax.margins(x=0.06, y=0.12)

    fig.tight_layout(pad=2)

    # Salvare
    os.makedirs("results", exist_ok=True)

    fig.savefig(
        "results/pareto_front.png",
        dpi=300,
        bbox_inches="tight",
        facecolor="white"
    )

    plt.show()
