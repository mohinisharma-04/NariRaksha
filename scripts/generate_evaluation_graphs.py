
import matplotlib.pyplot as plt
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "reports"
OUTPUT_DIR.mkdir(exist_ok=True)

metrics = {
    "Accuracy": 74.00,
    "Precision": 82.35,
    "Recall": 84.00,
    "F1-score": 83.17,
}

names = list(metrics.keys())
scores = list(metrics.values())

plt.figure(figsize=(9, 6))

bars = plt.bar(names, scores)

plt.title("NariRaksha: Independent Model Evaluation")
plt.xlabel("Evaluation Metrics")
plt.ylabel("Score (%)")
plt.ylim(0, 110)
plt.grid(axis="y", linestyle="--", alpha=0.4)

for bar, score in zip(bars, scores):
    plt.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 1,
        f"{score:.2f}%",
        ha="center",
        fontsize=10,
    )

plt.figtext(
    0.5,
    0.01,
    "Independent fixed test dataset: 50 manually prepared samples. "
    "Experimental evaluation; not real-world reliability.",
    ha="center",
    fontsize=8,
)

plt.tight_layout(rect=[0, 0.06, 1, 1])

output = OUTPUT_DIR / "detection_performance.png"
plt.savefig(output, dpi=300)
plt.close()

print("Evaluation graph saved:", output)
