# Critical review: where scope remains, and how the thresholds should have been set

**Written 24 December 2026.** Asked by the author: "Analyse all these files, notes kept critically and
suggest where do we have scope still ... We started with unrealistic threshold values set in our hypothesis,
without doing proper research on practical numbers. How else can we shape this thesis now?"

**Who did what.** All reading, checking and calculation below was done by the AI assistant, not by the
author. Each outside source carries a label saying how far it was read. Nothing here is citable in the
dissertation until the author has read the passage. No simulation was run. Three re-analyses of stored
thesis episodes were made; what was expected was written in `FollowOn_Run_Log.md` before each one.

---

## A. The short answers

1. **Scope still exists, but not where the hypotheses looked for it.** The record and the outside reading
   agree on one pattern: improving a routing or scheduling *policy* against a competent classical method is
   worth roughly 0 to 13%. Improving the *design* (how many memories, where they sit, whether customers are
   planned together) is worth tens of percent. The 40% target was the size of a design effect, asked of a
   routing policy.
2. **The thresholds failed for five separate reasons**, listed in section D. The most serious is that the
   stated basis of the 40% figure could not be found in the paper it cites.
3. **The thesis can be shaped without touching the approved hypotheses.** Their verdicts stand. What can be
   added, from data already stored, is a threshold audit and a "check the room first" step in the decision
   framework. Section G gives the options. All of them are the author's and the chair's decision.
4. **The best remaining technical question is a design question, not a routing question**: placing a
   memory budget across a network when each evaluation costs about half a CPU-hour. It is already partly
   occupied by published work using the same simulator, so it needs its own gate first (section F).

---

## B. What was checked today

### B1. Three re-analyses of stored thesis episodes (5,116 result files in `GFR_Implementation/data/grid/`)

| | What was expected (logged first) | What the files show | Verdict |
|---|---|---|---|
| N1 | One episode's pair count varies by more than its mean (CV above 1); a 10% difference needs over 1,000 episodes per arm | CV at the median route was 0.95, 0.73, 0.48, 0.34 in the four conditions with enough data; never above 1. Episodes per arm for 10% at 90% power: 921 to 1,889 in the main small-world condition, 234 to 1,116 at 1 s coherence, 206 to 493 at the 3-s window | Contradicted on the CV. The episode count held only in the main condition |
| N2 | The stored paths show the memory count; at 0.1 s coherence the destination cap is far above the counts seen | Every stored condition used 10 memories. At 0.1 s the cap is about 100 pairs and the largest count is 8. At 1.0 s the cap is about 10 and the largest count is 7 | Held |
| N3 | At a 1-s window the best single route delivers in under 90% of episodes; at 3 s it exceeds 90% | Best route at 1 s: 0.80, 0.75, 1.00, 0.92, 0.90 across five conditions (10 to 25 episodes each, intervals about 15 to 20 points either side). At 3 s: 10 of 10 and 100 of 100 | First part held in two of five; second part held |

Formula for N1: episodes per arm = 2 x ((1.960 + 1.282) x CV / difference)^2, the ordinary two-sample
normal approximation, unpaired. Cost basis: the median stored episode took 1,935 CPU-seconds in the main
small-world condition (1,856 to 8,684 across conditions, read from the `cpu_s` field).

**What these mean in plain words.**

- *The simulator cannot see small differences at this operating point.* With 25 episodes per route, which is
  what the main condition has, only differences of about 60 to 87% are detectable. With 100 per arm, about
  30 to 44%. With 200 per arm, about 21 to 31%. A 10% claim needs roughly 900 to 1,900 episodes per arm,
  which is about 500 to 1,000 CPU-hours per arm. A 5% claim needs four times that.
- *The destination-application check owed to the thesis is narrower than feared.* At 0.1 s coherence it
  cannot have bound. At 1.0 s no episode reached the cap, but the free memories shrink as pairs arrive, so
  counts there may be understated by an amount that is unknown without a re-run. Delivery (did any pair
  arrive) is not affected.
- *Delivery is set by the window and the route length, not by the routing method.* Averaged over all
  routes of a pair it was 26 to 65% at 1 s; on the best route 75 to 100%; at 3 s, 100 of 100.

### B2. Outside reading done today

See section I for every source and how far it was read. The four facts that matter most:

