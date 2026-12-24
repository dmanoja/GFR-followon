# Step 3 of the follow-on: solve exactly, then ask how much room is left

Written 22 December 2026. No learner was built or trained. No simulation is used in this step except the
delivery rates measured in step 2. All figures are read from `step3/out/` (tables in `analysis_step3.txt`).
Everything here is the AI assistant's work and has not been reviewed by anyone else.

## The question

Before building any learned controller: **how far is a simple method from the best possible plan, and how long
does the best possible plan take to compute?** A learner can only gain the gap that exists, and it is only needed
if the exact method is too slow.

## The gate, written down before any result

A learner is justified for a problem only if **both** hold:

- **Q (quality).** The best simple rule is at least **10%** below the exact optimum (median over instances).
- **T (time).** The exact method takes longer than the decision deadline of **1 second** (the service window used
  throughout the thesis). Times are also reported against 0.1 second (the memory coherence time used).

If only Q holds, the answer is "use the exact method". If neither holds, "use the simple rule".

## The problem that was solved

Several customers each want up to 5 memories between a pair of nodes. A request on a route with *m* memories
books *m* at each end node and *2m* at each relay (this is what SeQUeNCe does). Each node has a fixed number of
memories. Routes of more than 3 hops fall below the 0.85 fidelity floor and count for nothing (confirmed in step
2). A route delivers 111.9, 96.1 or 86.9 pairs per memory per second at 1, 2 or 3 hops (measured in step 2).

Two goals were tested: the **highest total** number of pairs, and the **fairest** plan (make the worst-served
customer as well served as possible).

**Instances.** 20-node small-world and random networks; 10, 20 or 50 memories per node; 5, 10 or 20 customers;
with and without customer weights; 100 instances per combination; 3,600 in all.

**Checks on the solver before use.** Both integer programs matched an exhaustive search on 40 small instances.
The dynamic programme reproduced the Erlang B formula on three textbook cases (`step3/test_alloc_model.py`).

## What was found

### 1. Highest total: how far each method is from the best possible (median by combination)

| Method | Needs a solver? | Gap when memory is ample | Gap when memory is scarce |
|---|---|---|---|
| First come, first served on the shortest route (what the simulator does) | No | 0% to 5% | **17% to 37%** |
| The same, trying the next route and a smaller request | No | 0% to 3% | 11% to 37% |
| Greedy: next memory to the most valuable route per memory used | No | 0% to 0.1% | 4% to 9.9% |
| **Relax and round**: solve the problem allowing fractions of a memory, round down, fill greedily (added after the first results) | A linear program, about 2 milliseconds | 0% | **0% to 1.3%** |

"Ample" means 50 memories per node. "Scarce" means 10 or 20 memories per node with 10 or 20 customers. The
combinations in between (10 or 20 memories with 5 customers) are in `analysis_step3.txt`.

### 2. Fairest plan

| Method | Median gap | Mean gap |
|---|---|---|
| Worst-served customer first | 0% in 24 combinations, 9.6% to 33% in the other 12 | up to 45% |
| Relax and round (added after the first results) | **0% in every combination** | 0% to 4.4% |

### 3. Time to compute, as the network grows (5 instances per size; median seconds)

| Nodes (and customers) | Proven best | Within 1% of proven best | Relax and round |
|---|---|---|---|
| 20 | 0.013 | 0.013 | 0.002 |
| 100 | 0.013 | 0.010 | 0.002 |
| 200 | 0.36 (one instance 10 s) | 0.15 | 0.004 |
| 500 | 1.4 | 0.06 | 0.007 |
| 1,000 | **49** (one of five not proven in 60 s) | 0.54 | 0.014 |
| 1,000 nodes with 5,000 customers | not computed | 1.4 | 0.12 (plus 0.28 to list routes, once) |

Relax and round stayed within about 1.5% of the best possible at every size. Times were taken while other jobs
were running on the same machine, so they are, if anything, too high.

### 4. A network that changes: requests arriving and leaving at random

On the 8-router test network, with three kinds of customer, the best possible admission policy was computed
exactly (a dynamic programme over every state).

