"""
Client keyword router implementation (BO Owner).
Classic step-by-step script style without lambda functions.
"""
import argparse
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES_PATH = ROOT / "client" / "keyword_rules.csv"


def get_rule_order(row):
    """Helper for sorting rules by integer order."""
    return int(row["order"])


def load_rules(path=RULES_PATH):
    """Load ordered (queue, compiled_regex) rules from client/keyword_rules.csv."""
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    rows.sort(key=get_rule_order)

    rules = []
    for row in rows:
        pattern = re.compile(row["pattern"], re.IGNORECASE)
        rules.append((row["queue"], pattern))
    return rules


def route_text(text, rules):
    """Return the first matching queue, or HUMAN if no rule matches."""
    if text is None or str(text).strip() == "":
        return "HUMAN"

    text_str = str(text)
    for queue, pattern in rules:
        if pattern.search(text_str):
            return queue
    return "HUMAN"


def predict_file(input_csv, output_csv):
    """Read input CSV (id,text,...) and write predictions CSV (id,queue)."""
    rules = load_rules()
    output_csv.parent.mkdir(parents=True, exist_ok=True)

    with open(input_csv, newline="", encoding="utf-8") as fin:
        rows = list(csv.DictReader(fin))

    with open(output_csv, "w", newline="", encoding="utf-8") as fout:
        writer = csv.writer(fout, lineterminator="\n")
        writer.writerow(["id", "queue"])
        for row in rows:
            pred = route_text(row["text"], rules)
            writer.writerow([row["id"], pred])

    print("Wrote %d predictions to %s" % (len(rows), output_csv))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=ROOT / "data" / "splits" / "val.csv")
    parser.add_argument("--out", type=Path, default=ROOT / "results" / "val" / "keyword.csv")
    args = parser.parse_args()
    predict_file(args.input, args.out)
