from __future__ import annotations

import argparse
import csv
import math
import sys
import warnings
from pathlib import Path

import matplotlib.pyplot as plt


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

EXAMPLES = [
    {
        "label": "Example 1",
        "manuscript": "Example 1",
        "folder": "Example1_P2",
        "candidates": [
            "Ex1_Example41_P2_FreeFEM_RESULTS.csv",
            "Ex1_Example41_P2_RESULTS.csv",
            "Ex1_P2_FreeFEM_RESULTS.csv",
        ],
        # Expected energy-error reference order for this example.
        "reference_order": 2.0,
        "output": "Example1_P2_EnergyError_loglog.png",
    },
    {
        "label": "Example 2",
        "manuscript": "Example 2",
        "folder": "Example2_P2",
        "candidates": [
            "Ex2_Example43_P2_FreeFEM_RESULTS.csv",
            "Ex2_Example43_P2_RESULTS.csv",
            "Ex2_P2_FreeFEM_RESULTS.csv",
        ],
        "reference_order": 2.0,
        "output": "Example2_P2_EnergyError_loglog.png",
    },
    {
        "label": "Example 3",
        "manuscript": "Example 3",
        "folder": "Example3_P2",
        "candidates": [
            "Ex3_Example46_P2_FreeFEM_RESULTS.csv",
            "Ex3_Example46_P2_RESULTS.csv",
            "Ex3_P2_FreeFEM_RESULTS.csv",
        ],
        "reference_order": 2.0,
        "output": "Example3_P2_EnergyError_loglog.png",
    },
]


# ============================================================
# 2. LOCATE INPUT CSV
# ============================================================

def resolve_csv(results_dir: Path, example: dict) -> Path | None:
    folder = results_dir / example["folder"]

    for filename in example["candidates"]:
        candidate = folder / filename
        if candidate.is_file():
            return candidate

    # Fallback only when exactly one RESULTS CSV exists.
    if folder.is_dir():
        candidates = sorted(folder.glob("*RESULTS*.csv"))
        if len(candidates) == 1:
            warnings.warn(
                f"{example['label']}: expected CSV name not found; "
                f"using {candidates[0].name}."
            )
            return candidates[0]
        if len(candidates) > 1:
            raise ValueError(
                f"Multiple RESULTS CSV files found in {folder}; "
                "please specify the intended filename."
            )

    return None


# ============================================================
# 3. READ h AND ENERGY ERROR
# ============================================================

def read_energy_data(path: Path) -> list[dict[str, float]]:
    rows: list[dict[str, float]] = []

    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames:
            raise ValueError(f"CSV has no header: {path}")

        # Strip possible spaces from CSV headers and row keys.
        original_fieldnames = reader.fieldnames
        normalized_fieldnames = [name.strip() for name in original_fieldnames]
        reader.fieldnames = normalized_fieldnames

        required = {"h", "EnergyError"}
        missing = required.difference(normalized_fieldnames)
        if missing:
            raise ValueError(
                f"{path.name}: missing required columns {sorted(missing)}"
            )

        for raw in reader:
            try:
                normalized_row = {
                    (key.strip() if key is not None else key): value
                    for key, value in raw.items()
                }
                h = float(normalized_row["h"])
                error = float(normalized_row["EnergyError"])
            except (TypeError, ValueError, KeyError):
                continue

            if (
                math.isfinite(h)
                and math.isfinite(error)
                and h > 0
                and error > 0
            ):
                rows.append({"h": h, "EnergyError": error})

    if not rows:
        raise ValueError(f"No valid (h, EnergyError) rows in {path}")

    rows.sort(key=lambda item: item["h"], reverse=True)
    return rows


def reference_order_label(order: float) -> str:
    if math.isclose(order, 1.0):
        return r"$O(h)$"
    if math.isclose(order, 2.0):
        return r"$O(h^2)$"
    return rf"$O(h^{{{order:g}}})$"


# ============================================================
# 4. PLOT ONE EXAMPLE WITH ITS OWN REFERENCE LINE
# ============================================================