1. **Policy gains under chance are small on short chains.** Iñesta, Vardoyan, Scavuzzo and Wehner (2023)
   solved the repeater-chain problem exactly. Against the simple "swap as soon as possible" rule the best
   possible policy was generally under 1% faster on three- and four-node chains, at most 5.25% on a five-node
   chain when swaps always succeed, and up to 13.2% when swaps can fail.
2. **Design gains are large, and someone has already used our simulator to find them.** Prielinger, Iñesta
   and Vardoyan (2025) placed a budget of 450 memories across a nine-node network in SeQUeNCe. An even split
   completed under 25 requests; their search completed 37.5, within 0.2 of an exhaustive method. Their search
   used plain regression models, and beat simulated annealing and Bayesian optimisation by up to 18% and 20%
   on a 100-variable problem.
3. **Today's hardware is below the 0.85 line on a single deployed link.** Zhu et al. (2026) report 78.6 ± 2.0%
   fidelity between two memories 14.5 km apart and call it the first metropolitan-scale result good enough
   for a Bell test; they cite earlier bests of 0.643 and 0.534.
4. **The 40 to 71% range is not in the paper it is credited to.** A text search of the full paper by Jain et
   al. (2022) finds neither "40%" nor "71%". The paper is about designing biological sequences, not routing.

---

## C. Critical review of our own follow-on notes

These are weaknesses in what was written on 22 December. They do not overturn the result of the gate, but
they limit what it can be quoted for.

| # | Weakness | Why it matters | What would fix it |
|---|---|---|---|
| 1 | **The gate's own numbers (10% below optimum, 1 second, "within 5%") were chosen by me, with no source.** | It repeats the mistake under review. | Derive them by the three anchors in section E. The literature now gives a range: policy gains 1 to 13%, so 10% is not absurd, but it should be justified, not asserted |
| 2 | **Step 3 solved an easy, predictable problem.** Its rates came from easy links (about 100 pairs per memory per second). The thesis episodes delivered on average about 0.3 to 2.7 pairs in a one-second episode with ten memories. | "A linear programme is within 1.3% of the optimum" is shown for the predictable case only. The thesis worked where chance dominates. | A model with chance in it. My expectation, untested: maximising the *average* stays a linear problem, and maximising the *chance of at least one pair* has diminishing returns in memory, which is a classical problem too |
| 3 | **"20 to 49% more pairs from joint planning" is measured against a weak rule** (first come, first served), in the planning model only. | It is the gain from coordinating at all, not from a clever method. | Replay in the simulator; compare with a rule an operator would really use |
| 4 | **Two seeds, one small network, one assistant.** The same assistant wrote the code, the checks and the notes. Three analyses were added after seeing results. | No independent check exists. | An independent reader of the code; a second network |
| 5 | **The literature base is twelve papers read by an AI.** | The author has read none of them yet. | The author's own reading before anything is cited |
| 6 | **The step 4 note ranked "chance inside the window" as a live candidate.** | Fact 1 above puts a published ceiling of about 1 to 5% on it for chains of the length our simulator can use (swaps always succeed, at most three or four hops). | Treat candidate A as nearly closed for this simulator. This note supersedes the step 4 note on that point |
| 7 | **The fairness and changing-arrivals results are from toy sizes** (27 and 159 states). | They show the method, not a network. | Larger cases, if that question is ever taken up |

---

## D. Audit of the thresholds in the approved hypotheses

The wording of H1 to H4 is the approved wording and stays as it is. This table audits where each number
came from and whether it could ever have been met or measured.

