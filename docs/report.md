# Advanced RAG — Metrics and Enhancement Report

**Project:** QA Interview Coach (RAG assistant from Module 3)
**Status:** kick-off ✅ · baseline ⏳ · enhancement ⏳ · re-evaluation ⏳

---

## 1. Context: the system and its value

QA Interview Coach answers two kinds of questions:
- **QA theory** for junior QA engineers preparing for interviews;
- **internal QA rules of JamiPay** (a fictional fintech company): severity policy, fix SLAs,
  Definition of Done, test environments, release checklist.

How it works: question → embedding (Gemini `gemini-embedding-001`, 1536 dims) →
vector search in PostgreSQL + pgvector (51 chunks from 10 documents) →
question + top-4 chunks → LLM (Ollama `llama3.2`, local) → answer with sources.

**Who uses it and what they need**

| User | What is valuable for them |
|---|---|
| Junior QA preparing for an interview | A correct answer to a question asked in their own words — often in Russian, short, or with typos |
| New JamiPay employee | **Exact** company rules. A wrong rule causes real harm: a wrong bug severity, a missed fix SLA, a blocked release |
| JamiPay (business) | The assistant must not invent rules and must say "I don't know" when the answer is not in the documents |

**Main risk:** if retrieval brings the wrong chunk, the LLM either says "I don't know"
or, worse, invents a rule. So the quality of **retrieval** decides the quality of the whole system.

---

## 2. Metric catalog

| # | Metric | What it shows (simple words) | How we measure | Role |
|---|---|---|---|---|
| 1 | **Hit@1** | How often the correct chunk is in **first place** in the search results | Share of questions where top-1 chunk = labelled chunk | **Main target** |
| 2 | **MRR@5** | How high the correct chunk is on average (1.0 = always first, 0.5 = on average second) | Mean of 1/rank of the correct chunk in top-5 (0 if missing) | Supporting retrieval metric |
| 3 | **Answer correctness** | Does the answer contain the required facts? (only JamiPay questions) | Every labelled key fact (e.g. "S2", "2 working days") must appear in the answer | Answer quality for the business |
| 4 | **Hallucination rate** | How often the answer contains invented facts | Answer contains a number/code that is not in the retrieved chunks or in the question | Safety (lower is better) |
| 5 | **Latency** | How long the user waits | End-to-end time p50 / p95 (retrieval + LLM) | Control: must not get much worse |
| 6 | **Out-of-scope refusal rate** | Does the assistant honestly say "I don't know" for questions outside the documents? | Answer contains a refusal phrase ("no information", "нет информации", …) | Trust and honesty |

**Metrics considered but not selected as the main one**

| Metric | Why not the main one |
|---|---|
| Hit@4 / Hit@5 | Already close to 100% on easy questions in Module 3 → no room for +30% |
| Precision@K | Usually only one correct chunk per question → always low and not informative |
| nDCG | Needs graded relevance labels for every chunk → too much manual work for a small benefit |
| LLM-as-a-judge (faithfulness, relevance) | Many extra LLM calls; results vary between runs; free APIs often fail (429/503) |
| ROUGE / BLEU | A correct answer can be worded in many ways → text similarity is misleading |
| User feedback (👍/👎) | No real users |

---

## 3. Selected metrics and target

**Main metric: Hit@1** (supported by MRR@5).

Why:
1. It directly measures the main risk: the wrong chunk leads to a wrong or invented answer.
2. The LLM relies most on the first chunk in the context.
3. It is **deterministic**: the same question gives the same embedding and the same search result,
   so the noise between runs is close to zero and a +30% change is real, not random.
4. It is cheap: no LLM calls are needed, so it can be measured many times.

**Target:** increase **Hit@1 by at least 30% (relative)** compared with the baseline
on the same evaluation set:

`relative change = (after − before) / before × 100%`

**Control conditions:** answer correctness should not drop, hallucination rate should not grow,
latency p50 should stay acceptable for a chat (a few seconds more is OK).

---

## 4. Evaluation setup

### 4.1 Evaluation dataset — `evaluation/datasets/eval_v2.jsonl`

The Module 3 set had 16 easy questions written almost like the documents — they do not show
the real weaknesses. Real users ask differently, so the new set has **78 questions of 6 types**
("operational conditions"):

