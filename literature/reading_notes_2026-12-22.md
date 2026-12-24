# Follow-on study: reading notes, first wave (22 December 2026)

**How these were made.** Each paper was read by an AI reader agent from the arXiv abstract page and the arXiv HTML
full text. No PDF was fetched. For every paper the tool returned roughly the first 40,000 characters verbatim and the
rest as a machine summary. Items marked **[S]** rest on that summary and are NOT verified against the text.
**Nobody on the project has read these papers.** Nothing below may be cited for a specific claim until the author has
read the passage. Papers already read in the dissertation's record (Mishra and Cheong; Rode et al.; Fayyaz et al.;
Tiapkin et al.; Zhang et al. 2025) are in `GFR_Literature_Comparison_DRAFT_2026-11-21.md` and are not repeated.

---

## 1. Chakraborty, Elkouss, Rijsman and Wehner (2020). Entanglement distribution in a quantum network, a multi-commodity flow-based approach. arXiv:2005.14304; IEEE Trans. Quantum Engineering (2020), doi 10.1109/tqe.2020.3028172

Coverage: abstract page; main text verbatim through the proof of Theorem 1 (Sections I to III). Conclusion and appendices not read.

- **Problem.** Several source-destination demands served in parallel, each with an end-to-end fidelity requirement.
  Decision: the set of paths and the rate on each. Fixed graph with link capacities (maximum elementary pair rate).
  No time dynamics.
- **Method.** An edge-based linear program on a time-layered copy of the graph, then a path-extraction and
  rate-allocation algorithm. Fidelity is converted to a maximum path length. Nothing is learned.
- **Exact reference.** The linear program gives the maximum total rate *within its model*. Assumptions: all elementary
  pairs have the same fidelity; Werner states; noise-free swaps with success probability q; no distillation;
  deterministic elementary generation; perfect on-demand memories. Solved with PuLP.
- **Evaluation.** One example: the 50-node SURFnet topology, four demands. No baselines, no repeated runs, no measured
  solve times (worst-case bounds only).
- **For the follow-on.** This is the exact multi-customer reference in the fluid (rate) model. It says nothing about
  finite memories, decay or a changing state, which is where the follow-on's question lives.

## 2. Ni and Ho (2026). Scheduling concurrent entanglement requests in quantum networks. arXiv:2605.04767 (v2, 31 July 2026). Preprint

Coverage: abstract page; main text verbatim through Section VI-A. Sections VI-B to VIII by summary only.

- **Problem.** In each time slot a central scheduler chooses which requests run in parallel and assigns each one or
  more edge-disjoint paths. Many requests at once, random sources and destinations, retries. Shared: link channels
  (five concurrent attempts per link) and memories.
- **Methods.** Three heuristics; a mixed-integer linear program; a PPO reinforcement-learning policy.
- **Exact reference.** The mixed-integer program is described as giving an optimal allocation per slot. No optimality
  gap or solver name seen in the text read.
- **[S] Evaluation.** Watts-Strogatz and random geometric graphs of 10, 20 and 30 nodes; 1,000 slots per method;
  no held-out test described. Decision times on the 30-node network: heuristics 0.66 to 3.77 ms, PPO 18.39 ms,
  mixed-integer program 166.62 ms.
- **[S] Results.** 20 nodes, no retries: successes 5,204 (best heuristic), 5,429 (integer program), 5,459 (PPO).
  The paper frames the outcome as trade-offs between delay and success.
- **For the follow-on.** The closest published study of the follow-on's own setting, and a warning: on networks of
  this size the exact program answers in a fraction of a second and the best heuristic is within a few per cent
  of it (if the summary figures hold). **Read sections VI-D to VII in full before the headroom gate is designed.**

## 3. Meuser, Weil, Lahiri and Paraschiv. RELiQ: scalable entanglement routing via reinforcement learning in quantum networks. arXiv:2511.22321 (v1, 27 November 2025); IEEE Trans. Communications 74, 1860-1875 (2026), doi 10.1109/TCOMM.2025.3640083

Coverage: abstract page; text verbatim through part of Section IV-A. Sections IV-B to V-B by summary; V-C onward not read.
(The dissertation's record of 22 November says the assistant read the preprint in full then; the two readings agree
on the points below.)

- **Problem.** Decentralized: agents at repeaters plan routes hop by hop. Several pairs at once; several agents may
  serve one pair. Links are reserved during planning. Stored pairs decay.
- **[S] State and action.** Local observation plus messages from neighbours through a graph neural network; one next
  hop per step with masking.
