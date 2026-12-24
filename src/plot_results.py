"""Aggregate CSV metrics into a LaTeX summary table and optional PDF figure."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any


def load_summary(csv_path: Path) -> list[dict[str, Any]]:
    with csv_path.open("r", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def write_latex_table(rows: list[dict[str, Any]], out_tex: Path) -> None:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        grouped.setdefault(row["baseline"], []).append(row)

    lines = [
        "% Auto-generated from data/results/summary_metrics.csv",
        "\\begin{table}[t]",
        "\\centering",
        "\\caption{Synthetic 100-node benchmark summary across seeds and stress regimes.}",
        "\\label{tab:benchmark_summary}",
        "\\begin{tabular}{lccc}",
        "\\hline",
        "Baseline & Verified Rate & Mean Latency (ms) & Total Cost (USD) \\\\",
        "\\hline",
    ]
    for baseline in sorted(grouped):
        items = grouped[baseline]
        vr = sum(float(r["verified_rate"]) for r in items) / len(items)
        lat = sum(float(r["mean_latency_ms"]) for r in items) / len(items)
        cost = sum(float(r["total_cost_usd"]) for r in items) / len(items)
        lines.append(f"{baseline} & {vr:.3f} & {lat:.1f} & {cost:.4f} \\\\")
    lines.extend(["\\hline", "\\end{tabular}", "\\end{table}"])

    out_tex.parent.mkdir(parents=True, exist_ok=True)
    out_tex.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    csv_path = Path("data/results/summary_metrics.csv")
    if not csv_path.exists():
        raise FileNotFoundError(f"Missing summary CSV: {csv_path}")
    rows = load_summary(csv_path)
    write_latex_table(rows, Path("paper/generated_summary_table.tex"))


if __name__ == "__main__":
    main()
