# Step 1 of the follow-on: the twelve papers in plain words

Written 22 December 2026. Companion to `literature/reading_notes_verified_2026-12-22.md`, which holds the detailed
notes, the figures with their table numbers, and the corrections. This file is the easy version.

**How the reading was done.** Each paper was read end to end by the AI assistant from its arXiv web page, with no
second program summarizing it. Reference lists were not read. Figures were read by caption only. **This is an AI
reading. Nothing here may be cited in the dissertation or a paper until the author has read the passage.**

**Words used below.** *Exact method*: a classical program that is proven to return the best answer. *Learner*: a
model trained on examples or rewards. *GFlowNet*: a learner that draws many different good answers, each in
proportion to how good it is. *Headroom*: the gap between the best simple rule and the best possible answer; a
learner can never gain more than that gap.

---

## A. Papers about quantum networks

### 1. Ni and Ho (2026), scheduling many entanglement requests at once
- **What they did.** Compared a trained agent (PPO) with a classical integer program for deciding which requests
  to serve in each time slot.
- **What they found.** The two are level on requests served (the agent ahead by under 1%). The classical program
  gave the lowest delay. The agent decides in about 18 ms, the program in about 167 ms.
- **The catch.** The classical program was not told how likely each path is to succeed; the agent was rewarded on
  it. So the comparison is not like for like.
- **What it means for us.** Give the classical method the same information as the learner, or the result says
  nothing. Scheduling with a learner in a quantum network has been done, so "first" is not available.

### 2. Ni and Ho (2026), scheduling with purification
- **What they did.** The same idea with purification added, and three learners (DQN, PPO, SAC).
- **What they found.** Learners served 84 to 92% of requests against 81 to 87% for the integer program. The program
  was still best on fairness and cost in three of four settings.
- **The catch.** The authors say the program "observes only resource capacities" and list adding success
  probabilities to it as future work.
- **What it means for us.** The learners' lead comes from knowing about chance, not from being learners. Any
  headroom is in **uncertain outcomes**, and a classical method that models them may close it.

### 3. RELiQ (Meuser, Weil, Lahiri, Paraschiv), a learned router for quantum networks
- **What they did.** Each repeater runs a small learned agent that picks the next hop from local information and
  messages from neighbours.
- **What they found.** Against six rules of thumb on ten real network maps, it gave the best fidelity on all ten
  and the best rate on five (my count).
- **The catch.** No exact method was run, so nobody knows how far it is from the best possible.
- **What it means for us.** A learned, state-aware router already exists and must be a comparator. The open
  question is its distance from the optimum.
- **Check owed.** The arXiv version is dated November 2025; revision 7 cites it as 2026.

### 4. Chakraborty, Elkouss, Rijsman, Wehner (2020), the exact method for several customers
- **What they did.** Showed that serving several customers at the highest total rate, with a minimum fidelity, can
  be written as a linear program, which a computer solves exactly and quickly.
- **The catch.** It assumes a steady, known network with no chance in it.
- **What it means for us.** This is the exact reference for the steady multi-customer problem. A learner has to be
  measured against it, and the thesis record already contains one such program for two customers.

### 10. Chung and eleven co-authors (2026), two simulators compared
- **What they did.** Ran the same experiments in SeQUeNCe (ours) and QuISP, and compared the answers.
- **What they found.** Fidelity agrees when memories last long, and differs when they last 18 ms. SeQUeNCe is about
  four times slower in rate, because of the way it sets up each pair.
- **The catch.** They did **not** compare networks serving several requests at once. Both simulators needed
  "numerous outright bug fixes" for the study.
- **What it means for us.** Report ratios between methods, never absolute rates. Several customers at once is
  outside what has been cross-checked, which is why step 2 audits the simulator ourselves.
- **Check owed.** The DOI printed on the page is a placeholder and is not real.

## B. Papers about learners against classical methods, outside quantum networks

### 5. Teal (Xu and five co-authors, 2023), internet traffic
- **What they did.** A learner proposes how to split traffic; a short classical step repairs the proposal.
- **What they found.** On small networks the exact method solves in under a second and is better (96.2% of demand
  against 92.6%). On a 1,739-node network the exact method takes hours, the learner about a second, so the learner
  serves 6 to 32% more in the time allowed.
- **What it means for us.** A learner earns its place on **speed at large size**, not on quality. The winning
  design is a learner **plus** a classical repair step. We must time our own exact method as the network grows.

### 6. Wu, Zhao, Arora (2026), "Unrealized expectations"
- **What they did.** Tested the best learned methods, a GFlowNet among them, against classical solvers on a
  standard hard puzzle (largest independent set).
- **What they found.** No learner beat the best classical solver. The GFlowNet was no better than a one-line rule
  ("pick the node with fewest neighbours"): lower in 7 settings, higher in 7. Looking inside, it had learned that
  same rule, choosing the fewest-neighbours node on over 85% of steps.
- **What it means for us.** Always include a one-line rule as a comparator, and check what the model has actually
  learned. A learner that re-learns the rule adds nothing.

### 7. Zhang and five co-authors (2023), GFlowNets for hard puzzles
- **What they did.** Trained GFlowNets on the same kind of puzzle.
- **What they found.** Best among learners, 0.6 to 13% behind the classical solver, but far faster (32 seconds
  against 47 minutes).
- **The catch.** No one-line rule was included, and diversity was not measured.
- **What it means for us.** Again speed, not quality. A particular training recipe worked best here; paper 8 found
  the opposite on routing, so the recipe has to be tested, not assumed.
- **Check owed.** The author list on the current page differs from the one in my earlier notes (see section E).

