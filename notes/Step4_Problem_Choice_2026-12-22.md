# Step 4 of the follow-on: choose a problem where the structure leaves room

Written 22 December 2026. Outside the dissertation. The evidence is from steps 1 to 3 and the thesis record. The
recommendation is the AI assistant's judgment. **The choice is the author's**, and the chair's if the follow-on is
to become a study or a paper.

## The straight answer

**On the evidence so far, no problem has been found where a learned router has room.** Step 3 tested the problem
the follow-on was opened for (several customers sharing relays) and a classical linear program is within about
1.5% of the best possible in about a tenth of a second, up to 1,000 nodes and 5,000 customers.

**My recommendation: do not build a learner now.** Two candidates remain open. Each has a classical test that
must come first, and each could close the question without a learner ever being built.

## What is now closed

| Problem | Evidence | Verdict |
|---|---|---|
| One request at a time, rewards known | Thesis, Cycles 1 to 3; revision 7 | No room. Classical is exact |
| Two customers sharing relays, steady network | Thesis run log, 20 to 25 October: exact linear program; annealing beat the GFlowNet | No room |
| Many customers sharing relays, steady network, up to 1,000 nodes | Step 3: relax and round within 1.5%, in 0.014 to 0.12 s | No room |
| Requests arriving and leaving, small network | Step 3: a reserve rule within 0.26% of the exact optimum | No room at this size |
| A reward that is not a sum over links | Step 3: for each hop count only the best route matters; classical recursion matches enumeration | No room |
| One model for many demand patterns | Step 3: each pattern is solved afresh in milliseconds | No room |
| A wrong planning formula | Step 2: formula exact on fidelity, about 5% off on totals | Little room |
| Spreading traffic as a hedge | Thesis, held-out Experiment V1 | Not established; equal weights as good |

## What is still open

### Candidate A. Chance inside the window

**The idea.** In step 3 every route delivers its average. In a real window, pairs arrive by chance, memories time
out, and a plan may need to hedge or re-plan mid-window.

**Why it might have room.** It is the one place in the quantum papers where learners came out ahead: Ni and Ho
report learners 3 to 5 points ahead on requests served, against a classical program that ignores chance (AI
reading of the paper; see the step 1 notes).

**Why it might not.** The authors themselves say the lead may vanish once the classical program is given success
probabilities. The thesis closed its decay track on 12 November without a routing result. And 3 to 5 points is
below the 10% line.

**The classical test that comes first.** Give the linear program the success probabilities (or solve a small
case exactly as a dynamic programme), replay its plan in SeQUeNCe with applications on both ends, and measure the
gap between that plan and the best achievable. If the gap is under 10%, stop.

**Cost, with its basis.** Episodes with the destination application took 284 to 1,480 CPU-seconds each on easy
links (`sim_check/out_step2`). A 200-episode test at the upper figure is about 80 CPU-hours, a few hours of wall
time on this 18-core machine. Harder links are slower per delivered pair; I have no measurement for them with the
corrected set-up, so this is a floor, not an estimate.

### Candidate B. A changing network too large to solve exactly

**The idea.** Requests arrive and leave. The exact method (a dynamic programme) cannot list the states of a
20-node network, let alone a larger one.

**Why it might have room.** Condition T holds by construction: the exact method is out of reach. This is the
"untested" row of the regime matrix of 21 November.

**Why it might not.** On the 8-router case a one-number reserve rule was within 0.26% of the optimum. The
classical literature on loss networks says such reserve rules are near-optimal quite generally (I recall this
from F. P. Kelly's work on loss networks around 1991; **I have not re-read it and give no page**). RELiQ is a
published learned router for a changing network and has not been compared with an optimum by anyone.

**The classical test that comes first.** There is no exact optimum at size, so use an upper bound (the linear
program on average rates) and measure how far the best reserve rule is below it by simulation of the abstract
model, at 20 nodes. If the rule is within 10% of the bound, stop.

**Cost.** The abstract model runs in seconds. No SeQUeNCe time is needed for the gate.

**A caution on this test, before anyone runs it.** With 5-memory requests and 20 memories at a relay, a relay
carries only two three-hop requests at a time. In so small a system the average-rate bound is loose for reasons
of chance alone, so a gap of more than 10% to the bound would **not** show room for a learner; it would be
inconclusive. The test is informative only in one direction (a small gap closes the question) unless capacity is
scaled up or a tighter bound is used. I did not run it today for that reason.

### Candidate C. Very large scale

Teal's learner won from hundreds of nodes with far more demands than tested here. Our linear program took 0.12 s
at 5,000 customers. Nothing measured says where it would cross 1 second, and no quantum network of that size
exists or can be simulated in SeQUeNCe. **I would not pursue this**: any result would rest on the planning model
alone.

## Which I would pick, and why

**Candidate B's gate first, then A's.**

- B's gate costs almost nothing and is the single condition (T) that step 3 could not test.
- A is the only candidate with a published signal for learners in a quantum network, but its gate needs corrected
  simulator runs and a chance-aware classical comparator that does not exist yet.
- If both gates fail, the follow-on's honest result is a **negative map with a positive by-product**: joint
  planning with a linear program delivers 20% to 49% more pairs than the simulator's first-come-first-served
  booking when memory is scarce (planning model; step 3).

My confidence, stated so it can be checked later: I think it more likely than not (about 70%) that **neither**
gate passes.

## What the author is asked to decide

1. Stop here and keep the negative map; or
2. run candidate B's gate (abstract model only, no learner); or
3. run candidate A's gate (simulator time, a new classical comparator, no learner); or
4. both, B first.

None of these builds a learner. A learner is built only if a gate passes, under the pre-specification in
`protocol/FollowOn_PreSpecification_v1_2026-12-22.md`.
