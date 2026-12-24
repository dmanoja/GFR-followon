# Follow-on study: reading notes, second pass, read in full by the assistant

Started 22 December 2026. This file replaces nothing: `reading_notes_2026-12-22.md` (the first pass, by reader agents,
partly from machine summaries) is kept beside it for comparison.

**How this pass was done.** Each paper's full text was opened in the browser at its arXiv HTML address and read end to
end by the assistant (Claude), in the conversation itself, with no reader agent and no machine summary in between.
Reference lists were not read. Figures were read by their captions only (the images were not inspected). Where an
appendix was skipped it is said so under the paper. Every statement below was checked against the text; where the
first-pass note was wrong or unsupported, the correction is marked **CORRECTION**.

**What this pass still is not.** It is an AI model's reading. The author has not read these papers. Nothing here is
citable in the dissertation or elsewhere until the author has read the passage.

---

## 1. Ni and Ho (2026). Scheduling concurrent entanglement requests in quantum networks. arXiv:2605.04767v2 (31 July 2026)

Read in full: abstract, Sections I to VIII, Tables I to XII, all captions. No appendix in the HTML. About 75,000 characters.
Status: preprint; the header carries an IEEE Transactions on Quantum Engineering template with placeholder DOI, so it is
NOT shown as published.

- **Setting (Sections III, IV).** Time is slotted. Each slot, a central scheduler receives new requests (truncated
  Poisson arrivals, random source and destination) plus pending ones, and chooses which to execute and on which paths.
  A path, once given to a request, takes all of its links for that slot, so chosen paths must be edge-disjoint
  (eq. 12, 23). Link resources are renewed at the start of every slot. A request succeeds if its fidelity is at least
  0.83 within the slot. Path outcomes come from NetSquid.
- **Methods (Section VI).** Three hand rules (Dynamic Efficient, Static Efficient, Success Enhancement), two first-come
  benchmarks, an integer program, and PPO.
  - *Integer program (VI-D).* Per slot. Binary x(r,k) = path k given to request r; binary y(r) = request r executed.
    Objective (eq. 19): maximize M * (number of requests executed) + (number of paths allocated), M = 10, two candidate
    paths per request. **The objective contains no success probability, no fidelity and no path cost.** The solver is
    not named.
  - *PPO (VI-E).* State = candidate-path node vectors with learned embeddings of path cost, source and destination.
    Action = pick a path, sequentially. Reward (eq. 32) = 0.4 * (links that led to success / links used) + 0.6 *
    (requests that succeeded / requests) - 0.01 * failures. So **the learner is rewarded on realized success; the
    program is not.** Trained on the same topologies it is evaluated on; about one hour per model on one GPU.
- **Decision time (Table III, 30-node network).** Static rules 0.66 and 0.73 ms; dynamic rules 3.29 and 3.43 ms;
  Success Enhancement 3.77 ms; PPO 18.39 ms; integer program 166.62 ms. (First-pass figures confirmed.)
- **Results (Tables VI to XI; 1,000 slots each).** Successful requests, no retries:
  small (10 nodes): program 1979, PPO 1978, best rule 1979;
  medium (20 nodes): program 5429, PPO 5459, best rule 5408;
  large (30 nodes): program 7441, PPO 7459, best rule 7420.
  Mean delay is lowest for the program in every case (for example 177.22 against 205.79 microseconds, medium network).
  With two retries allowed the methods come within about 2% of each other (5613 to 5712).
- **What is not reported.** No number of evaluation seeds, no confidence interval, no statistical test. Each figure
  appears to be one run of 1,000 slots. PPO's margins over the program are 0.0%, 0.6% and 0.2%.
  The paper's own conclusion: the program "provides the strongest overall allocation performance" and PPO is "a
  practical compromise between performance and online complexity."
- **CORRECTION to the first pass.** The first-pass note read this paper as "the classical solver wins on quality". More
  exactly: the program wins on delay and handling rate; PPO is level or marginally ahead on the count of successes, by
  margins that cannot be judged without replication; and the program is not optimizing success at all.
- **For the follow-on.**
  1. At 10 to 30 nodes an exact per-slot program runs in a sixth of a second. A sampler has no speed case here unless
     decisions must be made faster than that.
  2. The whole spread between best and worst method is small (about 5% without retries, 2% with). The network leaves
     little to decide; this is the same finding as the dissertation's, in a different model.
  3. The classical comparator here is weak by construction (no success term). A fair gate needs a program whose
     objective is expected successes.

---

## 2. Ni and Ho (2026). Concurrent entanglement purification scheduling in dynamic quantum networks. arXiv:2610.26900v1 (16 October 2026)

Read in full: abstract, Sections I to VIII, Tables I to IX, the data statement, Appendices A to D. About 83,000 characters.
Status: preprint.

- **Setting.** As paper 1, with three changes: links have a capacity of 32 to 64 channels and may be shared by several
  paths up to that capacity (eq. 11), so paths need not be disjoint; each hop is purified up to three rounds to meet a
  fidelity target; and 5% (or 15%) of links are removed at random each slot and restored the next. One 20-node
  Watts-Strogatz network, used for both training and evaluation.
- **Integer program (VI-A).** Per slot. Maximize W * (number of requests given at least one path) + tau, where tau is the
  smallest number of paths given to any served request (a fairness tie-break). The paper says in so many words that a
  request counted as "completed" by the program is not thereby successful, because path outcomes are random and known
  only on execution. Solver not named.
- **Learners (VI-B, Appendices).** Double DQN, PPO and **Soft Actor-Critic** on one shared environment and one graph
  encoder (two GINE layers, width 128). State = residual graph, per-path features (purification rounds, pair cost,
  minimum and mean hop fidelity) and a mask. Reward = a small per-path term (+1 if the path succeeded, -1 if not, less
  a pair-cost term, clipped to +/-0.1) plus, at the end of the slot, 0.8 * (fraction of requests that succeeded) +
  0.2 * (a pair-economy term). 10,000 training episodes.
- **The authors' own explanation of the gap (VI-B, and repeated in VII-B1).** The program "observes only resource
  capacities" and can raise success "only indirectly"; the learners "learn which paths are likely to succeed" and put
  extra parallel paths on the requests that need them. In the conclusion the authors list as future work adding
  estimated path success probabilities and pair costs to the program's objective, which "would provide a stronger
  optimization baseline and clarify how much of the RL advantage stems from learned path quality."
  **So the first-pass reading is confirmed, and it is the authors' own caveat, not only mine.**
