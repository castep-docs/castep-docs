"""Plot the CASTEP TDDFT examples with Matplotlib."""

import argparse
import re
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HARTREE_TO_EV = 27.211386245988
BOHR_TO_ANGSTROM = 0.529177210903
GROUP_WIDTH_EV = 0.001


def read_optics(path, count):
    """Read the requested converged roots from the final spectroscopic block."""
    text = path.read_text()
    block = text.rsplit("BEGIN TDDFT Spectroscopic Data\n", 1)[1]
    block = block.split("END TDDFT Spectroscopic Data", 1)[0]
    rows = block.splitlines()[1 : count + 1]
    energies = []
    weights = []
    if len(rows) != count:
        raise ValueError(f"{path} has fewer than {count} states")
    for row in rows:
        state, energy, _, converged = row.split(maxsplit=4)[:4]
        if converged != "Yes":
            raise ValueError(f"State {state} in {path} did not converge")
        components = re.findall(r"\(\s*(\S+)\s+([^\s)]+)\s*\)", row)
        if len(components) != 3:
            raise ValueError(f"State {state} in {path} is missing transition dipoles")
        energies.append(float(energy))
        weights.append(float(energy) * sum(
            float(real)**2 + float(imaginary)**2 for real, imaginary in components
        ))
    return np.array(energies), np.array(weights)


def group_nearby_roots(energy, weight):
    """Sum optical weights of roots within 1 meV of each group's lowest root."""
    indices = np.argsort(energy)
    energy, weight = energy[indices], weight[indices]
    grouped_energies = []
    grouped_weights = []
    start = 0
    while start < len(energy):
        end = np.searchsorted(energy, energy[start] + GROUP_WIDTH_EV, side="right")
        grouped_energies.append(energy[start:end].mean())
        grouped_weights.append(weight[start:end].sum())
        start = end
    return np.array(grouped_energies), np.array(grouped_weights)


def plot_optics(cases, destination):
    fig, axes = plt.subplots(3, 1, figsize=(7.2, 6.0), layout="constrained")
    for ax, (label, path, count) in zip(axes, cases):
        energy, weight = read_optics(path, count)
        energy, weight = group_nearby_roots(energy, weight)
        weight /= weight.max()
        ax.vlines(energy, 0, weight, color="#156783", linewidth=2)
        ax.scatter(energy, np.zeros_like(energy), color="#204754", s=12, zorder=3)
        ax.set(title=label, ylim=(-0.05, 1.14), yticks=[0, 0.5, 1])
        ax.set_xlim(energy.min() - 0.25, energy.max() + 0.25)
        ax.spines[["right", "top"]].set_visible(False)
        ax.grid(axis="y", alpha=0.22)
    axes[-1].set_xlabel("Excitation energy (eV)")
    fig.supylabel("Relative oscillator weight")
    fig.savefig(destination, dpi=180)
    plt.close(fig)


def read_relaxation(path):
    """Read the selected-state energy, bond length and max force from .geom."""
    text = path.read_text().split("END header", 1)[1]
    structures = re.split(r"[^\n]*<-- c\s*\n", text)[1:]
    steps = []
    for structure in structures:
        energy = next(float(row.split()[0]) for row in structure.splitlines() if "<-- E" in row)
        positions = np.array([
            [float(x) for x in row.split()[2:5]]
            for row in structure.splitlines() if "<-- R" in row
        ])
        forces = np.array([
            [float(x) for x in row.split()[2:5]]
            for row in structure.splitlines() if "<-- F" in row
        ])
        if positions.shape != (2, 3) or forces.shape != (2, 3):
            raise ValueError(f"{path} must contain two-atom geometry frames")
        distance = np.linalg.norm(positions[1] - positions[0])
        force = np.linalg.norm(forces, axis=1).max()
        steps.append((energy, distance, force))
    if not steps:
        raise ValueError(f"No geometry frames found in {path}")
    return np.array(steps).T


def plot_relaxation(path, destination):
    energy, distance, force = read_relaxation(path)
    step = np.arange(len(energy))
    energy = (energy - energy[0]) * HARTREE_TO_EV * 1000
    distance *= BOHR_TO_ANGSTROM
    force *= HARTREE_TO_EV / BOHR_TO_ANGSTROM

    fig, axes = plt.subplots(1, 3, figsize=(9.0, 3.1), layout="constrained")
    for ax, values, label in zip(
        axes,
        (distance, energy, force),
        ("N–N bond length (Å)", "Energy change (meV)", "Maximum force (eV/Å)"),
    ):
        ax.plot(step, values, "o-", color="#156783")
        ax.set(xlabel="Optimisation step", ylabel=label)
        ax.set_xticks(step)
        ax.grid(axis="y", alpha=0.22)
        ax.spines[["right", "top"]].set_visible(False)
    axes[2].set_yscale("log")
    fig.savefig(destination, dpi=180)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gaas", type=Path, help="GaAs at L optics .tddft")
    parser.add_argument("silicon", type=Path, help="Si at Γ optics .tddft")
    parser.add_argument("nitrogen", type=Path, help="N₂ at Γ optics .tddft")
    parser.add_argument("relaxation", type=Path, help="N₂ selected-state .geom")
    parser.add_argument("--output-dir", type=Path, default=Path("."))
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    cases = [
        ("GaAs at L", args.gaas, 8),
        ("Si at Γ", args.silicon, 8),
        ("N₂ at Γ", args.nitrogen, 10),
    ]
    plot_optics(cases, args.output_dir / "optical-transitions.png")
    plot_relaxation(args.relaxation, args.output_dir / "nitrogen-relaxation.png")


if __name__ == "__main__":
    main()
