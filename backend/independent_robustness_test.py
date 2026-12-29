
import csv
import json
from pathlib import Path
from io import StringIO

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)

from nlp_engine import predict_message, CATEGORIES
from detector import detect_threats


BASE_DIR = Path(__file__).resolve().parent.parent
TEST_FILE = BASE_DIR / "data" / "independent_test.csv"
REPORT_DIR = BASE_DIR / "reports"


def load_robustness_data():

    if not TEST_FILE.exists():
        raise FileNotFoundError(
            f"Robustness dataset not found: {TEST_FILE}"
        )

    with TEST_FILE.open("r", encoding="utf-8-sig") as file:
        content = file.read()

    content = "\n".join(
        line for line in content.splitlines()
        if line.strip()
    )

    reader = csv.DictReader(StringIO(content))

    if reader.fieldnames != ["message", "labels"]:
        raise ValueError(
            f"Invalid CSV headers: {reader.fieldnames}"
        )

    messages = []
    labels = []

    for row in reader:
        message = (row.get("message") or "").strip()
        label = (row.get("labels") or "").strip()

        if not message or label not in CATEGORIES:
            raise ValueError(
                f"Invalid test record: {row}"
            )

        messages.append(message)
        labels.append(label)

    if not messages:
        raise ValueError("Robustness dataset is empty.")

    return messages, labels


def get_valid_category(categories):

    if isinstance(categories, str):
        categories = [categories]

    if not isinstance(categories, list):
        return None

    valid = [
        category
        for category in categories
        if category in CATEGORIES and category != "normal"
    ]

    return valid[0] if valid else None


def get_ml_prediction(message):

    result = predict_message(message)

    if not isinstance(result, dict):
        raise ValueError("Unexpected ML prediction response.")

    return get_valid_category(result.get("categories", [])) or "normal"


def get_rule_prediction(message):

    result = detect_threats(message)

    if not isinstance(result, dict):
        raise ValueError("Unexpected rule detector response.")

    return get_valid_category(result.get("categories", [])) or "normal"


def get_combined_prediction(ml_prediction, rule_prediction):

    # ML prediction gets priority.
    # Rule-based detection acts as a fallback when ML predicts normal.
    if ml_prediction != "normal":
        return ml_prediction

    if rule_prediction != "normal":
        return rule_prediction

    return "normal"


def calculate_metrics(actual_labels, predicted_labels):

    accuracy = accuracy_score(
        actual_labels,
        predicted_labels
    )

    precision = precision_score(
        actual_labels,
        predicted_labels,
        labels=CATEGORIES,
        average="micro",
        zero_division=0
    )

    recall = recall_score(
        actual_labels,
        predicted_labels,
        labels=CATEGORIES,
        average="micro",
        zero_division=0
    )

    f1 = f1_score(
        actual_labels,
        predicted_labels,
        labels=CATEGORIES,
        average="micro",
        zero_division=0
    )

    report = classification_report(
        actual_labels,
        predicted_labels,
        labels=CATEGORIES,
        target_names=CATEGORIES,
        zero_division=0,
        output_dict=True
    )

    matrix = confusion_matrix(
        actual_labels,
        predicted_labels,
        labels=CATEGORIES
    )

    errors = []

    for index, (actual, predicted) in enumerate(
        zip(actual_labels, predicted_labels)
    ):
        if actual != predicted:
            errors.append(index)

    return {
        "accuracy": round(float(accuracy), 4),
        "precision_micro": round(float(precision), 4),
        "recall_micro": round(float(recall), 4),
        "f1_micro": round(float(f1), 4),
        "classification_report": report,
        "confusion_matrix": matrix.tolist(),
        "misclassified_count": len(errors),
        "misclassified_indices": errors
    }


def run_robustness_test():

    messages, actual_labels = load_robustness_data()

    ml_predictions = []
    rule_predictions = []
    combined_predictions = []

    prediction_details = []

    for message in messages:

        ml_prediction = get_ml_prediction(message)
        rule_prediction = get_rule_prediction(message)

        combined_prediction = get_combined_prediction(
            ml_prediction,
            rule_prediction
        )

        ml_predictions.append(ml_prediction)
        rule_predictions.append(rule_prediction)
        combined_predictions.append(combined_prediction)

        prediction_details.append({
            "message": message,
            "ml_prediction": ml_prediction,
            "rule_prediction": rule_prediction,
            "combined_prediction": combined_prediction
        })

    ml_metrics = calculate_metrics(
        actual_labels,
        ml_predictions
    )

    rule_metrics = calculate_metrics(
        actual_labels,
        rule_predictions
    )

    combined_metrics = calculate_metrics(
        actual_labels,
        combined_predictions
    )

    combined_errors = []

    for index, (actual, predicted) in enumerate(
        zip(actual_labels, combined_predictions)
    ):
        if actual != predicted:
            combined_errors.append({
                "message": messages[index],
                "expected": actual,
                "ml_prediction": ml_predictions[index],
                "rule_prediction": rule_predictions[index],
                "combined_prediction": predicted
            })

    results = {
        "evaluation_type": "Exploratory ML + Rule-based robustness testing",
        "evaluation_samples": len(messages),
        "categories": CATEGORIES,

        "ml_only": ml_metrics,

        "rule_only": rule_metrics,

        "combined": combined_metrics,

        "prediction_details": prediction_details,

        "misclassified_examples": combined_errors,

        "combination_strategy": (
            "ML-first: use the ML category when available. "
            "If ML predicts normal, use the rule-based category "
            "when available. Otherwise predict normal."
        ),

        "note": (
            "Exploratory manually written test cases. "
            "Not a representative real-world benchmark. "
            "Rule-based matches are heuristic signals, not proof "
            "that an incident occurred."
        )
    }

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    output_file = REPORT_DIR / "independent_robustness_test.json"

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False
        )

    return results


if __name__ == "__main__":
    print(
        json.dumps(
            run_robustness_test(),
            indent=4,
            ensure_ascii=False
        )
    )

