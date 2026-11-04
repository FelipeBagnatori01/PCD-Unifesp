#!/usr/bin/env python3
"""Generate the article plots from one or more OpenMP result CSV files.

Usage examples:
  python3 scripts/plot_results.py --csv resultados.csv --outdir figuras
  python3 scripts/plot_results.py \
      --csv resultados_macos.csv resultados_windows.csv resultados_wsl.csv \
      --labels macOS Windows WSL2 --outdir figuras

Each CSV must contain the columns produced by primes_omp_macos.c, including:
  schedule, chunk, threads_pedidas, wall_time_s, imbalance_ratio

The script recomputes the baseline from the minimum wall time among parallel
runs with one requested thread for each input environment. This avoids relying
on the speedup columns previously written to the CSV.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Iterable

import matplotlib.pyplot as plt
import pandas as pd

SCHEDULES = ["static", "dynamic", "guided"]
COLORS = {"static": "#4472C4", "dynamic": "#ED7D31", "guided": "#70AD47"}
MARKERS = {"static": "o", "dynamic": "s", "guided": "^"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", nargs="+", required=True, type=Path,
                        help="one CSV per environment")
    parser.add_argument("--labels", nargs="+",
                        help="environment labels, one per CSV")
    parser.add_argument("--outdir", type=Path, default=Path("figuras"),
                        help="directory for PNG files (default: figuras)")
    parser.add_argument("--threads", type=int, default=None,
                        help="thread count for chunk plot; defaults to the largest common value")
    parser.add_argument("--dpi", type=int, default=220)
    return parser.parse_args()


def load_data(paths: Iterable[Path], labels: list[str] | None) -> pd.DataFrame:
    paths = list(paths)
    if labels is not None and len(labels) != len(paths):
        raise SystemExit("--labels deve ter exatamente um rótulo por CSV")

    frames = []
    for index, path in enumerate(paths):
        if not path.exists():
            raise SystemExit(f"CSV não encontrado: {path}")
        frame = pd.read_csv(path)
        required = {"schedule", "chunk", "threads_pedidas",
                    "wall_time_s", "imbalance_ratio"}
        missing = required - set(frame.columns)
        if missing:
            raise SystemExit(f"{path}: colunas ausentes: {', '.join(sorted(missing))}")
        label = labels[index] if labels else path.stem
        frame["machine"] = label
        frames.append(frame)

    data = pd.concat(frames, ignore_index=True)
    data["schedule"] = data["schedule"].astype(str).str.lower()
    data = data[data["schedule"].isin(SCHEDULES)].copy()
    data["threads_pedidas"] = pd.to_numeric(data["threads_pedidas"], errors="coerce")
    data["chunk"] = pd.to_numeric(data["chunk"], errors="coerce")
    data["wall_time_s"] = pd.to_numeric(data["wall_time_s"], errors="coerce")
    data["imbalance_ratio"] = pd.to_numeric(data["imbalance_ratio"], errors="coerce")
    data = data.dropna(subset=["threads_pedidas", "chunk", "wall_time_s"])
    if data.empty:
        raise SystemExit("Nenhuma linha static/dynamic/guided válida foi encontrada")

    # Baseline operational used by the article: fastest parallel run at one thread.
    baselines = (
        data[data["threads_pedidas"] == 1]
        .groupby("machine")["wall_time_s"]
        .min()
        .rename("T1")
    )
    data = data.join(baselines, on="machine")
    if data["T1"].isna().any():
        missing = sorted(data.loc[data["T1"].isna(), "machine"].unique())
        raise SystemExit("Não há baseline de uma thread para: " + ", ".join(missing))
    data["speedup_calc"] = data["T1"] / data["wall_time_s"]
    data["efficiency_calc"] = data["speedup_calc"] / data["threads_pedidas"]
    return data


def mean_by(data: pd.DataFrame, *keys: str) -> pd.DataFrame:
    return (data.groupby(list(keys), as_index=False)
            .agg(wall_time_s=("wall_time_s", "mean"),
                 speedup=("speedup_calc", "mean"),
                 efficiency=("efficiency_calc", "mean"),
                 imbalance=("imbalance_ratio", "mean")))


def save(fig: plt.Figure, path: Path, dpi: int) -> None:
    fig.tight_layout()
    fig.savefig(path, dpi=dpi, bbox_inches="tight")
    plt.close(fig)


def plot_time(data: pd.DataFrame, out: Path, dpi: int) -> None:
    summary = mean_by(data, "machine", "schedule", "threads_pedidas")
    machines = list(summary["machine"].drop_duplicates())
    fig, axes = plt.subplots(1, len(machines), figsize=(4.2 * len(machines), 3.1), squeeze=False)
    for ax, machine in zip(axes[0], machines):
        part = summary[summary["machine"] == machine]
        for schedule in SCHEDULES:
            curve = part[part["schedule"] == schedule].sort_values("threads_pedidas")
            ax.plot(curve["threads_pedidas"], curve["wall_time_s"],
                    marker=MARKERS[schedule], color=COLORS[schedule], label=schedule)
        ax.set_title(machine)
        ax.set_xlabel("Threads")
        ax.set_ylabel("Tempo (s)")
        ax.set_yscale("log")
        ax.grid(True, alpha=.25)
    axes[0][0].legend(fontsize=8)
    save(fig, out / "c_tempo.png", dpi)


def plot_speedup(data: pd.DataFrame, out: Path, dpi: int) -> None:
    summary = mean_by(data, "machine", "schedule", "threads_pedidas")
    machines = list(summary["machine"].drop_duplicates())
    fig, axes = plt.subplots(1, len(machines), figsize=(4.2 * len(machines), 3.1), squeeze=False)
    for ax, machine in zip(axes[0], machines):
        part = summary[summary["machine"] == machine]
        max_threads = int(part["threads_pedidas"].max())
        ax.plot([1, max_threads], [1, max_threads], "--", color="0.65", label="ideal")
        for schedule in SCHEDULES:
            curve = part[part["schedule"] == schedule].sort_values("threads_pedidas")
            ax.plot(curve["threads_pedidas"], curve["speedup"],
                    marker=MARKERS[schedule], color=COLORS[schedule], label=schedule)
        ax.set_title(machine)
        ax.set_xlabel("Threads")
        ax.set_ylabel("Speedup")
        ax.grid(True, alpha=.25)
    axes[0][0].legend(fontsize=8)
    save(fig, out / "c_speedup.png", dpi)


def plot_efficiency(data: pd.DataFrame, out: Path, dpi: int) -> None:
    summary = mean_by(data, "machine", "schedule", "threads_pedidas")
    machines = list(summary["machine"].drop_duplicates())
    fig, axes = plt.subplots(1, len(machines), figsize=(4.2 * len(machines), 3.1), squeeze=False)
    for ax, machine in zip(axes[0], machines):
        part = summary[summary["machine"] == machine]
        for schedule in SCHEDULES:
            curve = part[part["schedule"] == schedule].sort_values("threads_pedidas")
            ax.plot(curve["threads_pedidas"], curve["efficiency"],
                    marker=MARKERS[schedule], color=COLORS[schedule], label=schedule)
        ax.axhline(1, linestyle="--", color="0.65", linewidth=0.8)
        ax.set_title(machine)
        ax.set_xlabel("Threads")
        ax.set_ylabel("Eficiência")
        ax.set_ylim(bottom=0)
        ax.grid(True, alpha=.25)
    axes[0][0].legend(fontsize=8)
    save(fig, out / "c_eficiencia.png", dpi)


def plot_imbalance(data: pd.DataFrame, out: Path, dpi: int) -> None:
    summary = mean_by(data, "machine", "schedule", "threads_pedidas")
    machines = list(summary["machine"].drop_duplicates())
    fig, axes = plt.subplots(1, len(machines), figsize=(4.2 * len(machines), 3.1), squeeze=False)
    for ax, machine in zip(axes[0], machines):
        part = summary[summary["machine"] == machine]
        for schedule in SCHEDULES:
            curve = part[part["schedule"] == schedule].sort_values("threads_pedidas")
            ax.plot(curve["threads_pedidas"], curve["imbalance"],
                    marker=MARKERS[schedule], color=COLORS[schedule], label=schedule)
        ax.set_title(machine)
        ax.set_xlabel("Threads")
        ax.set_ylabel("Razão de desbalanceamento")
        ax.set_ylim(bottom=0)
        ax.grid(True, alpha=.25)
    axes[0][0].legend(fontsize=8)
    save(fig, out / "c_imbalance.png", dpi)


def plot_chunk(data: pd.DataFrame, out: Path, dpi: int, requested_threads: int | None) -> None:
    available = sorted(data["threads_pedidas"].unique())
    threads = requested_threads if requested_threads in available else max(available)
    chunk_summary = mean_by(data[data["threads_pedidas"] == threads],
                            "machine", "schedule", "chunk")
    machines = list(chunk_summary["machine"].drop_duplicates())

    # Figure 5(a): efficiency by chunk size.
    fig, ax = plt.subplots(figsize=(4.1, 3.1))
    for machine in machines:
        part = chunk_summary[chunk_summary["machine"] == machine]
        for schedule in SCHEDULES:
            curve = part[part["schedule"] == schedule].sort_values("chunk")
            label = f"{machine} - {schedule}" if len(machines) > 1 else schedule
            ax.plot(curve["chunk"], curve["efficiency"], marker=MARKERS[schedule],
                    color=COLORS[schedule], label=label)
    ax.set_xlabel("Chunk size")
    ax.set_ylabel("Eficiência")
    ax.set_title(f"{threads} threads")
    ax.set_xscale("symlog", linthresh=1)
    ax.grid(True, alpha=.25)
    ax.legend(fontsize=7)
    save(fig, out / "c_chunk.png", dpi)

    # Figure 5(b): mean imbalance by policy and environment.
    bar = mean_by(data[data["threads_pedidas"] == threads], "machine", "schedule")
    pivot = bar.pivot(index="machine", columns="schedule", values="imbalance").reindex(columns=SCHEDULES)
    fig, ax = plt.subplots(figsize=(4.1, 3.1))
    pivot.plot(kind="bar", ax=ax, color=[COLORS[s] for s in SCHEDULES], width=.75)
    ax.set_xlabel("")
    ax.set_ylabel("Razão de desbalanceamento")
    ax.set_title(f"{threads} threads")
    ax.grid(axis="y", alpha=.25)
    ax.legend(title="Política", fontsize=7)
    save(fig, out / "c_barras.png", dpi)


def main() -> None:
    args = parse_args()
    args.outdir.mkdir(parents=True, exist_ok=True)
    data = load_data(args.csv, args.labels)
    plot_time(data, args.outdir, args.dpi)
    plot_speedup(data, args.outdir, args.dpi)
    plot_efficiency(data, args.outdir, args.dpi)
    plot_imbalance(data, args.outdir, args.dpi)
    plot_chunk(data, args.outdir, args.dpi, args.threads)
    print(f"Gráficos gerados em: {args.outdir.resolve()}")


if __name__ == "__main__":
    main()