def plot_one_example(
    example: dict,
    rows: list[dict[str, float]],
    output_dir: Path,
) -> Path:
    h_values = [row["h"] for row in rows]
    errors = [row["EnergyError"] for row in rows]

    reference_order = float(example["reference_order"])
    if not math.isfinite(reference_order) or reference_order <= 0:
        raise ValueError(
            f"{example['label']}: reference_order must be a positive finite number."
        )

    # Normalize the reference line at this example's coarsest mesh:
    # E_ref(h) = E(h_max) * (h / h_max)^p.
    # This is a visual slope reference, not a fitted convergence result.
    h_max = max(h_values)
    coarsest_index = h_values.index(h_max)
    error_at_coarsest_mesh = errors[coarsest_index]

    reference_h = sorted(h_values)
    reference_error = [
        error_at_coarsest_mesh * (h / h_max) ** reference_order
        for h in reference_h
    ]

    fig, ax = plt.subplots(figsize=(8.0, 6.0))

    ax.loglog(
        h_values,
        errors,
        marker="o",
        markersize=6,
        linewidth=1.8,
        label=f"{example['label']} energy error",
    )

    ax.loglog(
        reference_h,
        reference_error,
        linestyle="--",
        linewidth=1.8,
        label=f"Reference {reference_order_label(reference_order)}",
    )

    ax.set_xlabel(r"Space-time mesh size $h$", fontsize=12)
    ax.set_ylabel(r"Energy error $E_h$", fontsize=12)
    ax.set_title(
        f"{example['label']} (P2)",
        fontsize=14,
    )

    ax.grid(True, which="major", linestyle="--", linewidth=0.7, alpha=0.7)
    ax.grid(True, which="minor", linestyle=":", linewidth=0.5, alpha=0.4)
    ax.legend(loc="best", fontsize=10)

    fig.tight_layout()

    output_path = output_dir / example["output"]
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return output_path


# ============================================================
# 5. MAIN
# ============================================================

def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Create three separate P2 log-log energy-error plots; "
            "each example has its own configurable reference line."
        )
    )
    parser.add_argument(
        "--results-dir",
        type=Path,
        default=BASE_DIR / "Results",
        help=(
            "Root directory containing Example1_P2, Example2_P2 "
            "and Example3_P2."
        ),
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Directory for PNG figures. Default: Results/plots_P2.",
    )
    parser.add_argument(
        "--require-all",
        action="store_true",
        help="Return an error if any of the three P2 CSV files is missing or invalid.",
    )
    args = parser.parse_args()

    results_dir = args.results_dir.expanduser().resolve()
    output_dir = (
        args.output_dir.expanduser().resolve()
        if args.output_dir
        else results_dir / "plots_P2"
    )
    output_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 65)
    print("MOVING-INTERFACE SPACE-TIME FEM")
    print("THREE SEPARATE P2 LOG-LOG ENERGY-ERROR PLOTS")
    print("=" * 65)
    print(f"Results directory: {results_dir}")
    print(f"Output directory : {output_dir}\n")

    created: list[Path] = []
    missing: list[str] = []

    for example in EXAMPLES:
        try:
            csv_path = resolve_csv(results_dir, example)
            if csv_path is None:
                missing.append(example["label"])
                print(
                    f"[MISSING] {example['label']} CSV in "
                    f"{results_dir / example['folder']}"
                )
                continue

            rows = read_energy_data(csv_path)
            output_path = plot_one_example(example, rows, output_dir)
            created.append(output_path)
            print(
                f"[OK] {example['label']} ({example['manuscript']}, P2): "
                f"{len(rows)} mesh levels"
            )
            print(f"     CSV  : {csv_path}")
            print(f"     Plot : {output_path}")
            print(
                f"     Ref. : {reference_order_label(float(example['reference_order']))}\n"
            )

        except (OSError, ValueError) as exc:
            missing.append(example["label"])
            print(f"[ERROR] {example['label']}: {exc}")

    if args.require_all and missing:
        print(
            "\nERROR: One or more examples are missing or invalid: ",
            ", ".join(missing),
        )
        return 2

    print("=" * 65)
    print(f"Created {len(created)} of {len(EXAMPLES)} figures.")
    for path in created:
        print(f"  {path.name}")
    print(f"Output directory: {output_dir}")
    print("Each figure contains one EnergyError curve and its own reference line.")

    return 0 if created else 1


if __name__ == "__main__":
    raise SystemExit(main())
