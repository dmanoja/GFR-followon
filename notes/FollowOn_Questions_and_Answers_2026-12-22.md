# Follow-on study: the questions asked and the answers given

Written 22 December 2026. This is the record of the discussion between the author and the AI assistant that opened
the follow-on study. **The follow-on is outside the dissertation.** Nothing here changes Chapters 1 to 3,
hypotheses H1 to H4 as approved, or revision 7. Judgments and forecasts in this file are the assistant's and are
marked as such; they do not belong in chair-facing documents.

Where a number appears, the file it was read from is named beside it.

---

## Q1. If the thesis were started again today, what would be picked up, amended or tried differently?

**Short answer.** None of the "what could have helped" items would have changed the verdict on the problem as it
was posed. The verdict is structural: when each request is routed alone and the rewards are known, a classical
method is exact and fast, and a learner has nothing left to add.

**What would change is the order of work:**

1. Read the literature first.
2. Audit the simulator and measure what the network delivers with no router at all.
3. Solve the problem exactly, then ask how much room is left (the *headroom gate*).
4. Only then choose a problem where the structure leaves room.
5. Write conditional hypotheses against comparators that exist.
6. Keep the late habits from day one (version control, fixed criteria, held-out seeds, power, certified baselines).
7. Start the business strand early.

**The one change of problem the record leaves open:** several customers sharing links, a network whose state
changes, and a plan needed faster than an optimizer can give it.

Logged: thesis run log, 22 December 2026 19:36 (discussion, not a run).

## Q2. What do the seven steps require?

| Step | Needs from the author | Needs no one |
|---|---|---|
| 1 Read first | Library access for Scopus, Web of Science, IEEE; the author's own reading before anything is cited | Open-access search and reading |
| 2 Audit the simulator | Nothing | Reading the installed source; test runs |
| 3 Exact solution and gate | Nothing | A solver (already installed), timing runs |
| 4 Choose the problem | **The author's decision**, and the chair's if it becomes a study | The evidence for the decision |
| 5 Hypotheses and comparators | Approval of the wording; permission to download RELiQ's code | Drafting |
| 6 Habits | A word to commit to the repository | Protocol, seed lists, environment lock, tests |
| 7 Business strand | **Chair and ethics clearance** before any expert is contacted; real prices | A model with blanks, a draft protocol |

## Q3. Three things settled before starting

1. **Inside the dissertation or a follow-on?** Author: *a follow-on to this thesis.* The thesis stays as it stands.
2. **Timing against Milestone 2?** Author: it can be taken up; the submission is not a hurdle.
3. **Can SeQUeNCe show several customers competing at once?** Checked and confirmed, with limits:
   - Two customers on shared relays both get served. Each delivered within 6% of what it delivers alone
     (67 and 66, 69 and 68 pairs, against 71, 70, 71, 67 alone; `sim_check/out/*_att3_full_seed42/43.json`).
   - Two **identical** requests for the same node pair collide: the second route delivered **0** pairs (64 and 0;
     62 and 0). Cause read from the installed source: a reservation is compared without its identity or its path.
     Ending one request 1,000 picoseconds earlier separates them (71 and 67; 71 and 63).
   - **Not shown:** more than two customers, other networks, more than two seeds, storage decay.
   - This also explains the "shared-endpoint limitation" met in September.

## Q4. What did step 1 find?

Twelve papers were read in full by the AI assistant. In one sentence: **no learned method in the twelve beat an
exact or near-exact classical method on the same objective.** Learners won under four specific conditions:

| Condition | Paper | Size of the win |
|---|---|---|
| The exact method is too slow at large size | Teal (internet traffic) | 6 to 32% more demand served, from hundreds of nodes |
| The training formula is an imperfect stand-in | Zhang, Rainone and co-authors (scheduling) | 8 to 29% on the real target |
| One model must serve many situations | Choi (route choice) | shown against other learners only |
| The reward depends on the whole route, at very large size | Choi | from about a billion routes |

The paper-by-paper account is in `Step1_Literature_in_Plain_Words_2026-12-22.md`.

## Q5. How does step 1 change the approach? Does the completed work still help?

**It changes the approach in five ways.**

