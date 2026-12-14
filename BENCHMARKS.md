# Benchmarks — before/after production upgrade

Reproduce: `cd ai-sentiment-dashboard/backend && python ../benchmarks/bench.py --repeat 5 --json ../benchmarks/after.json`
(before: `benchmarks/before.json` on the pre-upgrade code with its original
pinned deps; both runs: throwaway SQLite, no OpenRouter key → heuristic path,
TestClient in-process.)

## Headline metrics

| Metric | Before | After | Δ |
|---|---|---|---|
| Heuristic accuracy (8 labeled incl. negation) | 0.75 | **1.00** | +25 pp |
| Single analyze latency (mean) | 49.6 ms | **8.2 ms** | −83% |
| Batch analyze ×60 (mean) | 2592.7 ms | **77.8 ms** | **−97%** |
| Backend tests | 0 (none existed) | **35 passed** | new |
| Frontend tests | 0 (no runner) | **4 passed** | new |
| Coverage (backend) | n/a | ~85% (CI gate 80%) | new |
| pip-audit / bandit | advisories present | **clean / clean** | fixed |
| npm audit (production) | highs+critical (Next 14.2.3) | **0 vulnerabilities** (Next 16) | fixed |
| Frontend first-load JS | 217 kB (Next 14) | ~237 kB (Next 16/React 19) | +9% (security upgrade cost) |

## Why batch got 97% faster (no-key path)
Before: one doomed LLM call for the whole batch, then up to 60 sequential
one-by-one LLM attempts (each a failing network call), then heuristics.
After: chunks of 10 with per-chunk heuristic fallback, and an explicit
no-key short-circuit that skips the network entirely. With a real
OpenRouter key the same chunking applies (fewer, bounded LLM calls instead
of 100 sequential ones).

## Caveats
In-process TestClient latencies on one machine; heuristic accuracy is on 8
hand-written sentences (negation cases are the point of the fixture, not a
representative benchmark). LLM-path quality/latency depends on the chosen
OpenRouter free model and wasn't benchmarked with a live key.