| Threshold | Basis given in the proposal | What the check finds |
|---|---|---|
| **H1: more than 40% key-rate gain** over the best learning baseline | "the conservative lower bound of the 40 to 71% gains GFlowNets have shown over reinforcement learning ... (Jain et al., 2022)" | **Basis not found in the source** (B2, fact 4). Nearest I can reconstruct: in one appendix table the GFlowNet's median score is 0.784 against 0.562 for a reinforcement-learning method, about 40% higher; in the other it is 0.853 against 0.790, about 8% higher. That is my reconstruction, not a confirmed origin, and I cannot reconstruct 71%. **Ceiling in our own data:** the comparators reached 0.35 to 0.37 of a best possible 0.3734 (thesis run log, entry of the router tournament), so nothing could have beaten them by more than about 1 to 7% |
| **H2: fidelity at least 0.85** | Usability line for key distribution (Pérez Castro et al., 2024) | **Sound as an application requirement.** My own cross-check, to be verified: an 11% error limit (Shor and Preskill, 2000) corresponds to a fidelity of about 0.835. But the fidelity of a delivered pair is fixed by the hop count and the hardware (the formula is exact in the simulator), so the routing method controls it only by choosing shorter routes. And the simulated link quality of 0.99 is well above today's deployed links (B2, fact 3) |
| **H2 and H5: in at least 90% of episodes** | "a standard high-availability service-level target" | **No source given, and I do not have a verified one.** 90% is a single "nine"; I do not know of a quantum-network service standard that states a figure. ITU-T Y.3807 defines which service-quality parameters to measure; I read only its summary and saw no numbers. **In our data** the figure sits at the very top of what the best route reaches in one second and is met trivially in three (B1, N3). Confirming 90% with a 95% interval needs at least 35 successes in 35 episodes per condition |
| **H2: "RL baselines achieving under 78%"** | None ("to be established") | A number for a comparator that had not been built |
| **H3: diversity above 0.70 against about 0.30** | "operationalizes the qualitative gap" | Self-defined. And spread is not a value in itself: in the tournament the sampler's reward-proportional spread lost to a simple rule |
| **H4: ROI above 1.0, service level above 95%, capacity up 50%** | Session prices taken from a quantum *computing* price list | No market price for entanglement delivery exists to anchor it. Capacity up 50% is again a design-sized effect |
| **H6: 95% of the oracle with fewer measurements** | Internal | The endpoint was unreachable by construction and was amended before any result (thesis run log) |

**The five reasons, in one line each.**

1. **Borrowed across fields.** A gain seen in sequence design was carried into routing.
2. **Set against a comparator, not against a ceiling.** Nobody asked how far the best classical method was
   from the best possible before asking for 40% more.
3. **Set on things the method does not control.** Delivery and fidelity are fixed by the window, the hop
   count and the hardware.
4. **No check of what the simulator could detect.** At the sample sizes that were affordable, only
   differences of 30 to 60% were visible at all.
5. **No practitioner or standard behind the "business" figures** (90%, 95%, 50%, the prices).

---

## E. How a threshold should be set: three anchors

A threshold is defensible when it sits between three numbers, each found before the experiment.

| Anchor | Question | How to find it | What we now have |
|---|---|---|---|
| **Ceiling** | How far is the best simple method from the best possible? | Solve exactly, or bound | Routing and selection regimes: zero in most (the classical method reaches the certified optimum). Allocation: 0 to 1.3%. Chance policies, from the literature: 1 to 13% |
| **Floor** | What is the smallest difference the experiment can detect? | Spread between episodes, and the episodes one can afford | Simulator: about 20 to 30% at 200 episodes per arm. Exact or formula-based model: no noise, any difference is visible |
| **Relevance** | What is the smallest difference a provider would act on? | Standards, published service terms, or a practitioner panel | **Nothing sourced.** This is the gap the expert panel would fill |

A claim is worth testing only when the relevance figure is below the ceiling and above the floor. For H1 the
order was the reverse: the ceiling (1 to 7%) was far below the target (40%).

**Practical figures to work from** (each with its source and how far it was read in section I):

| Quantity | Figure | Kind of evidence |
|---|---|---|
| Fidelity an application needs for key distribution | about 0.835 to 0.85 | Thesis citation; my own cross-check |
| Fidelity of a deployed memory-to-memory link today | 0.53 to 0.79 | Zhu et al. (2026), abstract and extracted sentences |
| Best possible policy against a simple rule, short chains | under 1% to 13.2% | Iñesta et al. (2023), result sentences |
| Search guided by a learned model against annealing or Bayesian optimisation, 100 settings | up to 18 to 20% | Prielinger et al. (2025), results read |
| Optimised memory placement against an even split | 37.5 against under 25 requests | Prielinger et al. (2025), results read |
| Our planning model: joint planning against first come, first served | 20 to 49% when memory is scarce | `followon/step3/out/analysis_step3.txt`; planning model only |
| Our planning model: best simple rule against the exact optimum | 0 to 1.3% | Same file |
| Learned solvers against the best classical solvers, large benchmarks | a persistent gap in favour of classical | Feng et al. (FrontierCO), abstract only |

---

## F. Where scope remains, in order of value

