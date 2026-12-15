# Decision log

Settled decisions, with the reason for each. Open questions are at the bottom.

## Settled

| # | Date | Decision | Why |
|---|---|---|---|
| D1 | 2026-12-10 | Code is MIT-licensed. Chinook (MIT-style) and a Spider subset (CC BY-SA 4.0) are committed under `data/`, each with its own license file. | Open-source portfolio project; dataset licenses allow redistribution with attribution. |
| D2 | 2026-12-10 | Commit the 200-question Spider subset (plus the databases it uses) instead of relying on the Google Drive download link. | Reproducibility: the link can change, rate-limit, or point to a re-released version. |
| D3 | 2026-12-14 | Language: **Python** (was TypeScript). Database: **SQLite**. | Python is the standard language for ML and evaluation work. |
| D4 | 2026-12-14 | Question files use **Spider's JSON structure** (`question`, `query`, `db_id`, ...), including the 10 Chinook questions. | One loader works for both Phase 0 (Chinook) and Phase 1 (Spider). |
| D5 | 2026-12-14 | **Free-tier LLMs only** (Groq primary, Gemini secondary). Paid models are listed under Future scope. | No budget for paid APIs; keeps the comparison fair across all phases. |
| D6 | 2026-12-14 | End date: **before 2026-12-31**, working through holidays. | Job search timeline. |
| D7 | 2026-12-14 | **Main deliverable is the evaluation harness** (Part A): fixed question sets with known correct SQL, scored automatically. A small interactive demo (Part B) comes after. | The project's value is measured accuracy; only questions with known correct SQL can be scored. |
| D8 | 2026-12-14 | **Fine-tuning is future scope.** | Needs a different stack (open model + GPU) and risks the Dec 31 date. |
| D9 | 2026-12-14 | **Stretch goal:** a small model built in Colab, attempted only after the primary goal (Phases 0–2) is complete. | Shows hands-on model-building; never blocks the main deliverable. |
| D10 | 2026-12-14 | **Cache LLM responses** (one entry per prompt sent to a model). | Reduces token usage on the free tier; reruns return identical answers. Key and timing details still open (O5). |
| D11 | 2026-12-14 | The cache is stored in **a file** (git-ignored). | Simple; enough for a few thousand entries. |
| D12 | 2026-12-14 | **Evaluation pipeline** — see [Pipeline](#d12-pipeline) below. | Every step that affects the score is explicit and logged. |
| D13 | 2026-12-14 | **Which N questions:** each question file is shuffled **once** with a fixed seed when it is created; a run evaluates the **first N** questions. | Runs with the same N test the same questions, and smaller runs are subsets of larger ones, so scores are comparable. |
| D14 | 2026-12-14 | **Correctness rule** — see [Correctness rule](#d14-correctness-rule) below. | Strict enough that a score can't be inflated by `SELECT *` or by ignoring requested sorting. |
| D15 | 2026-12-14 | Each log line records whether the reply was a **cache hit**; cache hits are excluded from timing and token totals. | Cached answers cost ~0 s and 0 tokens and would distort the results table. |
| D16 | 2026-12-14 | **Cache key** is a hash of everything that can change the reply: provider, model ID, temperature, max tokens and the full prompt. | A change to any of them must produce a fresh call, never a stale answer. |
| D17 | 2026-12-14 | The **200 Spider questions** are a **random sample** of `dev.json`, drawn once with a fixed seed. The seed and the SHA-256 of `dev.json` are recorded in `data/spider/README.md`. | Simple, unbiased, and reproducible. |

### D12: Pipeline

**Once per run**
1. Load the question file (Spider format).
2. Take the first N questions (D13).

**For each question**

3. Read the schema of the question's database (its `CREATE TABLE` statements).
4. Build the prompt: instructions + schema + question.
5. Get the reply: check the cache first; on a miss, call the LLM through the rate limiter and save the reply to the cache. Record cache hit / miss (D15).
6. Extract the SQL from the reply (strip code fences and explanations).
7. Run the generated SQL read-only, with a timeout. An error or timeout counts as **wrong**; the error message is recorded.
8. Run the correct SQL on the same database.
9. Compare the two results with the correctness rule (D14) → right / wrong.
10. Write one JSONL log line: question ID, question, correct SQL, generated SQL, right/wrong, error, tokens, time, cache hit, model ID, date.

**End of run**

11. Print the score (right ÷ N), plus the count of error failures vs. wrong-result failures.

### D14: Correctness rule

Generated results **match** the correct results only if all of these hold:

| Aspect | Rule |
|---|---|
| Row order | Ignored, **unless the correct SQL has `ORDER BY`**, in which case order must match. (`GROUP BY` alone does not define an order.) |
| Duplicate rows | **Count.** Rows are compared as multisets: `Rock, Rock, Jazz` ≠ `Rock, Jazz`. |
| Column order | Ignored: the same columns in a different order match. |
| Extra or missing columns | **No match.** |
| Floating-point values | Equal after rounding to **2 decimal places**. |
| Both results empty | Match, but logged as an **empty match** so trivially empty answers can be counted. |

## Open

| # | Question | Notes |
|---|---|---|
| O5 | Cache expiry: user wants entries to expire "in a reasonable time". What duration, and does expiry conflict with reproducible reruns? | Key decided (D16). |
| O7 | Colab stretch (D9): trained truly from scratch, or starting from a small pretrained model? The second is fine-tuning (D8). | Decide before starting the stretch. |

## Future scope

- Paid LLMs (D5).
- Fine-tuning (D8).