- **Results (Tables III to VI; one sequence of 1,000 slots per scenario).** Success rate, program / DQN / PPO / SAC /
  progressive filling / greedy:
  load 5: 0.87 / 0.92 / 0.91 / 0.91 / 0.79 / 0.77;
  load 8: 0.84 / 0.89 / 0.89 / 0.88 / 0.79 / 0.76;
  15% link removal: 0.82 / 0.86 / 0.86 / 0.86 / 0.76 / 0.75;
  target fidelity 0.90: 0.81 / 0.85 / 0.85 / 0.84 / 0.79 / 0.80.
  The program has the best fairness (0.96 to 0.99 against 0.86 to 0.93) and the lowest pair cost per success in three of
  four scenarios. The learners defer more: 99th-percentile latency about 8,000 to 9,000 microseconds against about
  1,000, and a handling rate that falls to 0.93 to 0.95 at the stricter fidelity.
- **What is not reported.** Decision times (complexity orders only, Table I). Number of seeds; confidence intervals;
  any test on a topology not seen in training (named by the authors as future work).
- **Code and data.** Stated as available at doi 10.5281/zenodo.23421636 (not opened; nothing downloaded).
- **CORRECTION to the first pass.** None of substance. Two additions: Soft Actor-Critic is one of the three learners,
  and the three learners perform alike (0.88 to 0.92), so in this setting the choice of learner barely matters.
- **For the follow-on.**
  1. This is the only quantum-network paper read in which a learner sits clearly above the integer program on the
     headline metric, and the reason is a difference in information, not in search: the learner sees per-path
     fidelity features and is paid on realized success; the program sees capacities only.
  2. The experiment the authors call for (give the program the success probabilities) is exactly the follow-on's
     headroom gate. It has not been done in this paper. Whether any gap survives it is an open question.
  3. A GFlowNet is equivalent to entropy-regularized RL (Tiapkin et al.; to be re-read below). Soft Actor-Critic is
     already in this comparison and does no better than PPO or DQN. That is a caution against expecting the sampler
     family itself to add anything here.

---

## 3. Meuser, Weil, Lahiri and Paraschiv. RELiQ: scalable entanglement routing via reinforcement learning in quantum networks. arXiv:2511.22321v1 (27 November 2025)

Read in full: abstract, Sections I to VII, Tables I and II, all captions, Appendix A (A-A to A-C). About 79,000 characters.
The arXiv HTML is version 1 and carries no journal reference in its text. **The year to cite must be taken from the
publisher's page, not from this note.** Table I marks default values in bold, which the text extraction does not show;
I therefore do not state the defaults.

- **What it is (Sections III-B, IV).** A decentralized, multi-agent, state-conditioned router. One agent per
  source-destination pair walks the network hop by hop and plans a route; at each node it sees local information (for
  each attached edge: number and best fidelity of available elementary links, the neighbor's swap probability, visited
  and destination flags) plus that node's output from a recurrent graph neural network, which nodes update by exchanging
  32-number messages with one-hop neighbors every 10 ms step. Agents **reserve** elementary links while planning, and the
  counts other agents see are net of those reservations: this is how contention between customers is handled.
- **Learning.** Deep Q-learning (epsilon-greedy, discount 0.95, learning rate 0.0005) with multi-step returns; reward is
  given only at the end of a route: the end-to-end fidelity on success, 0.5 if a path was found but no pair resulted,
  0 otherwise. Trained for 15 million steps on random graphs. Plain DQN, PPO and an earlier DQN-with-graph-network
  design did not converge in their hands (Fig. 7).
- **Evaluation (Section V).** 100 episodes of 1,000 steps; each episode uses a random graph or a real topology
  "which has not been part of the training set". Networks of 10 to 1,000 repeaters; 1 to 100 source-destination
  pairs (the multi-pair test is on 1,000 repeaters, with one model trained with 10 concurrent agents). The simulator is
  the authors' own; the swap is a noisy Qiskit circuit. Not SeQUeNCe, not NetSquid.
- **Comparators.** Six hand-built routing rules: four using local information (GER, MGER, LBER, NoNLBER) and two using
  global information collected at a central node with a delay (Q-PATH, Q-LEAP). **No exact optimum, no linear or
  integer program, no bound.** The paper speaks of "the complexity of exact solutions" and does not attempt one.
- **Results.** Figures 9 to 11 are bar charts whose values are not in the text; the paper's wording is that RELiQ
  "significantly outperforms" the rules in most settings. Table II (ten real topologies) I counted myself:
  RELiQ has the highest rate in 5 of 10 (Cost 266, Germany, EU, US, Canada); a global-information rule is ahead in the
  other 5 (Q-PATH in SNDlib Poland 155.0 against 153.5, Finland 61.3 against 54.7, Zoo Poland 121.1 against 114.6,
  UK 231.9 against 228.9; Q-LEAP in York 154.2 against 153.0). RELiQ has the highest mean fidelity in all 10.
  The paper itself notes it is "sometimes slightly worse" on rate.
- **Why the global rules lose where they lose (Section V-B, VI).** By the authors' account, stale information: the
  central node's picture of which elementary links exist is out of date by the time it is used, and its fidelity
  estimate multiplies link fidelities, which is inaccurate for uneven repeaters. So the advantage is one of **fresh
  local state**, in a model where global state arrives late.
- **Cost (Fig. 13, described in text).** Per-step inference time is roughly constant in network size; it is higher
  than the rules on small networks and lower than Q-PATH and Q-LEAP beyond 100 repeaters.
- **Not reported.** Confidence intervals or tests (bars show mean, median and quartiles over 100 runs); any comparison
  with an optimum.
- **Code.** "The source code of our implementation is available online" (address in a footnote not extracted; nothing
  downloaded).
- **CORRECTION to the first pass.** None of substance; the first pass was right that this is a state-conditioned learned
  router with contention between pairs. Added: the count of 5 of 10 on rate, and that there is no exact reference.
- **For the follow-on.**
  1. "A learned router conditioned on network state, for several customers" is published. That claim is closed.
  2. What RELiQ does not have is what the dissertation built: a certified optimum to measure against. A study that
     places RELiQ-style routing, an exact program and a sampler on one instance set would be new in that respect.
  3. Its edge comes from information freshness under a monitoring delay. A centralized sampler would sit on the wrong
     side of that argument unless the delay is modelled and shown to be small.

---

## 4. Chakraborty, Elkouss, Rijsman and Wehner (2020). Entanglement distribution in a quantum network, a multi-commodity flow-based approach. arXiv:2005.14304

Read in full (ar5iv rendering of the arXiv version): abstract, Sections I to IV, Tables I to III, Algorithms 1 and 2,
Appendices A to D with their proofs. About 86,000 characters. The journal version (IEEE Transactions on Quantum
Engineering) was not opened; volume and pages to be checked at the publisher.

- **Problem.** Several source-destination pairs ("demands"), each with a minimum end-to-end fidelity. Maximize the
  **total** long-run rate of delivered pairs over all demands.
- **Two modelling steps.** (1) With Werner states and no distillation, a fidelity floor becomes a cap on the number of
  hops (eq. 1, 2). (2) With swap success probability q and the "prepare and swap" protocol, the rate on a path is
  q^(hops-1) times the smallest link capacity on it (eq. 4, Lemma 1).