- **Comparators.** Three learned baselines and six heuristics (stated in the introduction). [S] The learned baselines
  failed to converge and were dropped from the main comparison.
- **Exact reference.** None. The related-work section says exact solutions are known only for simple topologies such
  as chains.
- **[S] Evaluation.** 10 to 1,000 repeaters, 1 to 100 pairs, random and real-world topologies, 100 runs per
  experiment. The simulator is not named in the text read.
- **[S] Code.** Said to be at github.com/meusert/RELiQ. Not seen verbatim; not opened.
- **Dating.** The DOI carries 2025 and the journal reference on arXiv gives volume 74 (2026). Cite the version of
  record after checking the publisher's page.
- **For the follow-on.** A required comparator. How far it sits below an optimum is unknown, because none is reported.

## 4. Xu, Yan, Singh, Chiu, Rush and Yu (2023). Teal: learning-accelerated optimization of WAN traffic engineering. arXiv:2210.13763 (v4); ACM SIGCOMM 2023

Coverage: abstract page; text verbatim through Section 3.3. The evaluation sections by summary only.

- **Problem.** Classical wide-area networks: split each demand over preconfigured paths, recomputed about every five
  minutes. The stated reason a solver is not enough: a commercial solver needs 5.5 hours per allocation on a
  topology of about 1,700 nodes.
- **Method.** A graph neural network over links and paths, a shared policy trained with multi-agent reinforcement
  learning, then two to five iterations of a classical correction step (ADMM) to repair capacity violations.
- **Reference.** The linear-program optimum is computed offline where feasible and used as the yardstick.
- **Results.** Abstract: near-optimal allocations, 197 to 625 times faster than other acceleration schemes with 6 to
  32% more demand satisfied. [S] About 4.8% below the full linear program on one topology at about 616 times its
  speed. [S] It loses to a linear-program variant at 20 times traffic variance. [S] Permanent topology changes need
  retraining of 6 to 10 hours.
- **For the follow-on.** The clearest published example of the claim the follow-on would test: a learned allocator
  justified by speed, measured against the exact optimum, with a classical repair step. The case rests on the solver
  taking hours. On a 20- to 30-node quantum network the solver takes milliseconds to seconds (item 2).

## 5. Wu, Zhao and Arora (2026). Unrealized expectations: comparing AI methods vs classical algorithms for maximum independent set. arXiv:2502.03669 (v3); Transactions on Machine Learning Research

Coverage: abstract page; Sections 1 and 2, Tables 2 and 3, and most appendices verbatim. Sections 3 (rest), 4 to 6 by summary.

- **What was compared.** Classical: degree-greedy and two KaMIS solvers. Learned: a reinforcement-learning method,
  a GFlowNet-based method (LTFT), and two diffusion methods. Fixed resource budgets per class of method.
- **Result.** In every table row read, the classical solver ReduMIS is best or tied; no learned method beats it. The
  gap widens on larger and denser graphs. The simple degree-greedy rule beats the GFlowNet-based method in some rows.
- **Explanation offered.** The abstract says the GFlowNet-based method ends up reasoning like degree-greedy.
- **For the follow-on.** Independent evidence, on a different problem, for the pattern the dissertation found. It sets
  the prior for the headroom gate: assume the classical method wins until measured otherwise.

## 6. Zhang, Dai, Malkin, Courville, Bengio and Pan (2023). Let the flows tell: solving graph combinatorial optimization problems with GFlowNets. arXiv:2305.17010; NeurIPS 2023

Coverage: abstract page; Sections 1 to 3.3 (part) verbatim. Experiments by summary only.
**Author list to verify:** the reader agent reported the third author as "Esmeralda S. Whitammer", which I believe is
a misreading; I recall Nikolay Malkin, from memory and not re-verified. Check against the proceedings before citing.

- **Method.** One GFlowNet **conditioned on the graph and shared across graphs** (amortized), with a graph neural
  network encoder. This is the conditional construction the follow-on would need.
- **[S] Results.** Gurobi and KaMIS give better solutions on maximum independent set; the GFlowNet is the best of the
  learned methods on several tasks; inference is slower than one-pass learned methods.
- **For the follow-on.** Shows the conditional, amortized GFlowNet exists and trains. Does not show it beating a
  classical solver on quality.

## 7. Kim, Choi, Kim, Son, Park and Bengio (2025). Ant colony sampling with GFlowNets for combinatorial optimization. arXiv:2403.07041 (v4); AISTATS 2025

Coverage: abstract page; Sections 1 to 5.1 with Tables 1 and 2 verbatim. Ablations and appendices by summary.

