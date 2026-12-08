"""Fetch student test scores from an API, average them and draw a bar chart.

Assumptions:
- The API returns a JSON list like [{"name": "Asha", "score": 88}, ...].
- Scores are out of 100.
- No API was provided, so students.json is served locally as a mock API.
"""
import sys

import matplotlib.pyplot as plt
import requests

DEFAULT_URL = "http://localhost:8000/students.json"


def fetch_scores(url):
    response = requests.get(url, timeout=10)
    response.raise_for_status()  # stop on 404, 500, etc.
    data = response.json()

    # Keep only records with a name and a valid score
    students = [
        s for s in data
        if s.get("name") and isinstance(s.get("score"), (int, float))
        and 0 <= s["score"] <= 100
    ]
    if not students:
        raise ValueError("No valid student records found")
    return students


def calculate_average(students):
    return sum(s["score"] for s in students) / len(students)


def plot_scores(students, average):
    names = [s["name"] for s in students]
    scores = [s["score"] for s in students]

    plt.figure(figsize=(8, 5))
    bars = plt.bar(names, scores)
    plt.bar_label(bars)
    plt.axhline(average, color="red", linestyle="--", label=f"Average: {average:.2f}")
    plt.title("Student Test Scores")
    plt.xlabel("Student")
    plt.ylabel("Score")
    plt.ylim(0, 110)
    plt.legend()
    plt.tight_layout()
    plt.savefig("scores_chart.png")
    plt.show()


def main():
    url = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_URL
    try:
        students = fetch_scores(url)
    except (requests.RequestException, ValueError) as error:
        sys.exit(f"Could not load scores: {error}")

    average = calculate_average(students)
    print(f"Average score: {average:.2f}")
    plot_scores(students, average)


if __name__ == "__main__":
    main()
