"""Local Streamlit interface for the 2019 KTU grace-mark rules."""
import json
import subprocess
from pathlib import Path

import streamlit as st
from sentence_transformers import SentenceTransformer

OLLAMA_MODEL = "qwen2.5:7b"
RULES_PATH = Path(__file__).parent / "data" / "grace_rules.json"


@st.cache_resource
def build_index(rules_json):
    # Encode the handbook once and reuse the index across questions.
    rules = json.loads(rules_json)
    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    vectors = model.encode([r["text"] for r in rules], normalize_embeddings=True)
    return rules, model, vectors


def retrieve(question):
    rules, model, vectors = build_index(RULES_PATH.read_text(encoding="utf-8-sig"))
    question_vector = model.encode(question, normalize_embeddings=True)
    scores = vectors @ question_vector
    ranked = sorted(zip(scores, rules), key=lambda pair: pair[0], reverse=True)
    return [rule for _, rule in ranked[:4]]


def citation(rule):
    first, last = rule["page_start"], rule["page_end"]
    pages = f"p. {first}" if first == last else f"pp. {first}-{last}"
    return f"[{rule['rule_id']}, {pages}]"


def generate(question, rules):
    # Use the same four passages and prompt as the evaluated terminal app.
    evidence = "\n\n".join(f"{citation(rule)} {rule['text']}" for rule in rules)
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
    result = subprocess.run(
        ["ollama", "run", OLLAMA_MODEL],
        input=prompt, encoding="utf-8", capture_output=True, check=True, timeout=180,
    )
    answer = result.stdout.strip()
    if not answer:
        raise ValueError("Ollama returned an empty answer. Try the question again.")
    return answer


def main():
    st.set_page_config(page_title="KTU Exam Rule Assistant")
    st.title("KTU Exam Rule Assistant")
    st.caption("Sports and arts grace marks · B.Tech Academic Regulations 2019")
    with st.form("ask"):
        question = st.text_input(
            "Your question", placeholder="Can I use grace marks for a lab exam?"
        ).strip()
        submitted = st.form_submit_button("Ask the handbook")
    if submitted:
        st.session_state.pop("result", None)
        if not question:
            st.info("Enter a question about grace marks.")
        else:
            try:
                with st.spinner("Finding rules and preparing your answer…"):
                    rules = retrieve(question)
                    answer = generate(question, rules)
                    st.session_state["result"] = question, answer, rules
            except FileNotFoundError as exc:
                st.error(f"Could not find {exc.filename or 'Ollama'}. Check the project folder and Ollama installation.")
            except subprocess.CalledProcessError as exc:
                st.error(f"Ollama could not answer. Check that Ollama is running and {OLLAMA_MODEL} is installed.")
                if exc.stderr:
                    st.code(exc.stderr.strip())
            except subprocess.TimeoutExpired:
                st.error("Ollama took longer than three minutes. Try again.")
            except (ValueError, OSError, RuntimeError) as exc:
                st.error(str(exc))
    if "result" in st.session_state:
        asked, answer, rules = st.session_state["result"]
        st.subheader("Answer")
        st.caption(asked)
        st.markdown(answer)
        st.subheader("Retrieved handbook passages")
        for rule in rules:
            with st.expander(citation(rule)):
                st.write(rule["text"])
                st.caption(rule["source"])


if __name__ == "__main__":
    main()
