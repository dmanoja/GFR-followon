# Step 7 of the follow-on: the business strand, started early

Written 22 December 2026. Outside the dissertation. **No price, cost, revenue or return figure appears in this
note, because none is known to the study.** What follows is arithmetic on measured gaps, and a draft of questions
for practitioners that must not be used until the chair and the ethics board clear it.

## 1. The break-even rule for a learned controller

A learned controller pays for itself only if the extra value it delivers is more than its extra cost:

> gain × yearly revenue of the routed service > yearly extra cost of the learner

Its gain can never be larger than the **headroom**, the gap between the best classical method and the best
possible plan. So a learner **cannot** pay unless

> yearly extra cost of the learner ÷ yearly revenue of the routed service < headroom

"Extra cost" means everything a learner needs that a linear program does not: training compute, retraining when
the network changes, monitoring, and the people to run it.

## 2. What step 3 measured (`business/break_even_table.csv`, from `step3/out/headroom_static.csv`)

| Situation | Headroom left over the best classical method (median) | A perfect learner breaks even only if its extra cost is below |
|---|---|---|
| Memory ample (50 per node) | 0% | nothing: it cannot pay |
| Memory scarce (10 or 20 per node, 10 or 20 customers) | 0% to 1.0% | 0% to 1.0% of the service's revenue |

The script: `business/break_even.py`. It takes no price as input.

**In plain words:** on the problem tested, even a learner that found the perfect plan every time would have to
cost less than about one hundredth of the service's revenue to break even, and in most cases it could not break
even at all. A real learner captures only part of the headroom, so the bar is lower still.

## 3. Where the value is instead

| Change | Measured effect (planning model, not yet the simulator) | Needs |
|---|---|---|
| Plan requests together with a linear program instead of first come, first served | **20% to 49% more pairs** when memory is scarce; 0% to 5% more when it is ample | A solver that is free and already installed; about 2 milliseconds per plan at 20 nodes |
| Keep a reserve of relay memories for the more valuable requests | Recovers the **13% to 17%** that "accept everything" loses at heavy load (8-router case) | One number per load level |
| Add memories at the busiest relays | Delivery rose roughly in step with memories in the simulator (step 2) | Hardware; no cost known here |

These are capacity statements, in pairs delivered. Turning them into money needs a price per pair and a cost per
memory, and the study has neither.

## 4. What a provider would have to supply for a real break-even figure

1. Revenue, or value, per delivered pair or per served request.
2. The penalty for a request that is refused or late.
3. How many customers ask at once, and how often the pattern changes.
4. The time allowed for a routing decision.
5. Memories per node, and the cost of adding one.
6. Staff and compute cost of running an optimizer, and of running a trained model.

Items 3 and 4 also decide the gate in the pre-specification. Until a practitioner gives them, the 1-second deadline
and the 5-to-20-customer loads are my assumptions.

## 5. Expert panel: draft questions (NOT TO BE USED YET)

**Status.** The topic proposal commits to a panel of three to five practitioners. It was not held. A draft request
to the chair about it exists (`GFR_Chair_Decision_Note_Panel_and_H1_DRAFT_2026-11-26.md`, Decision 1; not sent).
**No one may be contacted before the chair agrees and the Institutional Review Board has ruled on the
instrument.** I cannot contact anyone, and have not.

If the panel is approved, these questions would add what the follow-on needs. Each asks for a range, not a
confidential figure.

1. In your network or planning, how many entanglement requests compete for the same repeaters at one time?
2. How quickly must a routing or admission decision be made: milliseconds, seconds, minutes?
3. Which matters more: the total delivered, or that no customer is starved? Is there a contractual minimum?
4. What happens today when two requests want the same repeater memory?
5. How often does the usable network change (links down, memories recalibrated)?
6. Would you accept a plan that is 1% to 2% below the best possible if it arrives in milliseconds? Where is your
   limit?
7. Would you run a trained model in the control loop? What evidence would you need first?
8. Roughly what share of the service's cost would you be willing to spend on the routing controller?

Disclosures to make to any panel: the candidate's patent application; that the study's own results do not favor
the learned router; that the panel is free to conclude a learner is not justified.

## 6. What remains with the author and the chair

- Whether to hold the panel at all, and in what form (chair).
- Ethics determination on the instrument (IRB).
- Recruiting and contacting practitioners (author).
- Any real price or cost figure (a provider).
- The dissertation's H4 (return on investment, service level, capacity) is **not** changed or answered by this note.
