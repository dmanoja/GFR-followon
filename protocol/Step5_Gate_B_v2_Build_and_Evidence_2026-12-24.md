# Gate B, version 2: the build gate and the evidence gate, kept apart. Pre-specification.

Written 24 December 2026 after a third outside review. It replaces
`Step5_Gate_B_Scalable_PreSpecification_2026-12-24.md` (kept unchanged, hash in the run log). No threshold in it
was changed after a result: the 5% figure, the instance counts and the routes are those of the first version.
What is new: the two gates are named and separated, a bounded pilot with a stopping rule is required, a third
route by decision time is spelled out, and the status wording is fixed.
This file is not to be edited after its hash is recorded in `FollowOn_Run_Log.md`.

Gate A stays the rule wherever an exact solution can be computed.

## Build gate: is there enough of a case to implement a learner at all?

It does not ask for proof that a learner will win. It asks for a stated, checkable reason to think the strongest
classical methods leave something on the table. All five conditions, and at least one route.

Conditions:

1. **A defined decision problem**: instance generator, settings, objective and seeds written down before any
   run; seeds not used before.
2. **A stated source of reusable structure**: what the learner would learn once and reuse (for example the same
   network under many demand patterns), written before the run.
3. **A fixed classical comparison set**: first come, first served with fallback; the mean-rate plan (relax and
   round or fixed bid prices); a state-aware classical method (re-planning each slot, or state-dependent bid
   prices from the node-by-node decomposition); any method the literature gives for that exact problem.
4. **A setting a provider could face**: memory scarce, several customers at once.
5. **A bounded pilot with a stopping rule**: the computing budget, the number of training runs and the result
   that ends the pilot are written before it starts.

Routes (one is enough). Each is a measurement, not an argument. I keep this stricter than the review's wording
("a credible reason existing classical approaches may be inadequate"), because a reason without a measurement is
how the earlier search for a problem went on.

- **Route 1, room by construction.** A slow classical method earns 5% or more above the best fast classical
  policy at the median of a setting, on at least 30 new instances, scored on the same random draws.
- **Route 2, room by bound and trend.** (a) The gap between the best validated upper bound and the best
  classical policy is 5% or more at the median; and (b) on at least three sizes where the exact optimum can be
  computed, the bound's looseness is measured and its trend, carried to the target size, leaves 5% or more
  unexplained, and the classical policy's gap to the exact optimum rises with size across those sizes.
- **Route 3, time per decision.** The classical method that reaches the quality (within 5% of the best known)
  takes longer per decision, at the target size and on stated hardware, than a decision deadline fixed
  beforehand from a stated source, AND every classical method that meets the deadline is 5% or more below it.

The 5% is a detectability figure of mine (5 points of success rate needs about 900 requests per arm in the
simulator), not a figure from practice. A sourced figure replaces it before a run, never after.

## Evidence gate: has a learner shown incremental value?

1. New instances and new seeds, never used in training or tuning.
2. The same information and the same action set for the learner and the classical methods.
3. The same time per decision, and the learner's training cost stated.
4. The learner is 5% or more above the STRONGEST classical method of the comparison set at the median of the
   named setting, with an interval for the paired difference that excludes zero, over repeated seeds.
5. The result holds in both network families.
6. A smaller difference is reported as "not shown to differ", with the interval. One good run, or a win over a
   weak baseline, establishes nothing.

## Status on 24 December 2026

| Problem | Build gate | Why |
|---|---|---|
| Static plans, 20 nodes | Not passed under Gate A | relax and round within 1.34% of the exact optimum at the median (worst instance 9.15%) |
| Stochastic window, 3 or 4 customers | Not passed under Gate A | re-planning each slot within 0.10% (worst instance 4.47%); it takes about 0.1 to 0.2 ms per slot |
| Changing network, 10 nodes | Not passed under Gate A | state-dependent bid prices within 0.77% (worst instance 3.13%) |
| Changing network, 20 nodes | **Not passed; not fully evaluated** | Route 2(a) holds in 11 of 16 settings, 2(b) has one size, not three. Route 3 has no case: the best classical policy decides in about 5 microseconds. Route 1 not tried. |
| Stochastic window, more customers | **Not evaluated** | listing every joint choice grows as 11 to the power of the number of customers (25.9 billion at ten), so neither the exact optimum nor this re-planner exists there; a non-listing classical re-planner has not been built or scored |

"Not passed" here is a statement about these problems at these sizes. It is not evidence about GFlowNets in
general.
