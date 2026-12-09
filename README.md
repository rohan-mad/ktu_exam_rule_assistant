# KTU Exam Rule Assistant

A Retrieval-Augmented Generation (RAG) application that answers
student questions about sports and arts grace marks using the
KTU B.Tech Academic Regulations 2019.

The application retrieves relevant university regulations and
generates answers with rule numbers and page references using
a locally hosted language model.

## Problem Statement

University regulations are often lengthy and difficult to navigate.
Students may struggle to find specific rules when their questions
use different terminology from the official handbook.

This project explores whether semantic search and a local language
model can help students obtain accurate, verifiable answers.

## Features

- Natural language question answering
- Semantic search using sentence embeddings
- Local LLM inference through Ollama
- Rule-level citations with page numbers
- Expandable handbook passages for verification
- Handling of questions with insufficient evidence
- Interactive Streamlit interface
- No paid API dependency

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| PyPDF | PDF text extraction |
| Sentence Transformers | Text embeddings |
| all-MiniLM-L6-v2 | Semantic retrieval |
| Scikit-learn | TF-IDF retrieval experiments |
| Qwen2.5 7B | Answer generation |
| Ollama | Local model inference |
| Streamlit | Web interface |

## System Architecture

```mermaid
flowchart TD
    A[University Handbook PDF] --> B[Text Extraction]
    B --> C[Rule-Level Chunking]
    C --> D[Structured JSON Dataset]
    D --> E[MiniLM Embeddings]
    F[Student Question] --> G[Query Embedding]
    E --> H[Cosine Similarity Search]
    G --> H
    H --> I[Top 4 Relevant Rules]
    I --> J[Qwen2.5 7B]
    F --> J
    J --> K[Generated Answer with Citations]
    K --> L[Streamlit Interface]
```

## Dataset

The current implementation uses Section 13 of the KTU B.Tech
Academic Regulations 2019, covering grace marks for sports and
arts competitions.

- Total rules indexed: 15
- Source pages: 15–16
- Storage format: JSON
- Chunking strategy: Individual regulation clauses

Each rule contains its identifier, section, original text,
source document and page numbers.

Rule-level chunking preserves meaningful regulation boundaries
and makes individual citations easier to verify.

## Retrieval Method

The application converts handbook rules and student questions into
normalized vector embeddings using all-MiniLM-L6-v2.

Cosine similarity is calculated using the dot product of these
normalized embeddings.

The four highest-ranked rules are supplied to the language model
along with the student's question.

## Experiments and Results

### 1. Retrieval Comparison

Five development questions were used to compare retrieval methods
and select the number of passages supplied to the language model.

| Retrieval method | Top-k | Retrieval hit rate |
|---|---|---|
| Keyword search | 3 | 20% (1/5) |
| MiniLM semantic search | 2 | 60% (3/5) |
| MiniLM + TF-IDF | 2 | 60% (3/5) |
| MiniLM semantic search | 3 | 60% (3/5) |
| MiniLM semantic search | 4 | 100% (5/5) |

A retrieval hit means that the expected rule appeared among
the top-k retrieved passages.

### 2. Language Model Comparison

Both models received the same five development questions,
retrieval configuration and prompt.

| Model | Correct answers with supporting citations |
|---|---|
| Qwen2.5 1.5B | 20% (1/5) |
| Qwen2.5 7B | 80% (4/5) |

The larger model demonstrated better interpretation of the
retrieved regulations on this development set.

### 3. Evaluation on Unseen Questions

The selected configuration was evaluated on 15 new questions
using a predefined answer key.

The evaluation included 12 answerable questions and three
questions requesting information absent from the indexed rules.

| Metric | Result |
|---|---|
| Retrieval Hit Rate@4 | 91.67% (11/12) |
| Expected citation present | 91.67% (11/12) |
| Complete answers with expected citations | 83.33% (10/12) |
| Missing-information handling | 100% (3/3) |
| Overall evaluation pass rate | 86.67% (13/15) |

Answer correctness and completeness were reviewed manually
against the predefined answer key. Partial answers were excluded
from the overall pass count.

These results describe a small evaluation set within the
selected section of the handbook.

## Example

**Question**

Can sports grace marks help me pass a failed lab examination?

**Expected answer**

No. Grace marks cannot be awarded for laboratory examinations,
even if the student fails.

**Source**

Rule R13.5, Page 15.

## Failure Analysis

Two partial answers were identified during the final evaluation.

### Numerical reasoning

The model correctly identified the 10% limit for an individual
theory examination worth 80 marks but omitted the calculated
answer of 8 marks.

### Retrieval limitation

For a question about redistributing grace marks to improve an
existing passing grade, the model reached the correct conclusion
using R13.6.

However, the more directly relevant rule, R13.8, was absent from
the retrieved passages.

These examples demonstrate the importance of evaluating
retrieval quality and answer generation independently.

## Installation

### Prerequisites

- Python
- Ollama

Install the Python dependencies.

```bash
python -m pip install -r requirements.txt
```

Download the language model.

```bash
ollama pull qwen2.5:7b
```

Launch the application.

```bash
python -m streamlit run app.py
```

Open the local URL displayed in the terminal.

## Limitations

- Currently covers 15 regulations from Section 13.
- Language models can misinterpret retrieved evidence.
- Numerical calculations may be incomplete.
- Evaluation is limited to a small question set.
- Local inference performance depends on available hardware.

## Future Improvements

- Expand coverage to the complete university handbook.
- Experiment with stronger embedding and language models.
- Introduce retrieval reranking.
- Improve citation validation.
- Expand the evaluation dataset.
- Deploy a publicly accessible demonstration.

## Author

Rohan Madhav  
MSc Data Science