
import matplotlib.pyplot as plt
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "reports"
OUTPUT_DIR.mkdir(exist_ok=True)

category_recall = {
    "Threat": 71.43,
    "Harassment": 85.71,
    "Blackmail": 71.43,
    "Stalking": 71.43,
    "Impersonation": 85.71,
    "Privacy Violation": 85.71,
    "Normal": 100.00,
}

categories = list(category_recall.keys())
scores = list(category_recall.values())

plt.figure(figsize=(11, 6))
bars = plt.bar(categories, scores)

plt.title("NariRaksha: Category-wise Recall")
plt.xlabel("Detection Categories")
plt.ylabel("Recall (%)")
plt.ylim(0, 110)
plt.xticks(rotation=20, ha="right")
plt.grid(axis="y", linestyle="--", alpha=0.4)

for bar, score in zip(bars, scores):
    plt.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 1,
        f"{score:.1f}%",
        ha="center",
        fontsize=9,
    )

plt.figtext(
    0.5,
    0.01,
    "Exploratory evaluation on 50 manually prepared samples; "
    "not an independent benchmark.",
    ha="center",
    fontsize=8,
)

plt.tight_layout(rect=[0, 0.06, 1, 1])
output = OUTPUT_DIR / "category_wise_recall.png"
plt.savefig(output, dpi=300)
plt.close()

print("Category-wise graph saved:", output)