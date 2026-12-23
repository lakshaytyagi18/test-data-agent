import csv
from collections import Counter
from datetime import datetime

from pydantic import ValidationError

from agent import Customer


def read(path):
    try:
        with open(path, newline="") as f:
            return list(csv.DictReader(f))
    except FileNotFoundError:
        return []


def is_valid(row):
    try:
        Customer.model_validate({k: row.get(k) for k in Customer.model_fields})
        return True
    except ValidationError:
        return False


pos = read("customers.csv")
neg = read("negative_cases.csv")
pos_ok = sum(is_valid(r) for r in pos)
neg_caught = sum(not is_valid(r) for r in neg)
breaks = Counter((r.get("breaks") or "unspecified").strip() for r in neg)

lines = [
    "# Test data report",
    f"Generated: {datetime.now():%Y-%m-%d %H:%M}",
    "",
    "## Positive data (customers.csv)",
    f"- Records: {len(pos)}",
    f"- Passed validation: {pos_ok}",
    "",
    "## Negative data (negative_cases.csv)",
    f"- Records: {len(neg)}",
    f"- Correctly rejected by validator: {neg_caught}",
    "",
    "### Rules broken",
]
lines += [f"- {k}: {v}" for k, v in breaks.most_common()]
report = "\n".join(lines)
print(report)
with open("report.md", "w") as f:
    f.write(report + "\n")
