# Test findings, 2026-12-13

Unit tests written by a background agent (branch `tests-2026-12-13`, merged), synthetic data only. Run:
`C:/Users/carri/kwwaves_local/venv/Scripts/python.exe -I -m unittest discover -s tests` (~20 s; plus
`python -I tests/test_pipeline.py`, a script). At first run against constants v6: 264 tests, 13 failing on real bugs.
After the fixes below and constants v7/v8: **265 tests, all pass**.

## Bugs found, and what was done
| # | where | bug | status |
|---|---|---|---|
| B1 | score.py H3 | ties ranked by dictionary order (an empty file scored "against") | fixed in v7: ties give N4 the worse rank, independent of order; only callable narratives ranked |
| B2 | score.py H4, onset | accounts outside the sample counted | fixed: every measure uses sampled accounts only |
| B3 | score.py `aud_items_all` | counted any author | fixed (same filter) |
| B4 | prefilter.py | a missing history zip read as "no items" | fixed: missing file stops the run; all zip members read |
| B5 | prefilter.py recall | comments without `link_id` formed one thread | fixed: no thread when no link_id |
| B6 | lookup_log.py H1 | 12 h test on the rounded gap (11 h 58 m = follows) | fixed: unrounded comparison |
| B7 | lookup_log.py | an ordinary account could be named on a `found: false` entry | fixed: checked on every entry |
| B8 | lookup_log.py | `post_time_utc: null` crashed | fixed |
| R2 | constants prefilters | too narrow (Israel's 9-11, PA-24, early-release, baby-shower) | fixed in v8 |
| R1 | constants prefilters | substring leaks (comparison, afraid, smarmy, plasmon, devoted, courtyard, ...) | fixed in v8 with word boundaries; the remaining broad-but-on-topic matches are pinned in `STILL_PASS_V8` |

## Surprising behaviour, decided
- S1 `R(0,0)` = 2 (0.5 per count over 7- and 14-day windows): kept; the too-few rules cover low counts.
- S2 unsmoothed E is empty when comparison post = 0: kept; that case is now "too few to call" (v7).
- S3 duplicate coded lines: now count once. S4 spread exclusion: now case-insensitive.
- S5 H3 ranking too-few/excluded narratives: fixed in v7. S7 H4 overall with nothing testable: now "untestable" (v7).
- S6 `withdraws_H2_credit` is a flag; the write-up applies it to H2 (stated in RESULTS when scored).
- S8/S9 fixed EDT offsets: right for every date these tools use (lookbacks in EDT; window times converted per post).
- S10 stance vocabulary pooled across narratives and placebos in lookup_log: accepted as a known looseness.
- S11 "undetermined" overriding an early origin: fixed in v7 (an origin >= 12 h early is "follows").

## Gaps still open
- G1: no tool computes the overall H1 verdict (`H1_SUPPORT_MIN/AGAINST_MAX`), the placebo salience verdict
  (`PLACEBO_SALIENCE_MIN`), recall against `RECALL_MIN`, or coverage against `COVERAGE_GAP_MAX_HOURS`: applied by hand
  in RESULTS (or a small `results.py` before scoring). N3's 3a/3b origins share one log target.
- Untested: `chain_option_c.py`, `code_items.py`, `pull_*.py` (network, `claude -p`, socialscope); the real index and
  salt path in `draw_samples.py`; the pull date edges: checked 2026-12-13, socialscope's `arctic.to_ts` uses US Eastern days, the same as
  `draw_samples.et_range`, so the pulls and the lookback windows line up.
