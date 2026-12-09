import json
from pathlib import Path

from app import retrieve

# Locate the evaluation dataset.
data_dir = Path(__file__).parent / "data"

# Load the predefined evaluation questions and answers.
tests = json.loads(
    (data_dir / "day4_answer_key.json").read_text(encoding="utf-8")
)

# Track retrieval performance.
hits = 0
total = 0

for test in tests:

    # Skip questions without a known supporting rule.
    if not test["answerable"]:
        continue

    question = test["question"]

    # Extract the expected rule ID from the citation.
    expected_rule = test["expected_citation"].split(",")[0]

    # Retrieve the same four rules used by our Streamlit app.
    retrieved_rules = retrieve(question)

    retrieved_ids = [
        rule["rule_id"] for rule in retrieved_rules
    ]

    total += 1

    # Check whether the expected rule was retrieved.
    if expected_rule in retrieved_ids:
        hits += 1
        status = "PASS"
    else:
        status = "FAIL"

    # Display individual evaluation results.
    print(f"\nQuestion: {question}")
    print(f"Expected: {expected_rule}")
    print(f"Retrieved: {retrieved_ids}")
    print(f"Result: {status}")

# Calculate the final retrieval score.
if total:
    hit_rate = (hits / total) * 100

    print("\n===== RETRIEVAL EVALUATION =====")
    print(f"Total answerable questions: {total}")
    print(f"Successful retrievals: {hits}")
    print(f"Failed retrievals: {total - hits}")
    print(f"Hit Rate@4: {hit_rate:.2f}%")