"""Reproduce the source sensitivity check for issues 56 and 57 using only the standard library."""
import csv
import io
import subprocess
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REV = "599535c1cf4c82baf3cd4eeb056c39d5db241c0a"


def rates():
    raw = subprocess.check_output(["git", "show", f"{REV}:data/observations.csv"], cwd=ROOT)
    rows = [r for r in csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
            if r["water"] == "4" and r["source"] != "ext-templedian"]
    for excluded in [None, *sorted({r["source"] for r in rows})]:
        total, new = Counter(), Counter()
        for row in rows:
            if row["source"] == excluded:
                continue
            key = row["species"], int(row["depth"])
            total[key] += int(row["children"])
            new[key] += int(row["new_color"])
        yield {k: new[k] / n for k, n in total.items() if n}


if __name__ == "__main__":
    full, *reduced = rates()
    print("ice minus other, percentage points. Last two columns omit one source at a time.")
    for other, depths in [("violet", [1, 2]), ("ma", [1, 2, 3])]:
        for d in depths:
            values = [100 * (sample["ice", d] - sample[other, d]) for sample in [full, *reduced]]
            print(other, d, f"{values[0]:+.2f}", f"{min(values[1:]):+.2f}", f"{max(values[1:]):+.2f}")
