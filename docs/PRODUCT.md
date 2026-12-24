# Product principles

This repository contains two Python scripts for Power BI Python visuals.

| Script | User | Result |
|---|---|---|
| `LLMOps RAG pipeline for domain-specific Q&A.` | Student | A short answer to a question, with the source documents |
| `machine learning` | Project manager | The 10 projects in progress with the largest predicted delay |

## Principles

1. Show the source. Each answer gives the `doc_id` of the documents that it used.
2. Do not guess. If the documents do not contain the answer, the script says so.
3. Give a useful result without an LLM. If there is no API key or the call fails, show the document text.
4. Show the error of a prediction. Show the hold-out error together with the predicted delays.
5. A prediction helps a person to decide. It does not make the decision.
