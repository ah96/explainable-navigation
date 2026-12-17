"""``neh_results``: the recorded results of the publications, recomputed from their files.

Examples::

    neh_results
    neh_results --machine labpc --out outputs/results

It answers: how many explanations, with how much detail and in what time, did
the robot of the ICSR 2023 experiments produce at each extroversion level?

Nothing is simulated here. The numbers come from the recorded files in the
data folder of this package.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from ..results import COLUMNS, MACHINES, REPORTED_MACHINE, aggregate, mean_runtimes, write_rows


def _experiments(machine: str, out: Path, figures: bool) -> None:
    rows = aggregate(machine)
    print(f"ICSR 2023 experiments, machine '{machine}':")
    print("  " + "  ".join(f"{c:>12}" for c in COLUMNS))
    for row in rows:
        print("  " + "  ".join(f"{row[c]:12.2f}" for c in COLUMNS))
    visual, textual = mean_runtimes(rows)
    print(f"  mean runtime: visual {visual:.2f} ms, textual {textual:.2f} ms, "
          f"together {visual + textual:.2f} ms")
    write_rows(out / f"icsr2023_{machine}.csv", rows)
    if figures:
        from ..render import save_evaluation

        save_evaluation(out / f"icsr2023_{machine}", rows)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--machine", default=REPORTED_MACHINE, choices=MACHINES,
                   help="whose recorded experiment runs to aggregate (default: the reported one)")
    p.add_argument("--out", default="outputs/results", help="output folder (default: outputs/results)")
    p.add_argument("--no-figures", action="store_true", help="write the tables only")
    args = p.parse_args(argv)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    _experiments(args.machine, out, not args.no_figures)
    print(f"Tables written under {out}/")
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
