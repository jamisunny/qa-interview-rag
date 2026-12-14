"""Pure metric functions (no API calls) — easy to test and to explain in the report."""
from __future__ import annotations

import random
import re
import statistics

REFUSAL_MARKERS = [
    "no information", "does not contain", "doesn't contain", "not contain", "no relevant",
    "not in the knowledge base", "knowledge base has no", "cannot find", "can't find",
    "not available in", "not mentioned", "нет информации", "не содержит", "нет данных",
    "не нашл", "не упоминается", "отсутствует информация",
    # added after iteration 1 error analysis (the model refused, but with other words)
    "does not include", "doesn't include", "does not explicitly", "not explicitly",
    "does not state", "doesn't state", "does not provide", "doesn't provide",
    "does not mention", "doesn't mention", "не указ",
]


def rank_of_expected(hit_keys: list[str], expected: list[str]) -> int | None:
    """1-based position of the first correct chunk in the results, or None if it is missing."""
    for i, key in enumerate(hit_keys, start=1):
        if key in expected:
            return i
    return None


def hit_at(ranks: list[int | None], k: int) -> float:
    return sum(1 for r in ranks if r is not None and r <= k) / len(ranks) if ranks else 0.0


def mrr(ranks: list[int | None]) -> float:
    return sum(1 / r for r in ranks if r) / len(ranks) if ranks else 0.0


def context_precision(context_keys: list[str], expected: list[str]) -> float:
    """Share of chunks sent to the LLM that are relevant (1 of 4 -> 0.25, 1 of 1 -> 1.0)."""
    if not context_keys:
        return 0.0
    return sum(1 for k in context_keys if k in expected) / len(context_keys)


def context_recall(context_keys: list[str], expected: list[str]) -> float:
    """1.0 if the correct chunk was sent to the LLM, else 0.0."""
    return 1.0 if any(k in expected for k in context_keys) else 0.0


def bootstrap_ci(values: list[float], n: int = 2000, seed: int = 42) -> tuple[float, float]:
    """95% confidence interval of the mean (resampling questions with replacement)."""
    if not values:
        return (0.0, 0.0)
    rnd = random.Random(seed)
    means = sorted(statistics.fmean(rnd.choices(values, k=len(values))) for _ in range(n))
    return (means[int(0.025 * n)], means[int(0.975 * n) - 1])


def has_all_facts(answer: str, key_facts: list[str]) -> bool:
    """Every key fact must appear in the answer; 'a|b' means 'a or b' is accepted."""
    text = answer.lower()
    return all(any(alt.strip().lower() in text for alt in fact.split("|")) for fact in key_facts)


def is_refusal(answer: str) -> bool:
    text = answer.lower()
    return any(m in text for m in REFUSAL_MARKERS)


_NUM = re.compile(r"(?<![\w.])\d+(?:[.,]\d+)?%?")


def unsupported_numbers(answer: str, context: str, question: str = "") -> list[str]:
    """Numbers in the answer that do not appear in the retrieved context or in the question.

    A number that the model 'invented' (e.g. '24 hours' when the document says '4 hours')
    is our simple, automatic signal of a hallucination.
    """
    clean = re.sub(r"\[\d+\]", " ", answer)                      # citations like [1]
    clean = re.sub(r"(?m)^\s*(?:[-*]\s*)?\*{0,2}\d+[.)]\*{0,2}\s", " ", clean)  # list markers "1."
    source = context + " " + question
    found = []
    for n in set(_NUM.findall(clean)):
        bare = n.rstrip("%").replace(",", ".")
        if not re.search(rf"(?<![\w.]){re.escape(bare)}(?![\d])", source.replace(",", ".")):
            found.append(n)
    return sorted(found)


def percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    s = sorted(values)
    i = min(len(s) - 1, max(0, round(p / 100 * (len(s) - 1))))
    return s[i]
