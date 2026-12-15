# Evaluation

CI uses deterministic hash embeddings and mocked generation. Phase 6 smoke benchmark checks three single-chunk synthetic documents and reports hit@1 and median request latency. This does not establish semantic quality or LLM accuracy.

Future evaluation: use a held-out multi-page corpus with answerable/unanswerable questions, distractor chunks and adversarial instructions. Measure recall@k, MRR, citation entailment, abstention precision/recall, p50/p95 latency and cross-user leakage. Record model versions, hardware, dataset and seeds. Calibrate threshold on validation data only. No real-model results are claimed.