### 8. Kim and five co-authors (2025), GFlowNet plus ant-colony search
- **What they did.** Used a GFlowNet to give a classical search (ant colony with local improvement) a good start.
- **What they found.** Slightly better than a reward-chasing learner in the same role, but still behind the best
  classical solvers. **Without** the classical improvement step the GFlowNet was worse than the other learner.
- **What it means for us.** Variety in the samples pays only when a classical step follows. Test three arms:
  sampler plus repair, repair alone, reward-chaser plus repair.

### 9. Matovic (2025), GFlowNets on textbook problems
- **What they did.** Trained a GFlowNet on tiny shortest-path, spanning-tree and touring problems.
- **What they found.** It matched the classical answer in 14 of 15 cases, after minutes of training where the
  classical method takes under two seconds. An attempt on maximum flow failed.
- **What it means for us.** Shared capacity ties many decisions together, and a step-by-step sampler struggles
  with that. Our thesis saw the same thing in October: under shared relay capacity, simulated annealing beat the
  GFlowNet more than threefold where the constraint was tight.

### 11. Choi (December 2026), route choice as a GFlowNet
- **What they did.** Proved that a GFlowNet rewarded by route cost gives exactly the classical "logit" route
  shares when cost adds up link by link, and tested it in eight experiments.
- **What they found.** When cost adds up link by link, the classical method is exact, instant and needs no
  training: "no learned sampler can improve on it". The learner is worth training only when (i) the reward must be
  learned from data, (ii) the reward depends on the whole route, or (iii) one model must serve many situations.
  Some training recipes reach a near-zero loss while giving the wrong answer. Sharply peaked rewards need more
  training and fail seed by seed when the budget is short.
- **What it means for us.** This is the closest published statement of what the thesis found by experiment. It
  also says to judge a sampler by its distance from the exact target, never by its training loss.

### 12. Zhang, Rainone, Peschl, Bondesan (2023), scheduling with a GFlowNet
- **What they did.** Trained on a cheap, imperfect estimate of running time, drew many different schedules, and
  tested the best 100 on the real target.
- **What they found.** On the cheap estimate the GFlowNet was **not** the best. On the real target it was best by
  8 to 29% in five of six comparisons, and level in the sixth.
- **What it means for us.** This is the one clear GFlowNet win in the twelve, and its condition is specific: the
  training formula is wrong in places, and several candidates can be tried on the real thing.

---

## C. How this changes our approach

| Before step 1 | After step 1 |
|---|---|
| Build the learner, then compare | Build the exact method first; build a learner only if it has room |
| Target: beat reinforcement learning by a fixed percentage | Target: distance from the best possible answer, time to answer, and behaviour when the formula is wrong |
| Comparator: other learners | Comparators: the exact optimum, a one-line rule, a reward-chasing learner |
| A sampler alone | A sampler followed by a classical repair step |
| Judge training by the loss | Judge by distance from an exact target on small cases |
| Claim: a first learned router | Not available: RELiQ and Ni and Ho exist |

## D. Where the headroom could be, and what we then measured

A learner can gain only where one of these is **measured** to hold. The right-hand column is what steps 2 and 3
of the follow-on found the same day (`Step2_Simulator_Audit_Result_2026-12-22.md`,
`Step3_Headroom_Gate_Result_2026-12-22.md`).

| Possible room | What the papers say | What we measured | Room? |
|---|---|---|---|
| 1. The exact method is too slow at the size needed | Teal: only from hundreds of nodes, with very many demands | The fully proven optimum takes 49 s at 1,000 nodes, but an answer within about 1.5% of it takes 0.014 to 0.12 s | **No**, up to 1,000 nodes and 5,000 customers |
| 2. The formula used in planning differs from the simulator | Paper 12: 8 to 29% for a GFlowNet | Fidelity formula exact; totals within about 5%; small requests up to 17% off | **Little** |
| 3. One model must serve many demand patterns | Choi, paper 12: shown against other learners only | Each new pattern is solved afresh in milliseconds | **No** |
| 4. The reward depends on the whole route, at a size too big to list | Choi: from about a billion routes | For the thesis reward only the best route per hop count matters; at most 3 hops are allowed | **No** |
| 5. Chance inside the window, which the classical method ignores | Ni and Ho: learners 3 to 5 points ahead of a program that ignores chance | **Not measured.** A classical method that models chance is owed first | **Open** |
| 6. A changing network too large to solve exactly | RELiQ is a learner for this case; nobody has compared it with an optimum | On an 8-router case a one-number reserve rule is within 0.26% of the exact optimum. Not tested at size | **Open** |

**So where is the headroom now?** Not in the problem the follow-on was opened for. Two places remain untested
(rows 5 and 6), and each needs a classical test before any learner. The detail and the choice asked of the author
are in `Step4_Problem_Choice_2026-12-22.md`.

**A by-product worth keeping.** When memory is scarce, the simulator's first-come-first-served booking leaves 17%
to 37% of deliverable pairs unused, and a linear program recovers nearly all of it (planning model, step 3).

**Already closed by the thesis record** (no room found): one request at a time with known rewards; two customers
sharing relays in a steady network (an exact linear program solves it; annealing beat the GFlowNet under tight
capacity); spreading traffic as a hedge.

## E. What is still owed on the reading

- Four papers on the list could not be opened (Hasibuzzaman 2026; Deng 2026; Wang 2026; Shi and Qian 2020).
- Scopus, Web of Science and IEEE Xplore need the author's library access.
- No reference list was followed.
- **Name check.** Web pages from 2023 and 2025 give the trajectory-balance paper as "Malkin et al., 2022". Two
  pages dated August and December 2026 print "Whitammer". I do not know why. Take author lists from the publisher's
  record before citing.
