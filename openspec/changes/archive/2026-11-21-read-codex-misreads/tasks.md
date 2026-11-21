# Tasks

## 1. Verdicts

- [x] 1.1 The review step reads "have … reviewed" across up to 80 characters; verified by an L0 case from the recorded sol run and a negative without a review
- [x] 1.2 Supervise reads the review-side blocker count only where the review has the section; verified by an L0 case from the recorded terra review's shape, with and without the section
- [x] 1.3 Reference ids read wherever an entry puts them, and `verdict_references_kept` gates `litsearch_snowball` (M4); verified by L0 cases from the recorded sol entry shape, and by the 13 recorded runs: sol 0 of 3, every other model 10 of 10
- [x] 1.4 Both recorded runs re-read through the fixed verdicts pass their gates; no model call

## 2. Gates

- [x] 2.1 `uv run poe test`, `uv run poe cov`, `uv run poe specs`, `python3 scripts/sync_shared.py --check` green
