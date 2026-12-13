# Patient Zero: second-round code review (the rewrite)

2026-12-13. Fresh clone of `carrier3rd/patient-zero` at `a3813d5`. No pulls run, no data, private repo or working
folder touched, nothing pushed. `tests/test_pipeline.py` passes. Two real `claude -p` calls were made (Haiku, invented
items). Scratch scripts sit beside the clone: `r2_cases.py`, `r2_main.py`, `r2_call.py`.

**Short answer:** the E arithmetic in `score.py` matches constants v6 A-D and addendum A3. The problems are in the
coding step (not blind in practice, and it runs as a full agent), in three verdict rules (H3, H4 overall, H1
undetermined), and in the chain's "done" tests. Fix 1-4 before the chain reaches coding.

## Findings

### Blocker

**1. The coder is a full Claude Code agent, not an isolated classifier.** `tools/code_items.py:52` runs
`claude -p --model ... --json-schema` with no tool, settings or directory limits, and the chain starts it with
`cwd=ROOT` (`chain_option_c.py:60`). Probe call from the clone: the session reported the owner's global `CLAUDE.md`
loaded (it names the Hasan archive, an antisemitism labelling tool, the DGG interest) and tools `Agent, Bash, Edit,
Read, Write, PowerShell, ...` plus MCP. The schema call took 3 turns and carried about 46,000 context tokens for three
short items. Consequences: (a) the coder is not blind to who runs the study and why; in the real project folder the
project `CLAUDE.md` and project memory may load too (not testable from a clone); (b) untrusted Reddit text is fed to
an agent that has shell and file tools; (c) roughly 46k tokens of overhead per call on Opus, times 200+ calls.
Fix: run from an empty temp folder with tools off and settings ignored, then repeat the probe to confirm:
```python
["claude", "-p", "--model", model, "--tools", "", "--restricted", "--strict-mcp-config",
 "--no-session-persistence", "--system-prompt", "You code text items. Output JSON only.",
 "--output-format", "json", "--json-schema", json.dumps(schema)]   # plus cwd=<empty temp dir>
```
(`--bare` will not work on the plan: it needs an API key.)

### Should-fix (before coding starts)

**2. Batches are sorted by group and time.** `prefilter.py:77-79` writes audience before comparison, account by
account; `code_items.py:72-80` batches in file order. Every batch is all-audience or all-comparison, so any batch
context effect or drift is confounded with group, the exact contrast E measures. Fix: after line 69,
`random.Random(f"{C.SAMPLE_SEED}:code").shuffle(todo)` over a sorted list (stable across resumes).

**3. Text cut at 1,500 characters** (`code_items.py:43`). The prefilter matched the full text; if the keyword sits
later, the coder sees no mention and returns `not`. Long items are undercounted, and not equally per group. Fix: send
a window around the first prefilter match, or the full text with smaller batches for long items. Record the rule as a
constant.

**4. Codes can misalign silently.** `code_items.py:59` checks only length and vocabulary. With 50 items per call a
skipped or merged item still returns 50 valid codes, shifted. Item text can itself contain `[7]`-style markers or
blank lines. Fix: schema of objects `{"i": int, "code": ...}`, verify `i == 1..n`, wrap items in delimiters, batch
of about 20.

**5. A poison batch stops the chain for good.** Any batch that fails the same way every time (a refusal, a lone
surrogate that cannot be encoded for stdin, a truncated last line in `coded.jsonl` crashing the resume at
`code_items.py:68`) is retried 3 times, then 12 chain attempts over about 18.5 hours, then given up
(`code_items.py:82-91`, `chain_option_c.py:49-70`). Fix: on the third failure split the batch in half, down to one
item coded `uncodable` and counted; skip an unparsable last line on resume.

