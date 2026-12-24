# Step 2 of the sequence: confirmation of the joint-planning result. Pre-specification.

Written 24 December 2026 before any confirmation instance was generated or any replay episode was run.
This file is not to be edited after its hash is recorded in `FollowOn_Run_Log.md`; a change means a new file.

## Why

On 22 December the "relax and round" method (linear program, round down, fill greedily) was added AFTER the first
results were seen, and the 20 to 49% gain of joint planning over first come, first served was measured in the
planning model only. Both are exploratory until confirmed.

## Part A. Confirmation in the planning model, on instances not seen before

- Script `step3/confirm_static.py`. Same 36 settings as `step3/headroom_static.py` (two network types, 10/20/50
  memories per node, 5/10/20 customers, equal and unequal weights), 20 nodes, 100 instances per setting, 20 arrival
  orders per instance for the first-come rules.
- Instance seeds: base **20261231** (new; never used). The held-out base 20270101 stays untouched.
- No change to `step3/alloc_model.py` (checksum in the manifest of 24 December).

Criteria, all fixed now. "Gap" is 1 minus rule/optimum; medians are taken within a setting.

| | Criterion | Development value (22 December) |
|---|---|---|
| K1 | Relax and round gives a feasible plan on every instance | all feasible |
| K2 | Relax and round: median gap at most 2.0% in every setting | 0 to 1.3% |
| K3 | Relax and round: worst single instance at most 12% | 7.2% |
| K4 | First come, first served (shortest route, all or nothing): median gap at least 12% in every setting whose development median was at least 15% | 16.9 to 37.1% in those settings |
| K5 | Plain greedy: median gap at most 12% in every setting | 0 to 9.9% |
| K6 | Exact optimum proven within 60 s on every instance | all proven |

Confirmed means all six hold. Any failure is reported as a failure with the setting named.

## Part B. Replay in the simulator

- Network: the 8-router network of `sim_check/` (links 0-2, 1-2, 2-3, 3-4, 3-5, 0-6, 6-7, 7-4), attenuation 3.0,
  one-second window, coherence 0.1 s, raw fidelity 0.99, target fidelity 0.85, applications on BOTH ends.
  Routers 2 and 3 hold R memories; all others hold 50.
- Simulator version: sequence 1.0.0, the version on which the delivery rates in `step3/rates_from_step2.json` were
  measured. If the regression matrix of step 1 shows a difference above 5% between 1.0.0 and 1.3.1 on its
  unchanged cases, one instance is repeated on 1.3.1 as a cross-check.
- Seeds 44 and 45 (development seeds; not the held-out 5000 to 5199).
- Four instances, each customer asking for 5 memories:

| Instance | R | Customers (start, end) |
|---|---|---|
| I1 | 20 | (0,4), (1,5), (1,4) |
| I2 | 15 | (0,4), (1,5) |
| I3 | 20 | (0,5), (1,4), (2,3) |
| I4 | 10 | (0,5), (1,4), (1,3), (2,4) |

- Plans replayed for each instance: (a) first come, first served on the shortest route, all or nothing, for EVERY
  arrival order (orders that lead to the same plan are run once and weighted by how many orders give it);
  (b) plain greedy; (c) relax and round; (d) exact optimum for the total; (e) exact optimum for the smallest share.
  Identical plans are run once.
- Each plan is entered as hand-fixed requests (`route:memories`) through `sim_check/route_capacity.py`.
  For (a) the full requests are submitted in the arrival order and the SIMULATOR approves or rejects them.
- Measures: pairs counted per customer in the window; total; smallest share, where a customer's share is its
  count divided by what one 5-memory request delivers alone at its hop count (mean of the two seeds on file:
  559.5, 480.5, 434.5 pairs at 1, 2, 3 hops).

This is a replay check on four hand-built instances and two seeds. It is not a powered estimate and its
instances were built to make memory scarce; it says whether the planning model's ordering and rough size survive
in the simulator, nothing more.

Expectations, fixed now:

| | Expectation | How sure |
|---|---|---|
| RP1 | In every instance the exact plan's simulated total is at least the first-come mean, and the simulated gain is within 10 percentage points of the model's gain | 75% |
| RP2 | Requests of 1 or 2 memories deliver 10 to 30% less than the model's proportional rate | 70% |
| RP3 | Every request of plans (b) to (e) is approved by the simulator | 85% |
| RP4 | The two seeds differ by under 5% in total for every plan | 85% |
| RP5 | Relax and round is within 5% of the exact plan in simulated total in every instance | 75% |