| # | Direction | Why it has value | What stands in the way | Needs new simulation? |
|---|---|---|---|---|
| 1 | **A threshold audit and a "room first" step, written into the thesis** | It turns the failed thresholds into a finding a manager can use: before paying for a learning method, measure the room above the best simple method, the noise, and the smallest gain that matters. Regimes 2 to 12 can be re-read this way from the regime matrix: in regimes 3, 4, 6, 7, 9 and 12 the classical method was already at the certified optimum or at least level with the sampler; in regimes 2 and 10 the room that existed was missing information about routes, and a simple rule or a bandit method closed more of it than the sampler | It is analysis after the fact and must be labelled so. The chair decides whether it belongs in Chapters 4 and 5 | No |
| 2 | **Practitioner-derived thresholds** | It is the only way to obtain the relevance anchor, and it answers the "no proper research on practical numbers" point directly | Chair's decision and ethics clearance. Already Decision 1 in the chair note of 26 November | No |
| 3 | **Network design with a costly simulator: where to put a memory budget** | This is where tens of percent are. Each evaluation costs about half a CPU-hour, so listing all options really is out of reach, which was never true for routing. Proposing a varied batch of candidates per round is what a GFlowNet was designed for (Jain et al., 2022, abstract). It is also a spending decision, which suits a business doctorate | Prielinger et al. (2025) already did this with plain regression models and came within 0.5% of an exhaustive answer on nine nodes. A GFlowNet would have to beat that, on a larger case, to add anything. Gate first: reproduce their baseline and measure the room left | Yes. Outside the thesis under the November ruling |
| 4 | **Reporting what we have as equivalence, with intervals** | "Reaches the certified optimum in 10 of 10 runs" and "not established, interval includes zero" are honest and stronger than pass or fail against a borrowed number. Equivalence testing needs a margin justified in advance (Lakens, Scheel and Isager, 2018) | The margin has to come from anchor 3, which we do not have | No |
| 5 | **A large network whose demand keeps changing** (candidate B of step 4) | Still untested in our record and in the regime matrix | The classical test must come first, and the step 4 note already warns it may only close the question | Abstract model only |
| 6 | **Decisions under chance inside one window** (candidate A of step 4) | Published learning results exist (Haldar et al., 2024, abstract only) | Published ceiling of about 1 to 5% for the chain lengths our simulator can use. **Downgraded today** | Yes |

My own estimate, which is a judgement and not a result: direction 3 is the only one with a realistic chance
of a positive technical finding, and I would put that chance below one in three, because the published
baseline is already close to exhaustive on a small case.

---

## G. How the thesis could be shaped now

None of these rewords H1 to H4. Adding a new explanation after the results and presenting it as if planned
is the practice called HARKing (Kerr, 1998); every option below is to be labelled as learning after the
fact.

| Shape | What it is | New work | Whose decision |
|---|---|---|---|
| **1. As revision 7 stands** | A bounded evaluation and a decision framework: when the method is useful, when not, and why | None | Already with the chair |
| **2. Revision 7 plus a threshold audit** (my recommendation) | Chapter 4 gains the table of section D as a finding: for each approved threshold, its source, its ceiling in our data, and whether the simulator could have detected it. Chapter 5's decision framework gains a first step: measure the room before building. The regime table gains one column, "room above the best classical method" | Writing only; the three stored-data analyses of today, to be re-run and logged as thesis analyses if adopted | Author and chair |
| **3. Shape 2 plus the practitioner panel** | The panel's first task becomes setting the thresholds: what gain, what availability, what price would change a provider's decision | Panel instrument, ethics clearance | Chair and the ethics board |
| **4. A design chapter** | Memory placement as a new cycle | New simulation and a new hypothesis | Needs the November ruling lifted and the committee's agreement. I do not recommend it for the thesis |

In design-science terms the artifact here is a known method applied to a new problem, and the evaluation
knowledge (when it does not pay, and how to tell beforehand) is itself a contribution of the kind that
Gregor and Hevner (2013) and Venable, Pries-Heje and Baskerville (2016) describe. Both references were
checked for their bibliographic details only; the characterisation is from my memory and the author should
confirm it against the papers.

**One thing to act on whichever shape is chosen.** The approved proposal document credits "40 to 71%" to
Jain et al. (2022). Revision 7 does not carry that sentence (text search of the revision 7 text), but the
approved proposal does. The author should check the paper and be ready to say where the range came from.