**6. "DONE" is not tied to the input.** `chain_option_c.py:116-120` trusts any `DONE` in `<out>.STATUS.txt`. If
`items.jsonl` is rebuilt after a fix, or a `--limit` test wrote DONE, coding is skipped and a stale `coded.jsonl`
goes to scoring. Empty `items.jsonl` gives `DONE 0/0` (`code_items.py:99`) and the chain moves on; the agreement
file is then a lone newline (`chain_option_c.py:127`), `json.loads` crashes (`code_items.py:65`) and the chain burns
its 12 retries. Fix: done = every `(id, target)` of the items file is present in the output; stop loudly on zero items.

**7. Prefilter can leave half its outputs, or read nothing, without an error.** Only `items.jsonl` is written
atomically (`prefilter.py:99`); the chain skips prefilter if that one file exists (`chain_option_c.py:108`). A kill
during passes 2-3 leaves no `recall_by_target.jsonl`, and recall coding then fails 12 times. Also `read()` returns
silently when a zip is missing (`prefilter.py:43-44`) and reads only the first member (`:46`); bad JSON lines are
dropped uncounted (`:50-51`). A path mismatch with `pull_histories.py` (its docstring line 6 and its call at line 48
disagree about the folder) would yield an empty, "successful" run. Fix: write every output to `.tmp`, rename
`counts.json` last, have the chain test `counts.json`; exit if any of the four zips is missing, has more than one
member, or `n_items == 0`.

**8. H3 ranks narratives that are too few to call or excluded, and breaks ties by dictionary order**
(`score.py:167-172`). Worked run (`r2_main.py`): N1 and N4 with no items (E = 1.0 each), N5 with audience 0 -> 3 and
comparison 5 -> 0 (too few, E = 77), N2/N3 at 17.2. Code returns `rank_of_N4: 5`, verdict "against". N4 ties N1 and
loses only because N1 comes first; a noise E of 77 tops the ranking. PREDICTIONS H3 does not say how too-few
narratives rank. Fix (addendum before data): rank only scorable narratives, use average ranks, verdict "untestable"
if N4 itself is too few.

**9. H4 overall says "against" when it is untestable.** `score.py:201` is `not any(supported)`. Same run: both N2
and N3 had 4 pre items, both `untestable: True`, `H4_overall_against: True`. Likely in real data: N2 broke a day
before t0. Fix: `"untestable" if all untestable, "against" if none supported and at least one testable`. Also
`sc is None` (no comparison post items) passes the comparison test (`:199`), and there is no minimum on post items:
1 of 1 scores 100%.

**10. H1 "undetermined" overrides a settled "follows", and "ran" is not defined** (`lookup_log.py:136-138`). If a
Reddit or Bluesky post is logged 12 h or more before t0 and X was never searched, the verdict is `undetermined`,
although no X result could undo "follows". That makes "against" (2 or fewer follow) easier to reach, which the
constants comment (`constants.py:250-252`) does not mention. And `x_ran` is true for any X row, including a logged
"search blocked" attempt (LOOKUPS.md rule 2 says log everything), which then scores `leads_or_ties`: the case finding
E was meant to stop. Fix: add a `blocked: true` field; `x_ran` = at least one non-blocked X origin row; apply
`undetermined` only where the verdict would otherwise be `leads_or_ties`. Needs an addendum line. The platform
restriction itself (`:127-128`) matches PREDICTIONS H1. No field separates N3's 3a from 3b claims in the log.

**11. Agreement pass repeats finding F.** `chain_option_c.py:123-127` draws 200 lines from all 18 targets (about 11
each), so "kappa per narrative" (CODING.md) cannot be computed. It is also the same model with the same prompt, so
it measures repeatability, not correctness. Fix: a fixed number per narrative; keep the owner hand-check.

