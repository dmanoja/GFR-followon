# The gate for building a learner at sizes where no exact optimum can be computed ("Gate B"). Pre-specification.

Written 24 December 2026 after a second outside review pointed out that the gate of the same day ("Gate A":
room must be shown against a proven optimum) can never pass at 20 nodes, because no exact optimum exists there.
Nothing has been run under this gate. It is written now so that it cannot be shaped later by a result.
This file is not to be edited after its hash is recorded in `FollowOn_Run_Log.md`; a change means a new file.

## What stays as it is

Gate A stays the rule wherever an exact solution can be computed. It was not passed on 24 December.
Gate B does not reopen any problem closed under Gate A.

## One change to what the reviewer proposed

The review says a GFlowNet "should only be considered if it demonstrates incremental value against the strongest
available classical approach". That cannot be a condition for BUILDING a learner, because it can only be measured
after one is built. So Gate B has two parts: one before building, one before claiming anything.

## Gate B1: before a learner is built (evidence that room exists)

All of the conditions in the first list, and at least one route from the second.

Conditions that always apply:

1. The problem, its instance generator, its settings and its seeds are written down before any run, and the
   seeds have not been used before.
2. The classical comparison set is fixed beforehand and holds at least: first come, first served with fallback;
   the mean-rate plan (relax and round or fixed bid prices); a state-aware classical method (re-planning each
   slot, or state-dependent bid prices from the node-by-node decomposition); and any method the literature gives
   for that exact problem.
3. The size of gain looked for is 5% at the median of a named setting. This is a detectability figure of mine
   (5 points of success rate needs about 900 requests per arm in the simulator), not a figure from practice. If
   a figure from an operator or a standard is found, it replaces the 5% before the run, not after.
4. The setting is one a provider could face: memory scarce, several customers at once.

Routes (one is enough):

- **Route 1, by construction.** A classical method given far more computing time per decision than the fast
  policies (for example a look-ahead by simulation on top of the best fast policy) earns 5% or more above the
  best fast classical policy at the median of a setting, on at least 30 new instances, with the two scored on
  the same random draws. This proves room above the fast policies. It also shows a classical method can take
  it, so the only case left for a learner is speed: the slow method must be too slow to run at the rate
  requests arrive. The time allowed per decision has to be fixed from a stated source before the run; no such
  figure has been found yet, and without it Route 1 cannot be used.
- **Route 2, by bound and trend.** Both of:
  (a) the gap between the best validated upper bound and the best classical policy is 5% or more at the median;
  (b) on at least three sizes where the exact optimum CAN be computed, the looseness of that bound is measured
      and its trend with size, carried to the target size, leaves 5% or more of the gap unexplained, AND the
      gap between the best classical policy and the exact optimum rises with size across those three sizes.
  A gap to a bound without (b) does not pass. On 24 December it was 5 to 11% at 20 nodes while the bound was
  4 to 8% loose at 10 nodes and the classical policy was within 1% there, so Route 2 is not passed today.

## Gate B2: before anything is claimed for a learner

1. New instances and new seeds, never used in training or tuning.
2. The same time per decision for the learner and the classical methods, and the learner's training cost stated.
3. The learner is 5% or more above the best classical method at the median of the named setting, with an
   interval for the paired difference that excludes zero.
4. The result holds in both network families (small-world and random).
5. If the difference is smaller, it is reported as "not shown to differ", with the interval, and not as a tie.

## What this gate cannot do

It cannot show that a learner is useful in practice; that needs a figure for what a provider gains from a 5%
improvement, and none is derivable from this study.
