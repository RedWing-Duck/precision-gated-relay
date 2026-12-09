"""Run Tasks 1-3 (and optionally Task 4), then write RESULTS.md."""
import argparse
import time

from . import filters, relay, report, ridge


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gru", action="store_true", help="also train/evaluate the Task 4 GRUs (~25 min)")
    args = ap.parse_args()
    for name, mod in (("Task 1 relay", relay), ("Task 2 filters", filters), ("Task 3 ridge", ridge)):
        t0 = time.time()
        mod.main()
        print(f"{name}: {time.time() - t0:.0f}s")
    if args.gru:
        from . import gru_gate
        gru_gate.main()
    report.main()


if __name__ == "__main__":
    main()