**12. Verdicts in PREDICTIONS that no code computes; study values outside the hash-checked module.**
Defined, never used: `RECALL_MIN`, `PLACEBO_SALIENCE_MIN`, `H1_SUPPORT_MIN`, `H1_AGAINST_MAX`,
`COVERAGE_GAP_MAX_HOURS`, `COMPARISON_SAMPLE`. So there is no per-narrative recall estimate, no salience verdict
(`score.py:178` counts, over the whole window, and never compares), no H1 overall verdict, no coverage check.
Outside constants: the coding rules `RULES`/`GUIDE_N` (`code_items.py:17-29`), batch 50, the 1,500 cut, the
agreement 200 and seed (`chain_option_c.py:126`), and t0 itself (`score.py:120` reads any `--t0` file;
`lookup_log.py` reads a different one). `code_items.py` imports constants (`:15`) but never checks the hash.
`--exclude` accepts unknown names silently (`score.py:122`: `["N9_typo"]` ran without complaint).

### Notes

13. `score.py:126-130` does not dedupe `(id, target)` or check that `coded.jsonl` covers `items.jsonl`.
14. `coder` stores the alias (`code_items.py:93`); the resolved id is in the output's `modelUsage`.
15. The rule as written lets thin comparison data score "supported": audience 20 -> 40, comparison 5 -> 0 gives
    E = 21.7, interval 8.4-44.8, supported (`r2_cases.py`). Pre-trend with an empty comparison pre-window reduces to
    the audience-only test (3 -> 9 gives 2.71, flags). Both follow A3 literally; say so in the write-up.
16. `E_unsmoothed` is also blank when comparison post = 0 (`score.py:80`); constants say only "both pre counts > 0".
17. `prefilter.py:74,122`: a comment without `link_id` joins a `None` thread (happens in the test data, not expected
    in real data). Per-target recall sees only threads that already have a hit, so it is an upper bound.
18. `recall.jsonl` (the pooled 400, `prefilter.py:100-114`) is still written but nothing codes it.
19. `withdraws_H2_credit` is a flag only; the printed H2 verdict does not change (`score.py:183`).
20. The bootstrap ignores the 1:1 matching (resamples groups independently). Onset hourly plots (v6 C) and the N3
    Oct 6 sensitivity run are not implemented. Histories have no "already running" check (`chain_option_c.py:101`).
    The chain docstring stops at step 3. Tests cover none of H3, H4, placebo rules, exclusion, or `lookup_log`.

## Checked and found correct
- **E** (`score.py:37-39, 79`): 280 -> 420 vs 7 -> 11 gives 0.978 by hand and in code (unsmoothed 0.955); SMOOTH
  resolves to 0.5. `MIN_COMPARISON_ITEMS` and `MIN_POST_ITEMS` at `:84`. `supported()` at `:90-92` matches H2.
- **Pre-trend** ratio, week split and "untestable" (`:53, 82-87`). **Spread** excludes r/Hasan_Piker for both groups
  with the same bars (`:138-146`). **Onset secondary** windows (`:147-156`). **Placebo** null, above and untestable
  rules (`:157-183`) match G2. **Excluded** counts as not supported (`:145`). **H2** cutoffs (`:163-166`). **H3**
  verdict wording matches "4th or 5th" (ties aside). **H4** windows, 14-day post, comparison-share rule (`:188-199`).
- **Bootstrap** (`:59-72`): multinomial account weights are correct, the groups get independent draws, indices 100
  and 1899 of 2,000 are symmetric. At 3,000 x 2,000: 0.8 s, 56 MB peak.
- **Prefilter**: thread ids consistent (`t3_` + post id vs `link_id`); both reservoirs are correct; string seeds are
  deterministic in Python 3; the partial-pull guard works (`:63`); memory is bounded by the samples and thread sets.
- **Schema call**: `--json-schema` exists (CLI 2.1.346), `structured_output` came back as expected; `claude` is a
  real `.exe`, so the list call works on Windows.
- **Usage limit**: a limit reply fails parsing, the run writes STOPPED, and the chain retries with back-off for
  about 18.5 h, resuming without recoding. A weekly limit outlasts that; rerun the chain.
- **Constants**: no later block fails to override (`SMOOTH`, `AUDIENCE_SAMPLE`, `SAMPLE_SEED`, `COMPARISON_*`); no
  constant is used in code without being defined.
