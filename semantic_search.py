import json
from pathlib import Path
import subprocess
from sentence_transformers import SentenceTransformer

# Use the same rules and saved question as the keyword experiment.
data_dir = Path(__file__).parent / "data"
rules = json.loads((data_dir / "grace_rules.json").read_text(encoding="utf-8"))
tests = json.loads((data_dir / "test_questions.json").read_text(encoding="utf-8"))


# The first run downloads the model. Encode only the rule text,
# because that is the field our keyword search used.
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
# Give the model the same context a student sees when reading the handbook.
rule_texts = [rule["text"] for rule in rules]
rule_vectors = model.encode(rule_texts, normalize_embeddings=True)
def rank_rules(question):
    """Rank the handbook rules by similarity to the student's question."""
    question_vector = model.encode(question, normalize_embeddings=True)
    scores = rule_vectors @ question_vector
    return sorted(zip(scores, rules), key=lambda pair: pair[0], reverse=True)

from sklearn.feature_extraction.text import TfidfVectorizer

# Give less weight to common words and more to distinctive words like "lab".
word_index = TfidfVectorizer()
word_vectors = word_index.fit_transform(rule_texts)

print("\nExpected rule rank (1 is best)")
semantic_hits = 0
combined_hits = 0

for test in tests:
    question = test["question"]
    expected = test["expected_rule_id"]

    # Current search: rank by meaning.
    semantic = rank_rules(question)
    semantic_ids = [rule["rule_id"] for score, rule in semantic]

    # Experimental search: give equal weight to meaning and shared words.
    question_words = word_index.transform([question])
    word_scores = (word_vectors @ question_words.T).toarray().ravel()
    meaning_scores = {rule["rule_id"]: float(score) for score, rule in semantic}
    combined_scores = [
        0.5 * meaning_scores[rule["rule_id"]] + 0.5 * word_score
        for rule, word_score in zip(rules, word_scores)
    ]
    order = sorted(range(len(rules)), key=combined_scores.__getitem__, reverse=True)
    combined_ids = [rules[i]["rule_id"] for i in order]

    before = semantic_ids.index(expected) + 1
    after = combined_ids.index(expected) + 1
    semantic_hits += int(before <= 2)
    combined_hits += int(after <= 2)
    print(f"{question}\n  {expected}: meaning only {before}, combined {after}")

print(f"Top-two hits: meaning only {semantic_hits}/{len(tests)}, "
      f"combined {combined_hits}/{len(tests)}")
# Run the saved tests so we can check that the search still works as before.
hits = 0
for test in tests:
    ranked = rank_rules(test["question"])
    ranked_ids = [rule["rule_id"] for score, rule in ranked]
    position = ranked_ids.index(test["expected_rule_id"]) + 1
    if position <= 3:
        hits += 1
    print(f"{test['expected_rule_id']} ranked {position}")

print(f"Top-three hits: {hits}/{len(tests)}")

# Reuse the same rule vectors for every question the student types.
while True:
    question = input("\nAsk about sports or arts grace marks (Enter to quit): ").strip()
    if not question:
        break

        # Keep the passages visible so we can check Qwen's answer against them.
    passages = []
    print("\nClosest handbook passages:")
    for rank, (score, rule) in enumerate(rank_rules(question)[:4], start=1):
        first = rule["page_start"]
        last = rule["page_end"]
        pages = f"p. {first}" if first == last else f"pp. {first}-{last}"
        citation = f"[{rule['rule_id']}, {pages}]"
        if rank == 1:
            answer_source = citation
        passage = f"{citation} {rule['text']}"
        passages.append(passage)
        print(f"\n{rank}. {rule['source']} | {passage}")

    # Send the same three passages to the local Qwen model.
    evidence = "\n\n".join(passages)
    prompt = (
        f"Student question: {question}\n\n"
        f"Handbook passages:\n{evidence}\n\n"
        "Find the passage that most directly answers the question. "
        "The student may use different words from the handbook. "
                "Answer the student's question directly. For a yes/no question, use "
        "Yes if the rule allows what the student asks, or No if it forbids it. "
        "If the rule does not say, say so. Explain briefly "
        "and copy the supporting passage's bracketed citation. "
        "If no passage supports an answer, say you could not find the answer."
    )
    
    print("\nQwen's answer:", flush=True)
    subprocess.run(
        ["ollama", "run", "qwen2.5:7b"],
        input=prompt,
        encoding="utf-8",
        check=True,
    )
    #print(f"Source: {answer_source}")