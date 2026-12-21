import csv
import json
import sys

from pydantic import ValidationError

from agent import Customer, call_llm, clean

PROMPT = """Generate {n} INVALID customer records for negative testing.
Return ONLY a JSON array of objects with fields: name, age, phone, email,
city, status, plus "breaks": a short note naming the one rule it breaks.
Each record must break exactly one rule: age outside 18-90, phone not 10
digits starting with 6-9, email missing @ or domain, empty name, or status
not one of Pending, In Progress, Ready. All other fields must stay valid."""


def run(n):
    text = call_llm([{"role": "user", "content": PROMPT.format(n=n)}])
    try:
        rows = json.loads(clean(text))
    except json.JSONDecodeError:
        print("Could not parse the AI output. Run again.")
        return []
    confirmed = []
    for row in rows:
        note = row.pop("breaks", "")
        try:
            Customer.model_validate(row)
            print("Dropped (actually valid):", row)
        except ValidationError:
            row["breaks"] = note
            confirmed.append(row)
    return confirmed


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    data = run(n)
    fields = list(Customer.model_fields.keys()) + ["breaks"]
    with open("negative_cases.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore", restval="")
        writer.writeheader()
        writer.writerows(data)
    print(f"Saved {len(data)} confirmed invalid records to negative_cases.csv")
