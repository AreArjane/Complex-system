"""Scientific figures from measured records and an optional Matplotlib stepper."""

from fractions import Fraction
import os
from pathlib import Path
import networkx as nx
import numpy as np
from core.network import AgentNetwork

# Keep font caches local to a writable temporary directory in restricted environments.
os.environ.setdefault("MPLCONFIGDIR", "/tmp/agentic-evolution-matplotlib")


def plot_experiment(rows, trajectories, evolution_rows, search_rows, topologies,
                    output_dir: Path, prefix: str, mode: str):
    # External: Matplotlib and NetworkX render the project's measured network and accuracy figures.
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    label = "LLM agents" if mode == "llm" else "deterministic reference agents"
    colors = {"baseline": "#386cb0", "evolved": "#df6b25"}

    def save(fig, name):
        fig.tight_layout()
        fig.savefig(output_dir / f"{prefix}_{name}.png", dpi=180)
        plt.close(fig)

    # Baseline: draw the fixed ring. Evolved: draw the first selected graph that differs from it.
    baseline_edges = AgentNetwork(topologies["baseline"]).get_edges()
    example = next((run for run in topologies["runs"]
                    if AgentNetwork(run["edges"]).get_edges() != baseline_edges), topologies["runs"][0])
    for name, edges, title in [
        ("baseline_network", topologies["baseline"], "Fixed ring baseline"),
        ("evolved_network", example["edges"], f"Search-selected topology, independent run {example['run'] + 1}")]:
        network = AgentNetwork(edges)
        fig, ax = plt.subplots(figsize=(6, 4.5))
        nx.draw_networkx(network.graph, nx.circular_layout(network.graph), ax=ax,
                         labels={i: chr(65 + i) for i in network.graph}, node_color="#c8dcf0",
                         node_size=1000, font_size=12, width=1.7)
        ax.set_title(f"{title}\n{label}; 6 nodes, 6 edges, density 0.4")
        ax.set_axis_off()
        save(fig, name)

    runs = sorted({row["run"] for row in rows})
    fig, ax = plt.subplots(figsize=(7, 4.5))
    for condition in colors:
        times = sorted({row["iteration"] for row in trajectories})
        matrix = np.asarray([[np.mean([row["accuracy"] for row in trajectories if
                              row["condition"] == condition and row["run"] == run and row["iteration"] == t])
                              for t in times] for run in runs])
        mean = matrix.mean(axis=0)
        sd = matrix.std(axis=0, ddof=1) if len(runs) > 1 else np.zeros(len(times))
        ax.plot(times, mean, "o-", color=colors[condition], label=condition.capitalize())
        if len(runs) > 1:
            ax.fill_between(times, mean - sd, mean + sd, color=colors[condition], alpha=0.16)
    ax.set(xlabel="Simulation iteration", ylabel="Collective reconstruction accuracy",
           ylim=(0, 1.05), xticks=times, title=f"Held-out propagation: {label}\nBands: ±1 SD of independent run means (n={len(runs)})")
    ax.legend()
    save(fig, "accuracy_over_time")

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    for run in runs:
        means = []
        for index, condition in enumerate(colors):
            values = [row["accuracy"] for row in rows if row["run"] == run and row["condition"] == condition]
            mean = float(np.mean(values))
            sd = float(np.std(values, ddof=1)) if len(values) > 1 else 0
            means.append(mean)
            axes[0].errorbar(index + (run - np.mean(runs)) * 0.09, mean, yerr=sd,
                             fmt="o", color=colors[condition], capsize=3, alpha=0.8)
        axes[1].plot([0, 1], means, "o-", alpha=0.7, label=f"Run {run + 1}")
    for ax in axes:
        ax.set(xticks=[0, 1], xticklabels=["Fixed ring", "Evolved"],
               ylabel="Final reconstruction accuracy", ylim=(0, 1.05))
    axes[0].set_title("Each point: one run's task mean\nError bars: ±1 task SD within that run")
    axes[1].set_title(f"Paired independent search means\n{label}")
    axes[1].legend()
    save(fig, "baseline_vs_evolved")

    for name, columns, ylabel in [
        ("evolution_fitness", [("best_fitness", "Best search fitness"), ("average_fitness", "Population mean")], "Search reconstruction fitness"),
        ("population_diversity", [("diversity", "Unique labelled edge lists / population size")], "Population diversity")]:
        fig, ax = plt.subplots(figsize=(7, 4.5))
        generations = sorted({row["generation"] for row in evolution_rows})
        for column, legend in columns:
            matrix = np.asarray([[next(row[column] for row in evolution_rows if row["run"] == run and row["generation"] == generation)
                                  for generation in generations] for run in runs])
            mean = matrix.mean(axis=0)
            line, = ax.plot(generations, mean, "o-", label=legend)
            if len(runs) > 1:
                sd = matrix.std(axis=0, ddof=1)
                ax.fill_between(generations, mean - sd, mean + sd, alpha=0.15, color=line.get_color())
        ax.set(xlabel="Generation (initial population = 0)", ylabel=ylabel, xticks=generations,
               title=f"{label}; bands: ±1 SD across searches", ylim=(-0.03, 1.05))
        ax.legend()
        save(fig, name)

    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.scatter([row["characteristic_path_length"] for row in search_rows],
               [row["fitness"] for row in search_rows], marker="x", color="#777777", alpha=0.5,
               label="Search candidate evaluations (dependent)")
    for condition in colors:
        grouped = [(next(row["characteristic_path_length"] for row in rows if row["run"] == run and row["condition"] == condition),
                    np.mean([row["accuracy"] for row in rows if row["run"] == run and row["condition"] == condition]))
                   for run in runs]
        ax.scatter([x for x, _ in grouped], [y for _, y in grouped], color=colors[condition],
                   s=60, label=f"{condition.capitalize()} held-out run means")
    ax.set(xlabel="Characteristic path length (edges)", ylabel="Final reconstruction accuracy",
           ylim=(0, 1.05), title=f"Path length and reconstruction: {label}\nDescriptive association; no causal fit or significance test")
    ax.legend(fontsize=8)
    save(fig, "path_length_vs_accuracy")