- **The linear program.** A path-based program is easy to state but has factorially many variables. The paper's
  edge-based program copies the network into layers (one per hop count), so that hop limits hold by construction; it has
  at most |D||E||V| variables and is solved in polynomial time (Lemma 2). The two programs are proved equivalent
  (Section III-B, Appendix C). A path-extraction algorithm turns the solution into paths and rates in O(|D||V|^4|E|)
  (Theorem 1). Solved with the Python `pulp` package.
- **Example.** The 50-node SURFnet topology, four demands, q = 0.5, elementary fidelity 0.9925: total rate 18.140625
  pairs per second; one of the four demands cannot be served at all (no path within its hop limit).
- **Assumptions the result depends on (stated in the paper).** Elementary pairs are generated deterministically at the
  link's capacity; all elementary pairs have the same fidelity; no distillation; memories store as long as needed
  ("memory efficiency is one"); rates are averages, shared links are time-shared. Bounded storage and swap time are
  named as future work. Nothing changes over time and nothing is random except the swap, which enters only as an
  expected rate.
- **Not in the paper.** Solve times; any comparison with another method; fairness between demands (the objective is the
  sum, so a demand may get nothing).
- **CORRECTION to the first pass.** None.
- **For the follow-on.**
  1. In the static, long-run-rate form, "several customers sharing links" is a linear program: exact and polynomial.
     There is no room for a learner in that form. This is the multi-customer counterpart of what the dissertation found
     for one pair.
  2. Room can exist only where these assumptions are dropped: whole pairs instead of fractional rates, finite memories,
     random link generation, state that changes within the planning horizon. Each of those must be shown to move the
     optimum by a margin that matters before a learner is built. That is the headroom gate, stated precisely.
  3. `pulp` is not installed in the project environment (scipy's `linprog` is). The exact reference for the gate can be
     built with what is installed.

---

## 5. Xu, Yan, Singh, Chiu, Rush and Yu (2023). Teal: learning-accelerated optimization of WAN traffic engineering. arXiv:2210.13763; ACM SIGCOMM 2023 (doi 10.1145/3603269.3604857, as printed in the paper's header)

Read in full (ar5iv rendering): abstract, Sections 1 to 7, Tables 1 to 3, all captions, Appendices A to E. About 78,000
characters. Classical networks, not quantum. Bar-chart values not given in the text are not quoted.

- **Problem.** Every five minutes, split each traffic demand across four precomputed paths so that total delivered flow
  is largest without exceeding link capacities. A multi-commodity flow linear program (Appendix A), the same family as
  paper 4.
- **Why learn at all (Sections 1, 2.1).** Only speed. The linear program is optimal, but on a 1,739-node network Gurobi
  with 16 threads needs 5.5 hours for one allocation, against a five-minute control interval. Stale routes are then used.
- **Method (Section 3).** Three parts: a graph network built on edges and paths (FlowGNN); a small shared policy that
  allocates each demand independently, trained with multi-agent reinforcement learning (a one-step variant of COMA,
  since an allocation does not affect later intervals); and **two to five iterations of a classical constrained
  optimizer (ADMM) started from the network's output**, to repair capacity violations. Removing the repair step costs
  2 to 2.5% of demand (Section 5.7).
- **Results, as the paper states them.**
  - Small networks (about 100 and 158 nodes): the linear program finds the optimum in under one second, "eliminating the
    need for TE acceleration schemes". On the 158-node network Teal satisfies 92.6% of demand against 96.2% for the
    program.
  - 754 nodes: Teal 0.95 s and 90.6%; the full program takes over 585 s, overruns the interval and so delivers 87.2%.
  - 1,739 nodes: Teal 0.97 s and 89.4%, 197 to 625 times faster than the accelerated classical schemes and 6 to 32%
    more demand; the full program is not feasible.
  - **With computation delay removed (Section 5.6):** on the 754-node network Teal is 4.8% below the optimum and within
    0.7% of the best classical heuristic.
- **The authors' own caveat (Section 5.6).** Teal gets there by "essentially 'overfitting'" the topology, capacities
  and demand distribution. Under demand fluctuation twenty times the training level it falls 2.3% behind the classical
  heuristic (Section 5.4). One model per topology and objective; about a week to train on the largest network.
- **Code.** github.com/harvard-cns/teal, as stated in the paper (not opened).
- **CORRECTION to the first pass.** None; the 5.5-hour figure and the sub-second figure are confirmed. Added: the
  quality gap with delay removed (4.8%), the under-one-second optimum on small networks, and the authors' "overfitting"
  caveat.
- **For the follow-on.** This is the clearest published statement of when a learned allocator is worth having:
  **the exact method is optimal but too slow for the control interval, and the learner wins on timeliness while losing
  on quality.** Three consequences:
  1. At the dissertation's sizes (10 to 30 nodes) the exact method is fast, so this case does not arise. It would have
     to be shown, by timing the exact program on quantum-network instances of growing size, where it stops being fast.
  2. The winning design is a hybrid: learned first guess, classical repair. A follow-on sampler should be built and
     compared in that form, not alone.
  3. The honest metric is quality at a fixed decision deadline, reported beside quality with unlimited time.

---

## 6. Wu, Zhao and Arora (2026). Unrealized expectations: comparing AI methods vs classical algorithms for maximum independent set. arXiv:2502.03669v3 (25 Apr 2026); the page states "Reviewed on OpenReview" with forum id ksGoCT5zW6 (the venue, TMLR in the first pass, is not printed on the page I read and must be confirmed on OpenReview)

Read in full: abstract, Sections 1 to 6, Tables 1 to 10, all captions, Appendices A to D. About 89,000 characters.
Heat-map figures by caption only. Not a networking paper; it is the nearest published test of a GFlowNet against
classical methods on a graph problem.

- **Problem.** Largest set of nodes in a graph with no two joined by an edge (maximum independent set).
- **Compared.** Classical on one CPU thread: a one-line greedy rule (always take the lowest-degree node) and the
  KaMIS solver (OnlineMIS, ReduMIS). GPU methods without learning: iSCO, PCQO. Learned: LwD (reinforcement learning),
  **LTFT (the GFlowNet method of paper 7 in this file)**, DIFUSCO and DiffUCO (diffusion). Learners trained on 4,000
  graphs **drawn from the same distribution as the test graphs**; best of 20 samples for learners and for the greedy
  rule; 8 test graphs per setting.
- **Findings, as stated.** (1) No learned method beats ReduMIS; (2) the gap widens as graphs get larger or denser;
  (3) the one-line greedy rule is a strong baseline and "most papers on AI-inspired methods do not compare with this
  baseline".
- **The GFlowNet specifically (my count from Table 2, random graphs, 14 settings where it ran).** LTFT is below the
  best classical solver in all 14. Against the one-line greedy rule it is lower in 7 settings and higher in 7; where it
  is higher, the margin is under 1.0 node except one setting (88.62 vs 77.50 at 300 nodes, degree 10). On the hard
  "RB" instances from the GFlowNet paper's own benchmark it is below greedy (18.63 vs 19.11; 38.32 vs 39.16).
- **Why (Section 4.1).** The trained GFlowNet picks the lowest-degree node in over 85% of steps on denser random
  graphs: it has re-learned the greedy rule. Where it departs from that rule more often, it does worse.
- **Cost.** Learned methods needed up to 96 GPU-hours of training and could not be trained above 3,000 nodes; the
  classical solver handled a million nodes on one CPU thread.
- **Authors' recommendation.** Benchmark against the simplest heuristic as well as the best solver, report compute,
  and build hybrids in which learning guides a classical method.
- **Limits.** One problem; 8 test graphs per setting, no intervals; default hyperparameters for the learners; the
  paper notes the same pattern has been reported for the travelling salesman problem (citing other work I have not
  read).
- **CORRECTION to the first pass.** The first-pass note said the GFlowNet "behaves like greedy"; confirmed. Added: the
  split is 7 lower / 7 higher against greedy, not "worse than greedy" throughout. Venue not confirmed from the page.
- **For the follow-on.** This matches what the dissertation found (the sampler concentrated on the routes a simple
  rule would pick). Design consequences: (a) every comparison needs a one-line rule beside the exact optimum;
  (b) a "what did it learn" check (how often the sampler's choice equals the simple rule's) should be a planned
  analysis, since it explains a null result; (c) a non-backtracking constructive sampler is structurally handicapped
  against methods that can revise a choice.

---

## 7. Zhang, Dai, [third author: see the flag below], Courville, Bengio and Pan (2023). Let the flows tell: solving graph combinatorial optimization problems with GFlowNets. arXiv:2305.17010v4 (28 Aug 2026)

Read in full: abstract, Sections 1 to 6, Tables 1 to 4, all captions, Appendices A to D. About 55,000 characters.
Figures 4 and 5 (learning curves, ablations) by caption only.

- **AUTHOR FLAG, to be checked before citing.** The arXiv page I read (version 4) prints the third author as
  "Esmeralda S. Whitammer". My first-pass notes and my memory of the NeurIPS 2023 paper give the third author as
  Nikolay Malkin. I cannot tell from the page which form the published record carries. The venue (NeurIPS 2023) is
  also not printed on the page. **Take the author list and venue from the publisher's proceedings page, not from
  these notes.**
- **What it does.** Treats four graph problems (maximum independent set, maximum clique, minimum dominating set,
  maximum cut) as sampling: reward = exp(solution size / temperature), so a low temperature concentrates the sampler
  on the best solutions (Proposition 1, which assumes a perfectly trained sampler). One GFlowNet is conditioned on the
  graph and shared across graphs.
- **Two training devices that matter for the follow-on.** (1) Train on single transitions, not whole trajectories, so
  memory does not grow with trajectory length. (2) "Forward-looking" detailed balance: give partial solutions an
  intermediate score so credit does not have to travel from the final reward alone. In their Figure 4 this version
  learns fastest, and plain trajectory balance (the loss the dissertation's sampler used) is among the compared
  variants; the curves themselves I did not see.
- **Results (their Table 1, independent set; gap to the KaMIS solver).** Small graphs 4.57%, large graphs 13.14%,
  SATLIB 0.57%. The GFlowNet is the best of the learned methods and **below both classical solvers on every dataset**.
  It is faster: 32 s against 47 min (Gurobi) and 1 h 24 min (KaMIS) on the small set, for the whole test set.
  Tables 2 and 3: best learned method except on large maximum cut; 14.75% and 7.29% below Gurobi on maximum clique.
- **What is missing.** No lowest-degree greedy baseline for independent set (the baseline paper 6 later showed it does
  not reliably beat). No measurement of solution diversity, although diversity is the stated motive. Solver time
  limits of 60 s and 300 s per instance for Gurobi, so "Gurobi" is not always the optimum (it is 5.21% below KaMIS on
  large graphs).
- **CORRECTION to the first pass.** None on results. Added: the author flag, the missing greedy baseline and the
  missing diversity measurement.
- **For the follow-on.** (a) The published GFlowNet case on graph problems is "fast and near, not better". (b) If a
  sampler is retrained, use transition-based forward-looking detailed balance rather than trajectory balance, and say
  so as a design choice taken from this paper. (c) A claim about diversity has to be measured; this paper asserts it.

---

## 8. Kim, Choi, Kim, Son, Park and Bengio (2025). Ant colony sampling with GFlowNets for combinatorial optimization. arXiv:2403.07041v4 (28 Feb 2025)

Read in full: abstract, Sections 1 to 6, Tables 1 to 12, all captions, Appendices A to F. About 71,000 characters.
Figures 4 to 6 by caption only. The venue (AISTATS 2025 in the first pass) is not printed on the page I read.

- **What it does.** Uses a GFlowNet not as the solver but as the **starting distribution for a classical search**.
  A graph network trained with trajectory balance produces a matrix of edge preferences; ant colony optimization
  (a classical population search) then refines it, with a classical local search (2-opt, Swap*) inside the loop.
- **Why a GFlowNet (their argument).** A reward-maximizing learner gives a narrow starting distribution; a sampler
  with probability proportional to reward gives a spread one, which the later search can exploit.
- **Three training devices.** (1) Off-policy training on solutions improved by local search. (2) "Energy reshaping":
  score a sampled solution partly by what local search turns it into. (3) Normalize the reward within each problem
  instance (subtract the mean over the samples for that instance). Removing (3) is the costliest ablation (Table 3).
- **Results.**
  - Against the same search with a reinforcement-learned start (DeepACO), the GFlowNet start is better on all four
    large routing sets, by small margins: optimality gap 1.56 vs 1.77 (TSP 500), 2.63 vs 2.87 (TSP 1000), 1.95 vs 2.43,
    2.11 vs 2.40 (vehicle routing). Three trained models; instances 100 to 128.
  - **Against classical solvers it is behind:** Concorde 0.00 and LKH-3 0.02 to 0.20 on the same sets. It is faster
    than the classical solvers on vehicle routing (36 s against about 20 min) and not on TSP 500 (15 s against 10.7 s).
  - On small real vehicle-routing instances, plain ant colony with local search and no learning is better (2.50 vs 2.69).
  - **Without local search at test time the GFlowNet start is worse than the reinforcement-learned start** on all four
    sets (Table 11, for example 21.72 vs 18.83). The authors give the reasons: its samples are more spread, and it was
    trained assuming local search follows.
  - Diversity is measured (mean pairwise Jaccard distance over edges, Appendix D.2), and the temperature trades
    diversity against cost. Too high an inverse temperature (2000) degraded both.
  - Forward-looking detailed balance, which paper 7 recommends, did **worse** than trajectory balance on routing
    (14.64 vs 5.50 gap on TSP 50, Table 7). The authors' reason: a tour has no useful partial score.
- **Stated limitation.** No theory for why the GFlowNet start should give better optima than the reinforcement one.
- **CORRECTION to the first pass.** Added three things the first pass did not carry: the result reverses without local
  search (Table 11); the loss recommendation conflicts with paper 7 and depends on whether partial solutions can be
  scored; plain search beats both learned starts on small real instances.
- **For the follow-on.** This is the strongest published case for a GFlowNet in optimization, and it is a case for a
  **hybrid**. Consequences: (a) the sampler's diversity pays only when a search step follows it, so the tested object
  should be "sampler + classical refinement" against "classical refinement alone" and "reward-maximizer + the same
  refinement"; (b) per-instance reward normalization is cheap and should be adopted; (c) a route has a usable partial
  score (fidelity so far), so on that point routing looks more like paper 7's problems than like a tour, and the loss
  choice has to be tested, not assumed; (d) their diversity metric applies directly to sets of routes.

---

## 9. Matovic (2025). Exploration through generation: applying GFlowNets to structured search. arXiv:2510.21886v1 (23 Oct 2025)

Read in full: abstract, Sections 1 to 5, Tables 1 to 4, captions. About 44,000 characters. Single author; a preprint,
and nothing on the page says it has been peer reviewed. No appendix. Loss-curve figures by caption only.

- **What it does.** Trains one small GFlowNet per instance (two-hidden-layer network, trajectory balance, reward =
  1/cost, 20,000 episodes) on shortest path (5 to 10 nodes), minimum spanning tree (7 to 12 nodes) and travelling
  salesman (4 to 8 cities), then takes the best of 2,000 samples and compares with Dijkstra, Kruskal and an exact solver.
- **Result as claimed.** Best-of-2,000 sample equals the classical optimum on all 15 reported instances.
- **Result as tabulated (my reading of Table 3).** 14 of 15 match. For the spanning tree with 9 nodes and 13 edges the
  table prints classical 252 and GFlowNet 253 and still marks it as a match. Either a typing slip or a miss; the paper
  does not comment.
- **Cost.** Classical under 2 s (the text says milliseconds); GFlowNet about 1 to 4 minutes of training per instance.
  The author states that classical algorithms are "clearly more efficient" at these sizes and that the scaling
  advantage is "speculative".
- **The useful part: a reported failure (Section 4.3.3).** Maximum flow did not train. The reward was flow into the
  sink with a yes/no penalty for breaking conservation at intermediate nodes. The author's lesson: a GFlowNet works
  when each constraint can be enforced **locally by masking an action**, and struggles when a constraint couples many
  decisions at once. Suggested repairs: make the actions whole paths, or grade the violation by size.
- **Limits.** One instance per size, no seeds, no intervals, best of 2,000 samples on spaces that small (an 8-city
  tour has 5,040 orderings, so 2,000 samples would find the optimum often even from a weak policy; this is my
  observation, not the paper's). No generalization test: a model is trained per instance.
- **CORRECTION to the first pass.** Added the 252/253 discrepancy and the sample-count caveat.
- **For the follow-on.** The dissertation's per-route sampler is this paper's shortest-path case: locally maskable,
  small, and solved faster exactly. The multi-customer problem is this paper's failed case: **capacity shared across
  customers is a coupling constraint**, the same kind as flow conservation. So a multi-customer sampler should either
  act on whole routes per customer with capacity masked as it is consumed, or be paired with a classical repair step
  (as in paper 5). This is a design warning from a weak source; it is consistent with papers 5 and 8, which are strong.

---

## 10. Chung, Hajdušek, Benchasattabuse, Hayek, Kolar, Singal, Soon, Teramoto, Zang, Zhan, Kettimuthu and Van Meter (2026). Cross-validation of open-source quantum network simulators. arXiv:2610.09322v1 (7 Oct 2026)

Read in full: abstract, Sections I to VII, Tables I and II, all captions, Appendix A (the derivation). About 78,000
characters. All result figures by caption and surrounding text only, so no plotted value is quoted. The page carries a
journal template with a placeholder DOI ("10.1109/TQE.2020.DOI"), which is **not a real DOI**; the page states an
earlier version was presented at IEEE INFOCOM 2025 Workshops (doi 10.1109/INFOCOMWKSHPS65812.2025.11152951, as printed).
The authors state they are the core developers of both simulators.

- **What it does.** Runs the same four small experiments in QuISP and SeQUeNCe and compares each with a closed-form
  model: (1) one link, 20 km, 1 to 16 memories, time to 1,000 pairs; (2) the same link with the measuring station
  moved off-centre; (3) two links and one swap, 40 km, fidelity against gate error, measurement error and three
  coherence times (18 ms, 55 ms, infinite); (4) one round of purification on one link.
- **Timing: the simulators disagree by a constant factor.** SeQUeNCe runs a three-way handshake for **every** pair,
  so one attempt round costs 4L/c (their Eq. 10); QuISP sets up once. QuISP is faster by a ratio between 4.16 and
  4.33 (Section VI-A). Each simulator agrees with its own formula.
- **Fidelity: agreement is conditional.** With infinite or 55 ms coherence the two agree; with 18 ms they do not, and
  the paper traces this to the timing difference (pairs wait longer in SeQUeNCe, so they decay more). The abstract's
  sentence that the simulators "agree on the fidelity" is therefore narrower than it reads; the Discussion says they
  "differed on the specific values of end-to-end fidelity".
- **Formulas the follow-on can cite for its own checks.** Decay of a stored pair with both memories decaying:
  F(t) = F·exp(−2t/τ) + (1 − exp(−2t/τ))/4 (Eq. 16). One swap of two Werner pairs with perfect operations:
  F1·F2 + (1−F1)(1−F2)/3 (Eq. 17 with gate and measurement error set to zero; that reduction is mine).
- **What was NOT validated, in the authors' words (Section VII).** Longer repeater chains, non-trivial topologies, and
  "multiplexed networks servicing multiple independent connection requests simultaneously" are named as future work.
- **Bugs.** The exercise "resulted in numerous outright bug fixes to both simulators". The paper does not list them or
  say which release carries them. The stated platform is Python 3.12+.
- **Assumption worth noting.** With several memories, SeQUeNCe's time-multiplexing delay is ignored in their model.
- **CORRECTION to the first pass.** The first pass reported "fidelity agrees, timing differs by a constant". Corrected:
  fidelity agrees only when memories are long-lived; at 18 ms it differs.
- **For the follow-on.** Four consequences.
  1. **Rates, latency and anything per second from SeQUeNCe carry a protocol-specific factor of about four.** They are
     a property of SeQUeNCe's handshake, not of the physics. Report ratios between methods, not absolute rates.
  2. Under memory decay, fidelity inherits that factor through waiting time. The dissertation's main results were
     expiry-only, where this does not bite; any decay-based follow-on result is simulator-specific until checked.
  3. **Several customers at once, which is the follow-on's whole subject, is outside what has been cross-validated.**
     That makes step 2 of the order (audit the simulator against closed forms before using it) necessary, and it is the
     reason my own contention check exists.
  4. Whether the installed release (1.0.0) includes the fixes this paper mentions is unknown to me. It has to be
     checked against the SeQUeNCe change log before any new run is trusted.

---

## 11. Choi (2026). Route choice as generative modeling: on the equivalence and generalization of logit route choice via generative flow networks. arXiv:2612.12346v1 (8 Dec 2026)

Single author (University of Minnesota, as printed). A preprint; the page carries a declaration on the use of
generative AI in its preparation and no journal reference. About 237,000 characters, the longest of the twelve.
Notes are written section by section as I read, so that the coverage statement at the end is exact.

**Sections 1 to 3 (introduction, related work, background), read.**
- Claim: with reward exp(−θ·cost) and costs that add up link by link, a trained GFlowNet's route distribution **is**
  the classical logit route choice distribution. The paper says plainly that in this case the classical method
  (Dial's STOCH algorithm, 1971) "is exact and training-free, and no learned sampler can improve on it".
- Where the author says a GFlowNet earns its place: (1) the cost is unknown and must be learned from observed routes;
  (2) the route's value does **not** add up link by link (their example: travel-time reliability); (3) the same
  problem must be solved for many contexts, where one trained model replaces many separate solves.
- Each training loss is matched to a classical method: flow matching to flow conservation at nodes, detailed balance
  to Dial's algorithm, trajectory balance to path-based loading.
- A warning in Section 3.2.4 that bears on any detailed-balance sampler: with the usual uniform backward policy,
  detailed balance with per-edge rewards converges to a **distorted** distribution; it reaches the target only with
  a backward policy proportional to path counts.
- **NAME FLAG.** This page cites trajectory balance as "Whitammer et al., 2022". Papers 8 and 9 above cite the same
  loss as "Malkin et al., 2022", and paper 7's page prints "Esmeralda S. Whitammer" in the author position where my
  first-pass notes had "Malkin". I do not know the reason for the difference. Whatever the dissertation cites for
  trajectory balance should be checked against the publisher's current record before the next revision.

**Sections 4 and 5 (method, theory) and Experiments 1 to 3, read.**
- Method: build a route link by link on an acyclic version of the road network; two-layer network; trajectory balance
  with no backward policy needed, because each route is one trajectory; ε-greedy exploration 0.3 to 0.05.
- Proposition 1 holds "at consistency" (zero loss everywhere). The paper states that with a neural policy "global
  convergence is not guaranteed in general" and that its own results are empirical.
- Corollary 1: GFlowNet = entropy-regularized reinforcement learning = recursive logit, under additive costs
  (chaining Tiapkin et al. 2024 with Zimmermann and Frejinger 2020; I have read neither).
- **Experiment 1 (losses compared, 5 seeds on the 3-route network; 3 learning rates × 3 seeds on the larger two).**
  Trajectory balance reaches the exact distribution (KL below 1e-7) everywhere. Detailed balance with a uniform
  backward policy converges to the **wrong** distribution (KL 0.056 on the small network, 0.208 and 0.200 on the
  larger two, Table 3) and does not improve with ten times the budget. With the path-count backward policy it reaches
  the target but takes about 100 times longer than trajectory balance on the grid and about 10 times on Sioux Falls.
  Flow matching on this construction never reaches the target.
- **Experiment 2a to 2c (costs that do not add up link by link).** Turn penalties: a classical link-pair model matches
  the GFlowNet exactly. Road-class diversity: the GFlowNet matches (KL about 4e-6) where the classical pairwise proxy
  cannot (KL up to 1.46); the paper calls that proxy "deliberately handicapped" and says a state-augmented classical
  model would also be exact. Travel-time reliability on Sioux Falls: the GFlowNet recovers the target (worst of 96
  runs 1.6e-5); the naive additive surrogate misses by three to four orders of magnitude, but a **fitted** additive
  model gets as close as the GFlowNet. The paper's own verdict: the gap is "practical rather than representational".
- **Experiment 2d (the scale at which a learner pays).** Reliability cost on grids from 70 to 3.2e13 routes. Exact
  classical computation is faster for delivering 50,000 routes up to the 15×15 grid; from 18×18 (about 1e9 routes) the
  trained sampler is cheaper per query, repaying its training after 179 queries at 18×18 and 45 at 20×20. Beyond
  20×20 only 4 of 12 runs passed the convergence check. **For an additive cost "the comparison reverses and none of
  this applies"**: the classical method scales with links, not routes.
- **Experiment 3.** One shared model serves four origin-destination pairs exactly (KL below 1e-7 each).

**Experiments 4 to 8 and Sections 6.9 to 6.10, read.**
- **Experiment 4 (how sharp the target is; 330 runs, 10 seeds per setting).** As the reward concentrates on a few
  routes, training needs more steps: median 500 steps at a spread-out target, 8,450 at the sharpest. At 5,000 steps,
  10 of 10 seeds succeed up to concentration κ = 2.65, then 8, 3, 1 and 0 of 10 at higher settings; at 12,000 steps
  all succeed. The stated cause is "exploration starvation": when nearly all the reward sits on a handful of routes,
  on-policy samples almost never land on them, so runs sit on a plateau and break through at a seed-dependent time.
- **Experiment 5.** Additive cost, grids up to 3.5e10 routes: converges within 5,000 steps at every size, 20 s to
  154 s, because cost follows path length and not the number of routes.
- **Experiment 6.** Sioux Falls, 8 pairs, 3 seeds: all 24 runs exact (KL below 1e-7).
- **Experiment 7.** Costs learned from observed routes, then loaded: the GFlowNet adds at most 1.2e-7 of error on top
  of the estimation error; the same learned costs loaded classically give the same answer.
- **Experiment 8.** One model conditioned on three "driver types" beats three separately trained models at the same
  total number of gradient steps (KL below 1e-7 against 4.63e-3), because the easy contexts help the hard one. Three
  seeds; one scalar context; wall-clock at parity on two of three seeds.
- **Section 6.10, "When does GFlowNet add value?", in the author's words:** for a fixed network, a known additive
  cost and a single distribution, "classical methods are strictly preferable". The learner is worth its training only
  when (i) the reward is learned from data, (ii) the cost is a whole-route quantity, or (iii) many contexts share
  structure. On small networks the case "rests entirely on amortization ..., never on per-loading speed".

**Conclusion, limitations, appendices A and B, read. Coverage: the whole page (236,898 characters of text), excluding
the reference list; figures by caption only. Proofs in Appendix A were read, not independently re-derived.**
- Limitations the author states: small networks only (largest real one 24 nodes); needs an acyclic network; static
  costs; "no experiment tests whether GFlowNet matches observed route choice behavior from real trajectory data";
  the sharpness-versus-budget result is characterized on a 70-route network only.
- Appendix B.6: detailed balance with a **learned** backward policy, and flow matching, both reach near-zero training
  loss while far from the target (KL about 0.79 on the small network). **A low training loss is not evidence that the
  sampler matches the reward** on a state space where many routes end in one shared terminal state.
- Appendix B.7 (stopping rule, 110 runs): training to a fixed horizon gave 92 of 110 reliable runs; stopping when the
  trajectory-balance loss stays below 1e-5 for three evaluations gave 110 of 110. Across 330 runs the rule fired on
  213 and every one was reliable; it declined 117, of which 26 would have passed. The author: "evidence from the
  present grid, not a guarantee".
- The page carries a declaration that the author used Claude (Anthropic) for code, experiments and editing.
- Single-author preprint (v1, 8 Dec 2026); no venue or peer review is printed on the page.

**CORRECTION against the first-pass note.** The first pass reported the headline correctly (classical is exact and
training-free when costs add up) but left out three things that matter here: (a) the loss-function result, that
detailed balance and flow matching can converge to the wrong distribution on a link-by-link construction while the
loss looks fine; (b) the budget result, that a sharply peaked reward needs many more steps and fails seed by seed
when the budget is short; (c) that even the "whole-route cost" advantage is described by the author as computational,
not representational, and appears only from about a billion routes upward.

**For the follow-on.**
1. This paper is the closest published statement of what the dissertation found by experiment. GFR's fidelity term
   multiplies along a route, so its logarithm adds link by link: on that term a classical recursion is exact, and
   the paper says no learned sampler can improve on it. A learner has room only where the reward is a whole-route or
   whole-allocation quantity (shared capacity among customers, a fidelity floor, a rate that depends on the slowest
   link), where it must be learned from data, or where one model must serve many demand patterns.
2. Whether GFR's reward is additive after taking logarithms has to be **checked from the code**, component by
   component, before any learner is built. I have not done that check in this step.
3. The dissertation's sampler trained on a sharply peaked reward. The "exploration starvation" plateau described
   here is a published candidate explanation for seed-to-seed failures such as the 7 of 48 runs that did not pass
   the separate check. This is a hypothesis to test, not a finding: nothing in this paper is about GFR.
4. Adopt for the follow-on: an exact reference distribution on instances small enough to enumerate; exact KL, not
   training loss, as the pass criterion; a stopping rule fixed in advance; concentration (κ) estimated before
   training so the budget is set from it.
5. One conditional model across many demand patterns (Experiment 8) is the regime in which this paper shows a
   learner beating separately trained learners. It did not test it against a classical method re-solved per context.

---

## 12. Zhang, Rainone, Peschl, Bondesan 2023, "Robust Scheduling with GFlowNets", arXiv:2302.05446v2 (14 Feb 2023)

**Coverage.** Whole page read (55,712 characters of text): abstract, Sections 1 to 6, Appendices A to F. Reference
list not read, except one entry opened to check a citation (see the name check below). Figures by caption only. The
venue (the first pass gave ICLR 2023) is **not printed on this page**; take it from the publisher's record.

**What the paper is about.** Scheduling the operations of a computation graph on four identical devices. The true
running time on hardware is expensive to measure, so every method trains on a cheap **proxy** of it. The proposal:
do not look for the single best schedule under the proxy; sample many good and different ones, then test the best
100 (by proxy) on the real target and keep the winner.

**Method.** Conditional GFlowNet (conditioned on the graph). Two additions: (1) a loss that needs no learned
partition function (the "log-partition variance loss": the implied log Z must be the same for every trajectory of
one graph, so minimize its variance within a mini-batch); (2) the policy is conditioned on the reward temperature,
so sharpness is chosen at sampling time. 1,000 samples, top 100 by proxy.

**Comparators.** A list-scheduling heuristic (one schedule), a genetic algorithm (BRKGA), and PPO. **No exact
solver and no known optimum**; the only bound given is the trivial one (speedup at most 4).

**Results, from the tables.**
- Table 1, one graph of about 78 nodes. **On the proxy itself the GFlowNet is not the best**: 3.21 against PPO 3.28,
  list scheduling 3.23, BRKGA 3.22. On the three "real" targets: noisy runtimes 3.05 (PPO 3.07, so level);
  bandwidth-limited 1.78 against 1.38, 1.29, 1.02; latency-limited 2.11 against 1.87, 1.80, 1.74. Its spread across
  runs is far smaller (±0.03 against ±0.34 to ±0.49). Highest diversity on all three measures.
- Table 2, unseen synthetic graphs: best single schedule 3.46 (PPO 3.48, BRKGA 3.46, list 3.44); mean of the top
  100 is the **lowest** of the four (3.41). Diversity highest. No target-model result is reported for this table.
- Table 3, 4 unseen real graphs (trained on 8): proxy 2.71 against list scheduling 2.74; targets 2.71 / 1.73 / 1.95,
  best on all three. PPO did not converge here with unchanged settings. On one diversity measure PPO is higher
  (42.70 against 26.56).
- Their own caution: "high diversity alone is not sufficient, otherwise, a uniform distribution ... would already
  suffice".
- Trajectory balance with a learned log Z performed poorly when graphs differ a lot in log Z; Appendix B shows a
  wrong log Z estimate can reverse the gradient direction. Training at one very low temperature "prevents learning";
  training over a range and sampling at the low end worked better (Appendix F).

**Limits I can see.** The number of random seeds is not stated in the text. The "target" is three models the
authors built, not hardware. No significance tests. Graphs are small (up to 128 nodes). No classical optimum.

**CORRECTION against the first-pass note.** The first pass said the GFlowNet "outperforms" the baselines. On the
objective it was trained on, it does not: it is level or slightly behind. It wins only **after** the candidates are
re-scored on a target that differs from the training objective. That distinction is the whole point of the paper.

**For the follow-on.**
1. This is the one paper of the twelve in which a GFlowNet clearly beats its comparators, and the condition is
   specific: the training objective is a **cheap, imperfect stand-in** for the real one, and several candidates can
   be tested on the real one. Diversity is insurance against the stand-in being wrong.
2. GFR has that structure in principle (a calibrated formula in training, the simulator as the target). The
   dissertation's held-out test of route sets is the closest thing already run; its recorded outcome was no
   GFlowNet advantage. I am not re-quoting its numbers here; they are in the chair report (§107 to §110).
3. A test of this idea needs: a measured gap between formula and simulator; a fixed budget of simulator trials;
   comparators that also return many candidates (a k-best classical list, a genetic algorithm); and a result
   reported on the target, with the proxy score beside it.
4. Two engineering points to carry: the variance loss for a model that must serve many networks or demand patterns,
   and temperature conditioning in place of one fixed sharp reward (which ties to the budget result in paper 11).

**Name check on the trajectory-balance citation.** This page's reference entry reads: "Nikolay Malkin, Moksh Jain,
Emmanuel Bengio, Chen Sun, and Yoshua Bengio. Trajectory balance: Improved credit assignment in gflownets. arXiv
preprint arXiv:2201.13259, 2022." Papers 8 and 9 also print "Malkin et al., 2022". Paper 11 (page dated Dec 2026)
prints "Whitammer et al., 2022" for the same loss, and paper 7's page (v4, Aug 2026) prints a third author
"Esmeralda S. Whitammer". I do not know the reason for the difference and have not looked for one. Before the
dissertation or any follow-on paper cites trajectory balance or Zhang et al. (2023), the author list must be taken
from the publisher's current record.

---

# CLOSING SYNTHESIS OF STEP 1 (written 22 Dec 2026 after all twelve notes above)

**Status of this reading.** All twelve papers were read in full by the assistant from their arXiv HTML pages, with
no agent or machine summary in between. Reference lists were not read. Figures were read by caption only. Proofs
were read, not re-derived. This is still an AI reading: nothing here is citable in the dissertation or a paper until
the author has read the passage concerned.

## A. What the twelve papers say when put side by side

**A1. On solution quality, no learned method in these papers beats an exact or near-exact classical method on the
objective both were given.** Where such a comparator was run: Teal is below the linear-program optimum (92.6% against
96.2% on small networks; 4.8% below with delay removed); no learned method beats ReduMIS in Wu et al.; the GFlowNet
of Zhang et al. (2023) is below KaMIS; GFACS is behind Concorde and LKH-3; Matovic matches at toy size (14 of 15);
Choi matches exactly, and says a learner cannot do better when costs add up.

**A2. Two apparent exceptions are comparator effects.** In both Ni and Ho papers the learned agents are level or
ahead on served requests, but the integer program was not given the success probability the agents were rewarded
on. RELiQ and the scheduling paper (12) have no exact comparator at all.

**A3. Where a learned method does win, it is for one of four reasons, each tied to a condition.**
| Reason | Paper | Condition |
|---|---|---|
| Speed: an answer within the deadline | Teal; Ni and Ho (decision time); Zhang et al. 2023 | The exact method is too slow at the size studied (Teal: from 754 nodes; under 1 s below that) |
| Robustness: the training objective is an imperfect stand-in | Zhang, Rainone et al. (12) | Several candidates can be tested on the real target |
| Many contexts served by one model | Choi, Experiment 8; paper 12, unseen graphs | Compared with other learners only, not with a classical method re-solved per context |
| Reward is a whole-object quantity | Choi, Experiments 2b to 2d | The gap is computational and appears from about a billion routes |

**A4. What is specific to GFlowNets.**
- It can re-learn a one-line greedy rule (Wu et al.: lowest-degree node on over 85% of steps).
- Its diversity paid only when followed by classical local search (Kim et al.; worse than the reward-maximizing
  learner without it).
- Constraints that tie many decisions together are hard to mask step by step (Matovic's failed maximum-flow attempt).
- The loss matters and the answer differs by problem: forward-looking detailed balance was best on independent set
  (paper 7), worse than trajectory balance on routing (paper 8); detailed balance and flow matching converged to the
  wrong distribution with near-zero loss on a link-by-link route construction (paper 11); trajectory balance with a
  learned log Z did poorly across differing graphs (paper 12).
- A sharply peaked reward needs a larger training budget and fails seed by seed when the budget is short (paper 11);
  training at one very low temperature "prevents learning" (paper 12).

**A5. What is specific to quantum networks.**
- The static problem of serving several demands at maximum rate under a fidelity floor is a linear program
  (Chakraborty et al. 2020). An exact reference therefore exists for the static multi-customer problem.
- A learned, state-conditioned router exists (RELiQ) and learned schedulers exist (Ni and Ho). Neither was compared
  with an exact optimum that had the same information.
- SeQUeNCe and QuISP agree on fidelity only for long-lived memories, differ in rate by a factor of about four for a
  structural reason, and were **not** cross-checked for several simultaneous requests (Chung et al.).

## B. What this fixes for the design of the follow-on

1. **Exact reference before any learner (step 3).** Build the linear program for the static multi-customer problem
   and a time-expanded or sampled version for the stochastic one. Time it on growing networks: the size at which it
   stops meeting the decision deadline is where a learner could first be justified on speed.
2. **A headroom gate with named conditions.** A learner goes ahead only if at least one of these is measured to
   hold: (a) the exact method misses the deadline at the target size; (b) the training objective differs measurably
   from the simulator; (c) one model must serve many demand patterns; (d) the reward is not a sum over links after
   taking logarithms. Otherwise the result is the classical method, stated as such.
3. **Comparators that exist and are fair.** The exact optimum given the same information as the learner; a one-line
   rule; a reward-maximizing learner (PPO or soft actor-critic); and, for any diversity claim, a classical k-best list
   and a genetic algorithm.
4. **A hybrid as the main candidate, with a three-arm test.** Sampler plus classical repair; classical repair alone;
   reward-maximizer plus classical repair. Only the first beating both others supports a GFlowNet claim.
5. **Training practice fixed in advance.** Whole-route actions with capacity masking; trajectory balance tested
   against one alternative; exact KL against an enumerated target on small instances as the pass criterion, not
   training loss; a stopping rule; reward normalized per instance; temperature as an input.
6. **Measurement.** Quality at a fixed deadline; diversity as mean pairwise Jaccard distance between route sets;
   results on the simulator with the formula score beside them; ratios between methods, not absolute rates.
7. **A "what did it learn" check** on every trained model: agreement of its choices with the one-line rule.
8. **Simulator audit before multi-customer claims (step 2).** Several simultaneous requests are outside the
   cross-validated range of SeQUeNCe, and the installed version has the shared-endpoint behaviour already found.

## C. Claim boundaries

- "First learned router for quantum networks" and "first reinforcement learning for entanglement scheduling" are not
  available.
- In the 677 records of the scoping search (OpenAlex and arXiv, 22 Dec 2026), the records that mention both a
  GFlowNet and "quantum" concern, by title, measurement design, unitary synthesis, error-correcting codes, circuit
  design and loop quantum gravity. By title, none concerns entanglement routing. I read none of them. This is one
  search of two open indexes; it is not proof that no such paper exists.

## D. What step 1 does not establish

- Four papers on the list could not be read (Hasibuzzaman 2026; Deng 2026; Wang 2026; Shi and Qian 2020).
- Scopus, Web of Science and IEEE Xplore were not searched; that needs the author's library access.
- No reference list was followed, so older foundational work is under-represented.
- Abstract screening of the 677 records was done by AI.
- Citation details to confirm on publishers' pages: RELiQ year (arXiv v1 is 27 Nov 2025; revision 7 cites 2026);
  venues of papers 6, 7, 8 and 12; the DOI of Chung et al. (the page prints a placeholder); the Malkin / Whitammer
  discrepancy on the trajectory-balance citation and on the author list of paper 7.
