
import csv
from collections import Counter
from pathlib import Path
from io import StringIO

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "threat_training.csv"

CATEGORIES = [
    "threat",
    "harassment",
    "blackmail",
    "stalking",
    "impersonation",
    "privacy_violation",
    "normal",
]


def audit_dataset():
    if not DATA_FILE.exists():
        print("ERROR: Dataset file not found:", DATA_FILE)
        return

    with open(DATA_FILE, "r", encoding="utf-8-sig") as file:
        content = file.read()

    # Ignore blank lines before reading CSV
    content = "\n".join(
        line for line in content.splitlines() if line.strip()
    )

    reader = csv.DictReader(StringIO(content))

    if reader.fieldnames != ["message", "labels"]:
        print("ERROR: Expected columns: message, labels")
        print("Found:", reader.fieldnames)
        return

    label_counts = Counter()
    messages = []
    invalid_rows = []

    for row_number, row in enumerate(reader, start=2):
        message = (row.get("message") or "").strip()
        labels = (row.get("labels") or "").strip()

        if not message or not labels:
            invalid_rows.append(row_number)
            continue

        messages.append(message.lower())

        for label in labels.split("|"):
            label = label.strip()
            if label in CATEGORIES:
                label_counts[label] += 1
            else:
                invalid_rows.append(row_number)

    print("\n========== NARIRAKSHA DATASET AUDIT ==========")
    print("Total valid records:", len(messages))
    print("Duplicate messages:", len(messages) - len(set(messages)))
    print("Invalid rows:", invalid_rows or "None")

    print("\nCATEGORY DISTRIBUTION:")
    for category in CATEGORIES:
        print(f"{category:20} : {label_counts[category]}")

    print("\nAudit completed.")


if __name__ == "__main__":
    audit_dataset()