def plot_network_diagnostics(rows: list[dict], destination: Path, mode="llm"):
    """Compare measured fidelity with exact reference scores without fitting a causal model."""
    # External: This project figure puts exact reference fractions beside measured outcome rates.
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    use_measured = all(row["measured_reference_fraction"] is not None for row in rows)
    reference_key = "measured_reference_fraction" if use_measured else "ideal_reference_fraction"
    reference_label = "Deterministic reference" if use_measured else "Ideal reachability (prediction)"
    agent_label = "LLM agents" if mode == "llm" else "Deterministic agents"
    labels = [f"Run {row['run'] + 1}\n{'Ring' if row['condition'] == 'baseline' else 'Selected'}" for row in rows]
    x = np.arange(len(rows))
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    reference = [float(Fraction(row[reference_key])) for row in rows]
    axes[0].bar(x - 0.19, reference, width=0.36, color="#bcc8d3", label=reference_label)
    axes[0].bar(x + 0.19, [row["accuracy_mean"] for row in rows], width=0.36, color="#386cb0",
                yerr=[row["accuracy_task_sd"] or 0 for row in rows], capsize=3, label=agent_label)
    for position, value, row in zip(x, reference, rows):
        axes[0].text(position - 0.19, value + 0.025, row[reference_key], ha="center", fontsize=9)
    axes[0].set(ylabel="Final reconstruction accuracy", title="Structural access and measured reconstruction\nMeasured error bars: ±1 task SD")
    bottom = np.zeros(len(rows))
    for metric, label, color in [("accuracy", "Correct", "#386cb0"),
                                  ("incorrect_rate", "Incorrect", "#df6b25"),
                                  ("missing_rate", "Missing", "#c7c7c7")]:
        values = np.asarray([row[f"{metric}_mean"] for row in rows])
        axes[1].bar(x, values, bottom=bottom, color=color, label=label)
        bottom += values
    axes[1].set(ylabel="Fraction of evaluated fields", title=f"Information fidelity: {agent_label}\nMeans over each run's held-out tasks")
    for ax in axes:
        ax.set(xticks=x, xticklabels=labels, ylim=(0, 1.12))
        ax.legend(loc="lower center", fontsize=8)
    fig.tight_layout()
    destination.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(destination, dpi=180)
    plt.close(fig)


def interactive_simulation(config, scenario, evolved_edges=None):
    """Initialise, observe and update one bounded run using simple GUI controls."""
    import matplotlib.pyplot as plt
    from matplotlib.widgets import Button, RadioButtons
    from agents.llm import LLMClient
    from core.simulation import Simulation

    fig, ax = plt.subplots(figsize=(9, 6))
    fig.subplots_adjust(left=0.30, bottom=0.18)
    topology_controls = RadioButtons(fig.add_axes([0.015, 0.65, 0.24, 0.20]), ["Baseline", "Evolved"])
    mode_controls = RadioButtons(fig.add_axes([0.015, 0.37, 0.24, 0.20]), ["Deterministic", "LLM"])
    step_button = Button(fig.add_axes([0.40, 0.04, 0.20, 0.07]), "Advance one round")
    reset_button = Button(fig.add_axes([0.65, 0.04, 0.18, 0.07]), "Initialise / reset")
    status = fig.text(0.30, 0.13, "", fontsize=9)
    state = {"simulation": None}

    def draw():
        simulation = state["simulation"]
        ax.clear()
        row = simulation.history[-1]
        nx.draw_networkx(simulation.network.graph, nx.circular_layout(simulation.network.graph), ax=ax,
                         labels={i: f"{chr(65+i)}\n{row['individual_accuracy'][i]:.0%}" for i in range(6)},
                         node_color=row["individual_accuracy"], cmap="viridis", vmin=0, vmax=1,
                         node_size=1600, font_color="white")
        ax.set_title(f"{simulation.mode} | iteration {simulation.iteration}/{config.simulation_rounds}\n"
                     f"Collective accuracy: {row['accuracy']:.1%}; messages: {simulation.messages}")
        ax.set_axis_off()
        status.set_text("Node labels and colour show exact-match accuracy (evaluator overlay).")
        fig.canvas.draw_idle()

    def reset(_=None):
        if topology_controls.value_selected == "Evolved" and evolved_edges is None:
            topology_controls.set_active(0)
            status.set_text("Run evolution first and pass its saved --topology-file.")
            fig.canvas.draw_idle()
            return
        mode = "llm" if mode_controls.value_selected == "LLM" else "deterministic"
        # Baseline loads the ring by default. Evolved loads the selected network's saved edges.
        edges = evolved_edges if topology_controls.value_selected == "Evolved" else None
        client = LLMClient(config) if mode == "llm" else None
        state["simulation"] = Simulation(AgentNetwork(edges), scenario, config, mode, client)
        draw()

    def step(_):
        simulation = state["simulation"]
        if simulation.iteration < config.simulation_rounds:
            status.set_text("Computing local decisions…")
            fig.canvas.draw_idle()
            fig.canvas.flush_events()
            simulation.update()
            draw()
        else:
            status.set_text("Round budget exhausted. Initialise to start again.")
            fig.canvas.draw_idle()

    topology_controls.on_clicked(reset)
    mode_controls.on_clicked(reset)
    reset_button.on_clicked(reset)
    step_button.on_clicked(step)
    reset()
    plt.show()