1. Exact method first, learner second. A learner is built only if measured room exists.
2. The target changes from "beat reinforcement learning by X%" to "how close to the best possible, how fast, and
   how well when the formula is wrong".
3. Comparators change from other learners to the exact optimum, a one-line rule, and a reward-chasing learner.
4. A sampler alone is not enough; the designs that won pair the learner with a classical repair step.
5. "First learned router" cannot be claimed.

**Yes, the completed work helps.**

- The thesis already ran step 3 once for two customers (exact linear program, 20 October) and found the classical
  method sufficient. The follow-on extends it; it does not start from nothing.
- The simulator, the calibration, the route measurements and the held-out method are reused as they are.
- The negative results are the map: they say where not to look.
- The gated plan of 21 November already wrote the gates the follow-on now applies.

## Q6. The 40% and 90% in the hypotheses: how were they framed, are they realistic, and what is practical?

### How they were framed (read from `GFR_Chapter1to3.docx`, the "Basis" sentences under H1 to H4)

| Figure | Where it came from |
|---|---|
| **More than 40%** key-rate gain (H1) | "the conservative lower bound of the 40–71% gains GFlowNets have shown over reinforcement learning in combinatorial and sequence-design tasks (Jain et al., 2022)", called "a provisional target open to revision" |
| **Fidelity at least 0.85** (H2) | A published usability threshold for quantum key distribution (Pérez Castro et al., 2024) |
| **At least 90%** of episodes (H2, later H5) | "a standard high-availability service-level target" |
| **Under 78%** for the baseline | A band for reinforcement learning "to be established" |
| **0.70 against 0.30** diversity (H3) | Numbers chosen to express a qualitative gap |

I have **not** checked the 40 to 71% range against Jain et al. myself. The author should verify it at the source.

### Are they realistic?

**The 40% is not.** Three reasons.

1. It was borrowed from molecule and sequence design, where the space is huge and the reward must be learned. On a
   20-node network every route can be listed, so the best route is simply known.
2. It is a gain over another learner. The right yardstick is the best possible answer, and nothing can exceed that.
3. Our own data: the sampler was 0 to 5% **below** always taking the best route (thesis run log, 27 September
   entry), and 37% **below** the best comparator on the random-graph network (revision 7, Cycle 3).

**The 90% is a fair service target but the wrong kind of hypothesis.** Whether a pair arrives in the window is set
mostly by the hardware and the window length, not by the router. Measured: 65.0% delivery (95% interval 58.2 to
71.3) on one node pair with a one-second window; 200 of 200 at one restricted three-second setting; 15 of 30 once
storage decay was switched on (revision 7, Cycle 2). No router can lift a figure the network itself cannot reach.

### What is practical (the assistant's proposal, for the follow-on only)

| Instead of | Use | Why |
|---|---|---|
| "Beat reinforcement learning by more than 40%" | **Within 5% of the exact optimum** (a non-inferiority test) | The optimum is the ceiling. Being close to it is the honest claim on quality. |
| The same | **At least 10% over the best comparator, with the interval above zero**, and only where a gate condition is measured to hold | Published wins are 6 to 32%, each under a named condition. Ten per cent is inside that range and large enough to matter. |
| "At least 90% of episodes" as a router hypothesis | **Availability as a service requirement, measured first with no router** | It separates what the hardware gives from what the router adds. |
| A fixed target set before any measurement | **Measure the headroom first.** If the best simple rule is within 10% of the optimum, a 10% gain is impossible and the learner should not be built. | A learner cannot gain more than the gap that exists. |

These figures are proposals drawn from other fields' results. They become thresholds only when written into the
pre-specification (`protocol/FollowOn_PreSpecification_v1_2026-12-22.md`).

**H1 to H4 of the dissertation are not touched by any of this.** They stay as approved, with their recorded outcomes.

## Q7. What did steps 2 to 7 find?

See, in this folder:

- `Step2_Simulator_Audit_Result_2026-12-22.md`
- `Step3_Headroom_Gate_Result_2026-12-22.md`
- `Step4_Problem_Choice_2026-12-22.md`
- `Step7_Business_Strand_2026-12-22.md`
- and `../protocol/` for steps 5 and 6.

The index of every follow-on file is `../FOLLOWON_INDEX.md`.