- **Method.** A graph neural network maps each instance to a prior for a GFlowNet policy (amortized across
  instances), refined by ant-colony search, with local search used in training and at test time.
- **Results (Table 2).** Gaps of 1.56% and 2.63% on 500- and 1,000-city tours, better than the learned comparator
  (1.77%, 2.87%). The classical solver LKH-3 is more accurate (0.02%, 0.10%). [S] Without local search the learned
  comparator beats it.
- **For the follow-on.** The gain over other learned methods comes with a classical search wrapped around the sampler.
  A follow-on design should plan for a hybrid (sampler plus repair or search), as Teal also does.

## 8. Matovic (2025). Exploration through generation: applying GFlowNets to structured search. arXiv:2510.21886 (v1). Preprint, single author, no venue

Coverage: abstract page; Sections 1 to 3.3 (part) verbatim.

- Shortest path, spanning tree and tours on graphs of 4 to 12 nodes. The sampler reproduces the classical optima on
  the instances tested. No advantage over the classical algorithms is claimed; the work is called a proof of concept.
- **For the follow-on.** Context only.

## 9. Chung et al. (2026). Cross-validation of open-source quantum network simulators. arXiv:2610.09322 (v1, 7 October 2026). Preprint

Coverage: abstract page; Sections I to VI-C verbatim. Discussion and appendix by summary.

- QuISP against SeQUeNCe on four experiments, **each with a single connection**. Memories per node 1 to 16; link
  lengths 20 to 40 km; at most two end nodes and one repeater.
- SeQUeNCe runs the generation protocol for every memory pair on a link at the same time (parallelism inside one
  connection). SeQUeNCe is slower by a factor of about 4.2 because it handshakes for every pair.
- The two agree where memories are perfect and differ at finite coherence times.
- [S] Future work lists networks serving several independent requests at once.
- **For the follow-on.** No published validation of SeQUeNCe with several simultaneous requests was found. The
  project's own check of 22 December (see `../sim_check/`) is therefore the only evidence it has.

---

## What the first wave fixes for the design (the assistant's reading; to be checked by the author)

1. **The setting is occupied.** Several simultaneous requests with shared links and memories has an exact fluid
   formulation (item 1), a per-slot integer program with a learned comparator (item 2) and a decentralized learned
   router (item 3). "First" is not available as a claim for any of these.