| Method | Gap to the best possible |
|---|---|
| Accept every request that fits | 0% at light load; **13% to 17%** at heavy load |
| Keep a fixed number of relay memories in reserve for the more valuable requests ("trunk reservation") | **0.00% to 0.26%** at every load |

The right size of reserve changes with the load, so it has to be looked up, not fixed once.

**Caveat.** This network has 27 to 159 states. The result shows the simple rule is near-optimal here. It does not
show the same on a large network.

## The verdict

| Condition | Result |
|---|---|
| **Q.** Best simple rule at least 10% below the optimum | **Not met.** Best rule with no solver: 0% to 9.9%. With relax and round: 0% to 1.3%. Changing network: 0% to 0.26%. |
| **T.** Exact method slower than 1 second | Met **only** for the fully proven optimum, from about 500 nodes. **Not met** for an answer within 1% of proven best (0.54 s at 1,000 nodes) or for relax and round (0.014 s). |

**The gate is not passed. A learner is not justified for this problem at any size tested**, up to 1,000 nodes and
5,000 customers. A linear program with rounding gets within about 1.5% of the best possible in about a tenth of a
second.

## How the predictions fared

| Prediction (written before the run) | Outcome |
|---|---|
| G1. First come, first served is at least 15% below the optimum where memory is scarce | **Held** in all 16 combinations |
| G2. Greedy is within 5% everywhere | **Wrong.** It is 6% to 10% below in 15 of 36 combinations |
| G2b. Worst-served-first is within 10% everywhere (fairness) | **Wrong.** Up to 33% below |
| G3. Proven optimum in under 1 s up to 200 nodes | **Held** on the median (one instance took 10 s) |
| D1. Changing network: simple rule within 3%; accept-all loses over 5% at heavy load | **Held** |
| Overall: the gate will not be passed | **Held** |
| L1 to L4 (added after the first results): relax and round within 3% (total) and 10% (fairness); 1%-gap answer under 1 s at 1,000 nodes | **Held** |
| L5 (added later): relax and round under 0.1 s with 5,000 customers | **Wrong** by a little: 0.12 s |

I expected a rule of thumb to be enough. It is not: plain greedy rules lose up to 10% (total) and 33% (fairness).
What closes the gap is a classical linear program, not a learner.

## The four possible sources of room, one by one

| Possible room | Finding | Room? |
|---|---|---|
| (a) The exact method is too slow at the size needed | Only the *fully proven* optimum is slow, and only from 500 nodes. A 1.5%-from-best answer takes 0.014 to 0.12 s at 1,000 nodes. | **No**, up to 1,000 nodes and 5,000 customers. Not tested beyond. |
| (b) The planning formula differs from the simulator | See the step 2 note: fidelity matches to four decimals; delivery per memory is not perfectly proportional. | **Small**; see step 2 |
| (c) One model must serve many demand patterns | Each new pattern is solved afresh in 2 to 120 milliseconds, so there is nothing to save by training once. | **No** |
| (d) The reward is not a sum over links | True of the thesis reward, but for a given hop count it rises with the product of link successes, so only the best route per hop count matters, and at most 3 hops are allowed. A classical recursion matched full enumeration on 300 of 300 random cases (`step3/check_reward_structure.py`). | **No** |

## A practical finding that does not need a learner

When memory is scarce, the simulator's own booking (first come, first served, all or nothing, shortest route)
leaves **17% to 37%** of the deliverable pairs unused. Planning the requests together with a linear program
recovers nearly all of it. Put the other way, joint planning delivers **20% to 49% more** pairs than first come,
first served in those cases (`business/break_even_table.csv`). This is a result of the planning model, not yet of
the simulator.

## What this step does not show

- Nothing here was run in SeQUeNCe. The plans were not replayed in the simulator.
- Every route is assumed to deliver its average rate. Chance within the window is not in the model.
- Storage decay is not in the model.
- Delivery is taken as proportional to memories. Step 2 found this to be approximate (17% low at 2 memories).
- Networks above 1,000 nodes and the changing-network problem on anything larger than 8 routers were not tested.
- Instances are synthetic. No operator's demand pattern was used.
- Three analyses were added after seeing the first results and are marked so. They are exploratory.
