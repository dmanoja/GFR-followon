# Code review of the follow-on scripts, 26 December 2026

Follow-on study, **outside the dissertation**. Asked by the author: "review all the files for any technical
glitches". Every figure here is in `FollowOn_Run_Log.md` (entries of 26 December) with the file it came from.

## How the review was done

- Three independent AI reviewers each read one group of scripts. They were given the code and not my conclusions.
- I then re-checked their main findings myself, by reading the simulator's source, by re-running, or both.
  Where I did not re-check, the log says "reviewer only".
- No person has reviewed the code. An AI review is not a substitute for that.

## The short answer

1. **No headline conclusion changes.** No gate passed; no learner is justified.
2. **One finding matters to the thesis record.** The setting for link quality reaches only the fidelity the
   simulator *tracks*; the simulated states stay at the default. It is in the thesis runner too.
3. **Five statements I made on 24 December were wrong or too strong** and are corrected below.
4. **Every stored result regenerates from its recorded seed**, and every figure logged on 24 December now
   reproduces from a saved script.

## 1. The link-quality setting is only half applied

The scripts, and the thesis runner (`src/surrogate.py`, line 110), set link fidelity to 0.99 with one call. That
call changes the number the simulator tracks and reports. It does not change a second copy of the value, which
stays at 0.85 and is what the simulator uses to build the actual state of each new pair.

Read back on both simulator versions after the call: tracked 0.99, state-builder 0.85.

A controlled check (same episodes with and without the second copy corrected; pairs counted, seed 42 / seed 43):

| Case | Purification runs? | 1.0.0 | 1.3.1 |
|---|---|---|---|
| One hop | No | 553 / 566, unchanged | 553 / 566, unchanged |
| Two requests, three hops | No | unchanged | unchanged |
| Two hops, requested 0.95 | Yes | 0 / 0, unchanged | 140 / 147 becomes 189 / 212 |
| Four hops, requested 0.85 | Yes | 0 / 0, unchanged | 110 / 86 becomes 168 / 169 |

In plain words:

- **Without purification nothing moves.** The state is never consulted, because swaps always succeed.
- **With purification the counts depend on the defect.** A purification round succeeds or fails on the real
  states, and states at 0.85 fail more often.
- **The purification counts of 24 December** (cases H and J, the three-arm tables, the Experiment B episode)
  were all produced in this mixed configuration. The finding that version 1.0.0 does not count purified pairs
  does not depend on it.
- **Fidelity in these runs is a book-kept number**, not something measured from the state.

Thesis side: chair report section 164 and a dated entry in the thesis run log. The stored thesis results without
purification (5,056 of 5,116 episodes) are not expected to change, but that is by analogy: no thesis episode was
re-run.

## 2. Corrections to the note of 24 December

| In `Sequence_0_to_5_Results_2026-12-24.md` | Correct reading |
|---|---|
| A plan that ignores chance is up to 26.44% below the optimum | 15% to 27%, depending on how ties between equally good plans are broken |
| 20 nodes: gap to the bound 5% or more in 11 of 16 settings, 0.6% to 10.7% | The bound had not converged. With five times the steps: 10 of 16, 0.5% to 9.7%. It may fall further. "Not settled" stands |
| 10 nodes: the bound is 4.4% to 8.0% above the optimum at the median | 1.85% to 6.25% with ten times the steps |
| Case C on 1.0.0: the second request delivers nothing | All pairs are credited to one request label; the route that delivers is the second one |
| (in the log) a possible small downward bias in my chain simulator | Withdrawn. I had reused one seed across all cases, so the ten checks were not independent |

Unchanged: the 10-node policy is 0.09% to 0.77% below the exact optimum at the median, 3.13% in the worst
instance. That is the figure the conclusion rests on.

## 3. Limits on the word "exact"

- The static optimum is over each customer's 8 best routes, not all routes. With all routes the optimum is higher
  in 36 of 3,600 instances and the setting medians do not change (reviewer only).
- The solver stops at a relative gap of 0.01%. At 20 nodes this makes no visible difference (reviewer only).

## 4. Script faults fixed (no stored result changes)

- `sim_check/read_regression.py` now lists every case and refuses a file filed under the wrong simulator version.
- `sim_check/run_jobs.py` and `run_regression.py` now remove an old result before a job starts and report failures.
- `sim_check/trace_events.py`: its docstring now says its purification record is always empty.
- `step3/check_reward_structure.py`: its docstring now says what the script actually tests.
- `business/break_even.py`: mean columns added beside the median.
- New analysis scripts, because the figures of 24 December had come from unsaved code:
  `step3/analyse_confirm.py`, `step3_stochastic/analyse_stoch.py`, `step4_dynamic/analyse_dynamic.py`,
  `step4_dynamic/u2_convergence.py`.
- New option `--fix-encoding` in `sim_check/route_capacity.py`, off by default.

## 5. Known and left as they are

- The simulator's version string reads "unknown" in every output; the recorded package path identifies the version.
- The literature search script would cut off a very large result set. That did not happen in the run of 22 December
  (reviewer only). The code that removed duplicate records is not in the folder.
- Case K on 1.0.0 (473 / 495 pairs for the surviving request) is still unexplained.

## 6. What was not reviewed

- The thesis code under `src/`, apart from the one function the Experiment B trace calls.
- Whether the booking model matches the simulator beyond the replay of 24 December.
- The notes and the literature reading notes, as prose.
