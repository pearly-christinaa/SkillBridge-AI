
import os
import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
from scipy import stats


def create_skill_chart(matched_skills, missing_skills, output_path):
    labels = ["Matched Skills", "Missing Skills"]
    values = [len(matched_skills), len(missing_skills)]

    plt.figure(figsize=(8, 5))
    plt.bar(labels, values, color=["#718355", "#DDA15E"])
    plt.title("Your Skill Analysis")
    plt.ylabel("Number of Skills")
    plt.grid(axis="y", alpha=0.2)
    plt.tight_layout()

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=150)
    plt.close()

    return output_path


def create_progress_chart(completed, remaining, output_path):
    labels = ["Completed", "Remaining"]
    values = [completed, remaining]

    plt.figure(figsize=(6, 6))
    plt.pie(
        values,
        labels=labels,
        autopct="%1.1f%%",
        startangle=90,
        colors=["#718355", "#DAD7CD"]
    )
    plt.title("Learning Progress")
    plt.tight_layout()

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=150)
    plt.close()

    return output_path

def calculate_learning_statistics(completed, total):
    if total == 0:
        return {
            "average": 0,
            "standard_deviation": 0
        }

    skill_data = (
        [1] * completed + [0] * (total - completed)
    )

    result = stats.describe(skill_data)

    standard_deviation = (
        stats.tstd(skill_data) if total > 1 else 0
    )

    return {
        "average": round(float(result.mean) * 100, 2),
        "standard_deviation": round(
            float(standard_deviation) * 100, 2
        )
    }
