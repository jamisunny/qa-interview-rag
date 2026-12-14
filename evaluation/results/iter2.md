### Run `iter2` — strategy `adaptive` (2026-12-14 17:34)

Embeddings: `gemini-embedding-001` · LLM: `llama3.2` · in-scope questions: 68

**Retrieval**

| Query type | N | Hit@1 | MRR@5 | Hit@3 | Hit@5 |
|---|---|---|---|---|---|
| exact | 14 | 100.0% | 1.000 | 100.0% | 100.0% |
| paraphrase | 16 | 93.8% | 0.969 | 100.0% | 100.0% |
| russian | 16 | 87.5% | 0.938 | 100.0% | 100.0% |
| keyword | 12 | 100.0% | 1.000 | 100.0% | 100.0% |
| typo | 10 | 80.0% | 0.875 | 90.0% | 100.0% |
| **all** | **68** | **92.6%** | **0.960** | **98.5%** | **100.0%** |

Hit@1 95% CI: 85.3% – 98.5% · MRR@5 95% CI: 0.919 – 0.993 · retrieval latency p50 0.05s, p95 0.05s

**Context sent to the LLM** (top-k 4, gap 0.05, relevance threshold 0.55)

| Query type | Context precision | Context recall | Avg chunks sent |
|---|---|---|---|
| exact | 100.0% | 100.0% | 1.00 |
| paraphrase | 80.2% | 100.0% | 1.62 |
| russian | 86.5% | 100.0% | 1.31 |
| keyword | 81.9% | 100.0% | 1.42 |
| typo | 82.5% | 100.0% | 1.50 |
| **all** | **86.4%** | **100.0%** | **1.37** |

Context precision 95% CI: 80.1% – 92.2%

**Answers** (2 repeat(s), 64 answers, 0 API errors)

| Metric | Value |
|---|---|
| Answer correctness (JamiPay key facts) | 88.6% ± 2.3% |
| Hallucination rate (invented numbers) | 0.0% ± 0.0% |
| Out-of-scope refusal rate | 100.0% ± 0.0% |
| End-to-end latency p50 / p95 | 7.9s / 22.5s |

**Retrieval misses at top-1** (5)

| Type | Question | Search query used | Expected | Got top-1 | Rank of expected |
|---|---|---|---|---|---|
| paraphrase | What has to happen before JamiPay can ship a new version to customers? | (same) | jamipay_qa_handbook::Release Checklist | jamipay_qa_handbook::About JamiPay QA | 2 |
| russian | В какой день недели в JamiPay проходят релизы? | (same) | jamipay_qa_handbook::Release Checklist | jamipay_qa_handbook::About JamiPay QA | 2 |
| russian | Кто в JamiPay может остановить релиз, если найден баг S1? | (same) | jamipay_qa_handbook::Release Checklist | jamipay_qa_handbook::JamiPay Severity Policy | 2 |
| typo | jamipay relese day | (same) | jamipay_qa_handbook::Release Checklist | jamipay_qa_handbook::About JamiPay QA | 2 |
| typo | jamipay preprod regresion pass rate | (same) | jamipay_qa_handbook::Release Checklist | jamipay_qa_handbook::About JamiPay QA | 4 |