2. **The published case for a learned allocator is speed at scale, measured against the exact optimum** (item 4).
   Where a learned method is compared on solution quality with a strong classical solver, the classical solver wins
   in every paper read (items 5, 6, 7 and, in the dissertation's record, Zhang et al. 2025).
3. **At 10 to 30 nodes the exact program is fast** (item 2, summary figures: 167 ms). The headroom the follow-on needs
   (an optimum too slow for the decision rate) is therefore unlikely at the dissertation's network size. It would
   have to be shown at a size or decision rate where the solver falls behind, and that size has not been measured.
4. **A conditional, amortized GFlowNet is prior art in combinatorial optimization** (items 6, 7). What is not found in
   anything read: one applied to entanglement allocation among several customers. A full prior-art search has not
   been made.
5. **Comparators the design must carry:** the exact or integer program; the best simple heuristic; a reinforcement
   learner on the same states and actions (soft, after Tiapkin et al.); RELiQ; and a hybrid of sampler plus classical
   repair.

---

# Second wave (same day), chosen from the abstract screening

Same method and the same caution: reader agents, first part verbatim and the rest by machine summary [S]; not read by the author.

## 10. Ni and Ho (2026). Concurrent entanglement purification scheduling in dynamic quantum networks. arXiv:2610.26900 (v1, 16 October 2026). Preprint

Coverage: abstract page; text verbatim through Section V-F. Sections VI to VIII and appendices by summary.

- **Problem.** Per time slot, choose which candidate paths of queued requests to activate; Poisson arrivals, several
  requests per slot; shared link channels and memories.
- **Methods.** A per-slot mixed-integer program; three reinforcement learners (double DQN, PPO, SAC) on a graph
  encoder; two simple rules.
- **Result (abstract).** Reinforcement learning reaches up to 6% higher success than the integer program, 16.5% above
  one simple rule and 19.5% above the other. The integer program has the best fairness and the lowest pair
  consumption in most scenarios.
- **[S] Why the learner can beat the program.** The program's objective counts scheduled requests and evenness of
  paths. It has no term for the probability that a scheduled path succeeds, and it is solved slot by slot. The
  learner is rewarded for requests that actually succeed. So the learner is not beating an exact optimum of the same
  objective; it is optimizing a better-specified objective under randomness.
- **[S] Evaluation.** One 20-node Watts-Strogatz topology, used for training and evaluation; number of seeds and
  decision times not stated; no generalization test.
- **For the follow-on.** This is the most useful single finding of the day. It locates where headroom can exist in
  this setting: **not in search over a known deterministic objective (the dissertation's case), but where the exact
  program is myopic or blind to stochastic outcomes.** It also shows the trap: a learner "beating the optimizer" can
  mean only that the optimizer was given the wrong objective. A fair gate must first give the classical side the
  right objective (expected successes, with a look-ahead) and only then measure the gap.

## 11. Choi (2026). Route choice as generative modeling: on the equivalence and generalization of logit route choice via generative flow networks. arXiv:2612.12346 (v1, 8 December 2026). Preprint, single author

Coverage: abstract page; abstract, Section 6 introduction, 6.1 and 6.2 to 6.2.3 verbatim. Sections 2 to 5 (the proofs) by summary only.

- **Claim (abstract).** With link-additive costs and a Boltzmann reward, a GFlowNet recovers exactly the logit
  route-choice distribution; GFlowNets, maximum-entropy reinforcement learning and the recursive logit model give
  identical distributions. On three small networks all four methods agree with path enumeration to a divergence
  below 1e-7.
- **Where the generative model adds something (Section 6.2, verbatim).** When the cost of a route is NOT a sum over
  its links (a route-level diversity term; a reliability term of the form mean plus a multiple of the standard
  deviation), the additive models cannot represent the target and the GFlowNet still matches it.
- **For the follow-on, and for the dissertation's own account.** It restates in transport terms what the dissertation
  found: with an additive (linear) objective the sampler reproduces something a classical recursion already gives.
  The room for a generative model is in **non-additive, route-level or set-level objectives**. The dissertation's
  worst-case portfolio objective is of that kind, and there the binding fact was the small candidate set, not the
  objective. Read Sections 3 to 5 before citing any of this.

## 12. Zhang, Rainone, Peschl and Bondesan (2023). Robust scheduling with GFlowNets. arXiv:2302.05446 (v2); ICLR 2023

Coverage: abstract page; text verbatim through Section 5.1 and Figure 2. Tables and later sections by summary.

- **Argument.** The objective that can be computed cheaply (a proxy) differs systematically from the true cost on
  hardware. A schedule that is optimal for the proxy can be poor on the target. So generate many good and different
  schedules by the proxy, test a short list on the target, keep the best.
- **Method.** A GFlowNet conditioned on the problem graph and on a temperature; 1,000 samples, top 100 by proxy.
- **[S] Results.** Most diverse candidates and best average target speed-up; generalizes to unseen graphs. No exact
  or constraint-programming baseline seen in the text read.
- **For the follow-on.** The cleanest published rationale for diversity: **a cheap model that is known to be wrong in
  ways that matter.** The dissertation already tested the nearest version of this (spreading as a hedge against
  estimation error, the held-out test) and found classical and equal-weight spreads did as well. A follow-on would
  have to show a proxy-to-target gap large enough to matter, and a classical "keep the best few" archive is the
  comparator to beat.

## Not read: the pages refused automated access

- Hasibuzzaman et al. (2026), "Cascading congestion collapse and proactive admission control in quantum networks",
  Research Square preprint, doi 10.21203/rs.3.rs-10457949/v1. The abstract in the search record says its formulas were
  checked against SeQUeNCe. **This bears directly on whether SeQUeNCe has been run under load by others. The author
  should open it.**
- Deng et al. (2026), Procedia Computer Science, doi 10.1016/j.procs.2026.03.365 (a learned allocator reported to
  beat an integer program).
- Wang et al. (2026), IEEE Transactions on Networking, doi 10.1109/ton.2026.3683478 (deferred path selection; learned
  against an integer program). Not attempted: subscription journal, no preprint found by title.
- Shi and Qian (2020), SIGCOMM (the Q-CAST model for concurrent requests). Not attempted in this wave; the preprint
  appears in the search as "Modeling and designing routing protocols in quantum networks" (2019).

## Additions to "what the reading fixes for the design"

6. **Where headroom can exist (item 10):** stochastic outcomes and look-ahead, which a per-slot deterministic program
   ignores. The gate must compare a learner with a classical method that has been given the same information and the
   same objective (for example a stochastic or rolling-horizon program), or the comparison is unfair in the learner's
   favour.
7. **Where a generative model is more than a recursion (item 11):** objectives that are not sums over links.
8. **The one rationale for diversity that survives (item 12):** a cheap objective that differs from the true one.
   The comparator is a classical archive of the best few solutions.
