# Follow-on study: pre-specification, version 1 (steps 5 and 6)

Fixed 22 December 2026. Outside the dissertation. Written by the AI assistant; **not yet read or approved by the
author, and not seen by the chair.** It is "pre-specified", not registered anywhere.

The SHA-256 of this file is recorded in `FollowOn_Run_Log.md` at the time of writing. Any later change is made as
a new version with a new hash; this file is not edited.

## 1. Status

**No learner has been built and none is to be built under this version**, because the headroom gate of step 3 was
not passed (`notes/Step3_Headroom_Gate_Result_2026-12-22.md`). The hypotheses below are **conditional**: they
apply only to a problem that first passes the gate in section 2. They are written now so that the criteria exist
before any learner or any result does.

## 2. The gate a problem must pass before any learner is built

Measured with no learner, on development seeds only:

- **Q.** The best classical method that meets the deadline is at least **10%** below the best achievable value
  (median over at least 100 instances). "Best classical method" includes relax and round, greedy, local search or
  annealing, and trunk reservation where the problem is dynamic.
- **T.** The method that defines "best achievable" cannot meet the decision deadline at the target size. The
  deadline is **1 second** unless a practitioner source gives another; it is stated before measuring.

Both must hold. If Q fails, stop: no learner. If Q holds and T fails, the recommendation is the exact method.

## 3. Conditional hypotheses

Let V be the value of a plan, V* the certified optimum (or, where it cannot be certified, the best bound, named as
such), and C the best comparator in section 4 that meets the deadline.

| | Hypothesis | Test | Decision rule |
|---|---|---|---|
| **F1** Not worse | The learner's plans are within 5% of the certified optimum | Paired, per held-out instance: ratio V / V* | Supported if the lower end of the one-sided 95% interval of the mean ratio is above 0.95 |
| **F2** Better where it should be | On a problem that passed the gate, the learner beats the best comparator by at least 10% | Paired, per held-out instance: (V_learner − V_C) / V_C | Supported if the mean is at least 0.10 **and** the two-sided 95% interval excludes zero. A positive mean below 0.10 is reported as "smaller than the pre-specified margin" |
| **F3** In time | The learner returns its plan within the deadline at the target size | Wall-clock time per plan, same machine as the comparators | Supported if the 95th percentile is under the deadline |
| **F4** Learned something | The learner does not simply reproduce the one-line rule | Share of decisions on which it differs from the greedy rule | Reported, not tested. If it agrees on over 85% of decisions, the result is reported as "re-learned the rule" (the figure Wu, Zhao and Arora found for a GFlowNet) |
| **F5** Sampler plus repair | The sampler's variety helps a classical repair step | Three arms: sampler + repair; repair alone from random starts; reward-maximizing learner + repair | Supported only if sampler + repair beats **both** other arms, same rule as F2 |

Direction is stated for each. A result in the opposite direction is reported as such, with its interval.

**These are not H1 to H4 of the dissertation**, which stay as approved with their recorded outcomes.

## 4. Comparators (all must exist and be run on the same instances and budget)

| Comparator | Exists today? |
|---|---|
| Certified optimum: integer program, HiGHS through `scipy.optimize.milp` | Yes, `step3/alloc_model.py`; equals enumeration on 40 small instances |
| Relax and round | Yes |
| Greedy by value per memory; worst-served-first | Yes |
| First come, first served (the simulator's own behaviour) | Yes |
| Local search and simulated annealing | In the thesis code (`src/joint.py`, `src/enumfree.py`); **not yet ported** to this model |
| Trunk reservation; exact dynamic programme (small cases) | Yes, `step3/mdp_dynamic.py` |
| A reward-maximizing learner with an entropy bonus (soft reinforcement learning) | **No.** To be written only if a problem passes the gate. No reinforcement-learning library is installed |
| RELiQ (the published learned router) | **No.** Its code has not been downloaded; that needs the author's permission. Until then any claim is limited to "not compared with RELiQ" |
| A classical method that models chance (for problems with uncertain outcomes) | **No.** Owed before any such problem is tested (the gap Ni and Ho leave open) |

A comparator that has not been tuned is labelled "untuned" in every table.

## 5. Data and seeds

Register: `protocol/seeds.json`.

- Development: simulator seeds 42 to 45; abstract instances from base 20261222 (static), 20261223 and 20261224
  (timing). These may be looked at freely.
- Held out: simulator seeds 5000 to 5199; 1,000 abstract instances from base 20270101. **Not generated, not run,
  not looked at.** They are used once, after a later version of this file names the analysis.
- The dissertation's seeds (42 to 61 stored; 1000 to 1319 held out) are not reused for any follow-on claim.

## 6. Sample size

For a paired comparison, n = ((z_(1−α/2) + z_(1−β)) × s_d / δ)², with s_d the standard deviation of the paired
differences and δ the difference to detect (the usual normal-approximation formula; I give it from memory of
standard texts such as Cohen, 1988, and have not re-checked the page).

- **Abstract instances.** Planning value from step 3: s_d between 0.00 and 0.11 of the optimum across the 18
  unweighted combinations (relax and round against greedy). For δ = 0.10, two-sided 5%, power 0.90, that gives at
  most **12 instances**. Instances cost milliseconds, so **at least 200 held-out instances per combination** will
  be used, which also allows the gap to be estimated, not only tested.
- **Simulator episodes.** Only two seeds exist per setting (for example 423 and 446 pairs on one route), which is
  too few to estimate s_d. **The number of episodes is not fixed in this version.** It is to be set from at least
  20 development-seed episodes per arm before any held-out seed is run.

## 7. Day-one habits (step 6)

| Habit | State on 22 December 2026 |
|---|---|
| Criteria fixed before results | This file; gate thresholds logged at 21:57 before any step 3 code ran |
| Predictions before data, outcome beside them | `FollowOn_Run_Log.md`: 34 predictions so far (P1 to P6, R1 to R4, S1 to S5, A1 to A4, B1 to B4, G1 to G3 with G2b, D1, the overall gate prediction, L1 to L5), each marked held, contradicted or not answerable |
| Certified baselines | Integer programs checked against enumeration; dynamic programme against Erlang B |
| Held-out data | Named above, untouched |
| Environment recorded | `protocol/requirements_lock_2026-12-22.txt` (39 packages; Python 3.12.14; macOS 26.6.2; Apple M5 Max) |
| Tests | `step3/test_alloc_model.py` (run before each results run) |
| Checksums | `protocol/MANIFEST_sha256_2026-12-22.txt` covers every script and result file of the follow-on |
| Version control | **Not done.** The follow-on folder is outside the repository's tracked list (`.gitignore` is a whitelist) and nothing is committed without the author's word. The manifest stands in until then |
| Post hoc analyses labelled | Three so far (relax and round; 1%-gap timing; five customers per node), each marked in the log and the notes |
| Independent check | **Not done.** Everything here was written and checked by one AI assistant. A second reader is owed |

## 8. What would change this plan

- A practitioner source for the decision deadline, the number of concurrent customers, or the objective.
- The author's choice of problem (see `notes/Step4_Problem_Choice_2026-12-22.md`).
- The chair's direction, if the follow-on is to become a paper or a later study.