---

## H. Decisions that are the author's and the chair's

1. Whether the threshold audit goes into Chapters 4 and 5 (shape 2).
2. Whether the panel is asked to set thresholds (shape 3); this needs the chair and ethics clearance.
3. Whether the memory-placement question is opened as the follow-on's next problem, with a gate first.
4. Still open from 22 December: the step 4 choice, and whether thesis runs at 1.0 s coherence are re-run
   for the destination-application check. Today's N2 narrows the second: only the 1.0 s conditions are in
   question, and only their pair counts, not their delivery.

---

## I. Sources, and how far each was read (by the AI assistant, 24 December 2026)

| Source | How far read |
|---|---|
| Iñesta, Vardoyan, Scavuzzo and Wehner (2023). Optimal entanglement distribution policies in homogeneous repeater chains with cutoffs. *npj Quantum Information*. doi 10.1038/s41534-023-00713-9 | Result sentences extracted from the PubMed Central copy; not a full read |
| Prielinger, Iñesta and Vardoyan (2025). Surrogate-guided optimization in quantum networks. *npj Quantum Information*, 11. doi 10.1038/s41534-025-01048-3 | arXiv version 1 (2407.17195): introduction, all three use cases and related work read; methods and supplement not read |
| Haldar, Barge, Khatri and Lee (2024). Fast and reliable entanglement distribution with quantum repeaters. *Physical Review Applied*, 21, 024041 | Abstract only |
| Zhu et al. (2026). A metropolitan-scale multiplexed quantum repeater with Bell nonlocality. *Nature Photonics*, 20, 812 (as listed on arXiv 2508.17940) | Abstract and extracted sentences |
| Stolk et al. (2024). Metropolitan-scale heralded entanglement of solid-state qubits. *Science Advances*, 10, eadp6442 | Abstract only (10 km apart, 25 km of deployed fibre) |
| Knaut et al. (2024). Entanglement of nanophotonic quantum memory nodes in a telecom network. *Nature*, 629, 573 | Abstract only (35 km deployed loop) |
| Jain et al. (2022). Biological sequence design with GFlowNets. ICML 2022 (arXiv 2203.04115) | Abstract read; full text searched by script for "40%" and "71%" (neither found); two appendix tables seen |
| Feng, Sun, Li, Talwalkar and Yang. FrontierCO (arXiv 2505.16952; listed as ICLR 2026) | Abstract only |
| Vardoyan and Wehner (2023). Quantum network utility maximization. IEEE QCE 2023, 1238 to 1248 | Record checked; search summary only |
| Pouryousef et al. Resource placement for rate and fidelity maximization in quantum networks (arXiv 2308.16264) | Abstract only |
| Lakens, Scheel and Isager (2018). Equivalence testing for psychological research: a tutorial. *AMPPS*, 1(2), 259 to 269 | Record checked; content from memory |
| Kerr (1998). HARKing. *Personality and Social Psychology Review*, 2(3), 196 to 217 | Record checked; content from memory |
| Gregor and Hevner (2013). Positioning and presenting design science research for maximum impact. *MIS Quarterly*, 37(2), 337 to 355 | Record checked; content from memory |
| Venable, Pries-Heje and Baskerville (2016). FEDS. *European Journal of Information Systems*, 25(1), 77 to 89 | Record checked; content from memory |
| Shor and Preskill (2000). *Physical Review Letters*, 85(2), 441 to 444 | Record checked; the 0.835 figure is my own derivation and is unverified |
| Wu et al. (2021). SeQUeNCe. *Quantum Science and Technology*, 6(4), 045027 | Record checked |
| ITU-T Y.3806 (2021) and Y.3807 (2022), service quality for key-distribution networks | Titles and the Y.3807 summary only; no numeric thresholds seen |

Some of these appeared after the assistant's training cut-off; they were read from the pages named, not
recalled. Publication details should be re-checked against the publishers before any is cited.

## J. Limits of this note

- The three stored-data analyses were made once, by one script, with no independent check.
- The noise figures assume unpaired comparisons. Pairing by seed might lower them; that was not measured.
- The 40% reconstruction from the appendix tables of Jain et al. is my inference.
- The regime-by-regime reading in section F comes from the regime matrix, which was compiled from the
  ledger; the figures were not re-read from data files today.
- The estimate of the chance of success in direction 3 is a judgement.
