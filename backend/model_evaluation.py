
from pathlib import Path
import csv
import json
from io import StringIO

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)

from sklearn.preprocessing import MultiLabelBinarizer
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.multiclass import OneVsRestClassifier
from sklearn.linear_model import LogisticRegression

from nlp_engine import load_training_data, CATEGORIES


BASE_DIR = Path(__file__).resolve().parent.parent
TEST_FILE = BASE_DIR / "data" / "independent_test.csv"


def load_test_data():

    if not TEST_FILE.exists():
        raise FileNotFoundError(
            f"Test dataset not found: {TEST_FILE}"
        )

    with TEST_FILE.open(
        "r",
        encoding="utf-8-sig"
    ) as file:
        content = file.read()

    # Remove blank lines, including before CSV header
    content = "\n".join(
        line for line in content.splitlines()
        if line.strip()
    )

    reader = csv.DictReader(StringIO(content))

    if reader.fieldnames != ["message", "labels"]:
        raise ValueError(
            f"Expected message,labels headers. Found: {reader.fieldnames}"
        )

    messages = []
    labels = []

    for row in reader:

        message = (row.get("message") or "").strip()
        label_text = (row.get("labels") or "").strip()

        if not message or not label_text:
            continue

        sample_labels = [
            label.strip()
            for label in label_text.split("|")
        ]

        invalid_labels = [
            label for label in sample_labels
            if label not in CATEGORIES
        ]

        if invalid_labels:
            raise ValueError(
                f"Invalid labels found: {invalid_labels}"
            )

        messages.append(message)
        labels.append(sample_labels)

    if len(messages) < 10:
        raise ValueError(
            "Test dataset must contain at least 10 valid samples."
        )

    return messages, labels


def evaluate_model():

    train_messages, train_labels = load_training_data()
    test_messages, test_labels = load_test_data()

    if len(train_messages) < 10:
        raise ValueError("Not enough training samples.")

    mlb = MultiLabelBinarizer(classes=CATEGORIES)

    y_train = mlb.fit_transform(train_labels)
    y_test = mlb.transform(test_labels)

    pipeline = Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                analyzer="char",
                ngram_range=(2, 5),
                max_features=20000,
                sublinear_tf=True
            )
        ),
        (
            "classifier",
            OneVsRestClassifier(
                LogisticRegression(
                    max_iter=1000,
                    class_weight="balanced"
                )
            )
        )
    ])

    pipeline.fit(train_messages, y_train)

    predictions = pipeline.predict(test_messages)

    accuracy = accuracy_score(y_test, predictions)

    precision = precision_score(
        y_test,
        predictions,
        average="micro",
        zero_division=0
    )

    recall = recall_score(
        y_test,
        predictions,
        average="micro",
        zero_division=0
    )

    f1 = f1_score(
        y_test,
        predictions,
        average="micro",
        zero_division=0
    )

    report = classification_report(
        y_test,
        predictions,
        target_names=mlb.classes_,
        zero_division=0,
        output_dict=True
    )

    matrix = confusion_matrix(
        y_test.ravel(),
        predictions.ravel()
    )

    results = {
        "evaluation_type": "Independent fixed test dataset",
        "training_samples": len(train_messages),
        "evaluation_samples": len(test_messages),
        "accuracy": round(float(accuracy), 4),
        "precision_micro": round(float(precision), 4),
        "recall_micro": round(float(recall), 4),
        "f1_micro": round(float(f1), 4),
        "classification_report": report,
        "confusion_matrix": matrix.tolist(),
        "note": (
            "Experimental evaluation on a small independent test dataset. "
            "Not a measure of real-world detection reliability."
        )
    }

    output_dir = BASE_DIR / "reports"
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / "model_evaluation.json"

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)

    return results


if __name__ == "__main__":
    print(json.dumps(evaluate_model(), indent=4))
