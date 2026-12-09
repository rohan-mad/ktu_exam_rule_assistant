import json
import re
from pathlib import Path

# Load the rule records you already created.
data_path = Path(__file__).parent / "data" / "grace_rules.json"
rules = json.loads(data_path.read_text(encoding="utf-8"))

# Ignore common words that tell us little about which rule to choose.
stop_words = {"a", "an", "the", "is", "are", "do", "does", "can", "i",
              "to", "of", "for", "in", "on", "and", "be"}


def keywords(text):
    """Return the distinct lowercase words that count toward a match."""
    return set(re.findall(r"[a-z0-9]+", text.lower())) - stop_words


def search(question):
    """Return matching rules, ranked by how many keywords they share."""
    question_words = keywords(question)
    matches = []

    for rule in rules:
        shared_words = question_words & keywords(rule["text"])
        if shared_words:
            matches.append((len(shared_words), rule, shared_words))

    # Rules with equal scores keep their original order in the handbook.
    matches.sort(key=lambda match: match[0], reverse=True)
    return matches


question = input("Enter a question, or press Enter to run the saved tests: ").strip()

if question:
    # Search one question and show the evidence behind each result.
    matches = search(question)
    if not matches:
        print("No matching keywords found in these 15 rules.")

    for score, rule, shared_words in matches[:3]:
        print(f"\n{rule['rule_id']} | {rule['source']} | "
              f"PDF pages {rule['page_start']}–{rule['page_end']}")
        print(rule["text"])
        print("Matched words:", ", ".join(sorted(shared_words)))
else:
    # Use the same answer key that semantic_search.py reads.
    test_path = data_path.parent / "test_questions.json"
    tests = json.loads(test_path.read_text(encoding="utf-8"))
    hits = 0

    for test in tests:
        matches = search(test["question"])
        top_ids = [rule["rule_id"] for _, rule, _ in matches[:3]]
        expected = test["expected_rule_id"]
        if expected in top_ids:
            hits += 1

        print(f"\nQuestion: {test['question']}")
        print("Top three:", ", ".join(top_ids) or "No matches")
        print("Expected:", expected)

    print(f"\nKeyword top-three hits: {hits}/{len(tests)}")