| Type | N | Example | Why it matters |
|---|---|---|---|
| exact | 14 | "What is boundary value analysis?" | Control group: wording close to the documents |
| paraphrase | 16 | "How do I test the edges of an allowed input range?" | Users do not know the exact terms |
| russian | 16 | "Какую серьёзность ставят в JamiPay, если платёж не проходит у 5% пользователей?" | Users write in Russian, documents are in English |
| keyword | 12 | "jamipay test card blocked" | Short search-style queries |
| typo | 10 | "defenition of done jamipay" | Real users make typos |
| out_of_scope | 10 | "What is the JamiPay policy for remote work?" | The answer is NOT in the documents — the assistant must refuse |

Each question is labelled with:
- `expected` — the correct chunk as `doc_id::section` (68 in-scope questions);
- `key_facts` — facts that a correct answer must contain (22 JamiPay questions).

The dataset was **fixed before choosing any enhancement**, so the questions are not fitted to a solution.

### 4.2 Measurement tool

- `evaluation/run_eval.py` — runs all questions and computes the 6 metrics, overall and by query type;
  saves `evaluation/results/<run>.json` (all details) and `<run>.md` (summary + list of misses).
- `evaluation/compare.py` — compares two runs and checks the +30% target.
- `evaluation/metrics.py` — the metric formulas.

Settings: retrieval metrics use top-5 without a score threshold; answer metrics use the same
settings as the app (top-4 chunks, `MIN_SCORE` from `.env`).

### 4.3 How we separate real change from noise

- **Retrieval** is deterministic (question embeddings are cached; the DB does not change).
  We run it twice to confirm identical results, and report a **95% bootstrap confidence interval**
  over the questions.
- **Answers** depend on the LLM and vary between runs → the answer phase is repeated
  (`--repeats 2`) and reported as **mean ± std**.
- An improvement counts only if it is larger than the run-to-run variation.
- Baseline and enhanced versions are measured on **the same dataset, DB and settings**;
  only `RETRIEVAL_STRATEGY` changes. The baseline strategy (`vector`) stays in the code.

### 4.4 Hypothesis before measuring

Retrieval will be good for `exact` questions but weak for `russian`, `paraphrase`,
`keyword` and `typo` questions, because the question vector is compared directly with English
document chunks. That is where the room for +30% should be.

---

## 5. Baseline results

_To be filled after: `python -m evaluation.run_eval --name baseline --repeats 2 --append-report`_

## 6. Error analysis and choice of enhancement

_To be filled after the baseline._

## 7. Iterations

_Each iteration: hypothesis → change → results → conclusion._

## 8. Final comparison and conclusions

_To be filled._

### Run `baseline` — strategy `vector` (2026-12-14 01:18)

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

Hit@1 95% CI: 85.3% – 98.5% · MRR@5 95% CI: 0.919 – 0.993 · retrieval latency p50 0.44s, p95 0.60s

**Answers** (2 repeat(s), 64 answers, 0 API errors)

| Metric | Value |
|---|---|
| Answer correctness (JamiPay key facts) | 88.6% ± 2.3% |
| Hallucination rate (invented numbers) | 0.0% ± 0.0% |
| Out-of-scope refusal rate | 100.0% ± 0.0% |
| End-to-end latency p50 / p95 | 14.4s / 27.9s |

**Retrieval misses at top-1** (5)

| Type | Question | Expected | Got top-1 | Rank of expected |
|---|---|---|---|---|
| paraphrase | What has to happen before JamiPay can ship a new version to customers? | jamipay_qa_handbook::Release Checklist | jamipay_qa_handbook::About JamiPay QA | 2 |
| russian | В какой день недели в JamiPay проходят релизы? | jamipay_qa_handbook::Release Checklist | jamipay_qa_handbook::About JamiPay QA | 2 |
| russian | Кто в JamiPay может остановить релиз, если найден баг S1? | jamipay_qa_handbook::Release Checklist | jamipay_qa_handbook::JamiPay Severity Policy | 2 |
| typo | jamipay relese day | jamipay_qa_handbook::Release Checklist | jamipay_qa_handbook::About JamiPay QA | 2 |
| typo | jamipay preprod regresion pass rate | jamipay_qa_handbook::Release Checklist | jamipay_qa_handbook::About JamiPay QA | 4 |
