
import csv
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.multiclass import OneVsRestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MultiLabelBinarizer


BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = BASE_DIR / "data" / "threat_training.csv"
MODEL_DIR = BASE_DIR / "models"
MODEL_FILE = MODEL_DIR / "threat_model.joblib"

RISK_THRESHOLD = 0.40

CATEGORIES = [
    "threat",
    "harassment",
    "blackmail",
    "stalking",
    "impersonation",
    "privacy_violation",
    "scam_fraud",
    "normal"
]


def load_training_data():
    messages = []
    labels = []

    with DATA_FILE.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.reader(file)
        rows = [
            row for row in reader
            if row and any(cell.strip() for cell in row)
        ]

    if not rows:
        raise ValueError("Training CSV is empty.")

    header = [cell.strip().lower() for cell in rows[0]]

    if header != ["message", "labels"]:
        raise ValueError(f"Invalid CSV header: {header}")

    for line_number, row in enumerate(rows[1:], start=2):

        if len(row) != 2:
            raise ValueError(
                f"Invalid CSV row at line {line_number}"
            )

        message = row[0].strip()

        categories = [
            item.strip().lower()
            for item in row[1].split("|")
            if item.strip()
        ]

        if not message or not categories:
            continue

        invalid = [
            category for category in categories
            if category not in CATEGORIES
        ]

        if invalid:
            raise ValueError(
                f"Invalid labels at line {line_number}: {invalid}"
            )

        if "normal" in categories and len(categories) > 1:
            raise ValueError(
                f"Normal cannot be combined with risk labels: {line_number}"
            )

        messages.append(message)
        labels.append(categories)

    if not messages:
        raise ValueError("No valid training records found.")

    return messages, labels


def train_model():

    messages, labels = load_training_data()

    encoder = MultiLabelBinarizer(classes=CATEGORIES)
    encoded_labels = encoder.fit_transform(labels)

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

    pipeline.fit(messages, encoded_labels)

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    joblib.dump(
        {
            "pipeline": pipeline,
            "encoder": encoder,
            "categories": CATEGORIES
        },
        MODEL_FILE
    )

    return {
        "status": "trained",
        "training_samples": len(messages),
        "multi_label_samples": sum(
            len(item) > 1 for item in labels
        ),
        "categories": CATEGORIES,
        "model_file": str(MODEL_FILE)
    }


def load_model():

    if not MODEL_FILE.exists():
        train_model()

    return joblib.load(MODEL_FILE)


def predict_message(message):

    if not isinstance(message, str) or not message.strip():
        return {
            "detected": False,
            "categories": [],
            "predictions": {},
            "model": "TF-IDF + Logistic Regression"
        }

    model_data = load_model()

    pipeline = model_data["pipeline"]
    encoder = model_data["encoder"]

    probabilities = pipeline.predict_proba([message])[0]

    predictions = {
        category: round(float(score), 4)
        for category, score in zip(
            encoder.classes_,
            probabilities
        )
    }

    normal_score = predictions.get("normal", 0.0)

    detected_categories = [
        category
        for category, score in predictions.items()
        if category != "normal"
        and score >= RISK_THRESHOLD
        and score > normal_score
    ]

    return {
        "detected": bool(detected_categories),
        "categories": detected_categories,
        "predictions": predictions,
        "model": "TF-IDF + Logistic Regression"
    }
