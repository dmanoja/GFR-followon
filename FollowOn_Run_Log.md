# Follow-on study: run log (dated, append-only)

A follow-on to the dissertation, opened on the author's word of 22 December 2026 ("a follow on to this thesis";
"this can be taken up, Milestone 2 submission is not a hurdle"). It is NOT part of the dissertation. It changes no
title, scope, hypothesis or result of the thesis, and the dissertation's ruling of 21-22 November (no further
simulation for the thesis) is untouched. The thesis logs (GFR_Run_Log.md, the chair report) carry a pointer only.

Question the follow-on would study (from the extension note of 21-22 November, kept as future research): where several
customers share links, the network state changes, and a plan is needed faster than an optimizer can give it, does a
generative model conditioned on the network state add measurable value over a simple randomized rule, a capacity-aware
classical optimizer, entropy-regularized reinforcement learning, and a published state-conditioned learned router?

Order of work agreed: (1) read first; (2) audit the simulator; (3) exact solution and a headroom gate; (4) choose the
problem; (5) conditional hypotheses with comparators that exist; (6) method habits from day one; (7) business strand.

---

2026-12-22 19:51 IST  SIMULATOR CHECK 1, PREDICTIONS (written before any run). Question from the author: can SeQUeNCe show several
    customers competing at once?
  What the installed source says (sequence 1.0.0, read today):
    - network_management/rsvp.py, schedule(): a reservation books memory_size memories at an end node and twice that at a
      relay, per memory and per time window (memory_timecard.py); it is refused only if too few memories are free in the
      window. So admission-level competition for relay memories is implemented.
    - network_management/reservation.py, __eq__ and __hash__: two reservations compare EQUAL when initiator, responder,
      start time, end time, memory size, fidelity and entanglement number agree. Identity and path are NOT compared.
    - resource_management/resource_manager.py, generate_load_rules(): a reservation's memories at a node are collected by
      "if reservation in card.reservations", which uses that equality, and the generation rules then take the first
      memory_size of them.
  Inference (mine, to be tested): two requests for the SAME pair with the SAME window and size are equal, so at the shared
    end nodes both reservations' rules are given the same first memory_size memories and the rest sit idle. That would
    explain the record of September (run log line 177: "shared end nodes engaged only half their booked memories";
    "exactly one reservation always wins"). Two DIFFERENT customers (different node pairs) are never equal, so the defect
    should not touch them.
  Test network: 8 routers, 50 memories each, attenuation 5.3 on every link. Customer 1: 0-2-3-4. Customer 2: 1-2-3-5
    (shares relays 2 and 3 and the link 2-3 with customer 1). Second route for customer 1: 0-6-7-4 (link-disjoint).
    Five memories per request, fidelity 0.85, window 1 s to 2 s, requests launched 50 ms apart.
  P1  Two customers, ample relay memory: both approved; at every node the two reservations' rules name disjoint memories.
  P2  Two customers, relays 2 and 3 cut to 15 memories: the first is approved (needs 10), the second is REJECTED (needs
      10, 5 free), and its bookings are released.
  P3  Same pair, two disjoint routes, identical requests: both approved, 10 memories booked at each end node, and both
      reservations' generation rules name the SAME five memories at nodes 0 and 4.
  P4  As P3 but the second request ends 1,000 ps earlier: the rules name disjoint memories at nodes 0 and 4.
  P5  Full 1 s episodes, two customers, ample memory: both customers deliver in most episodes, at rates of the same order
      as when each runs alone. Not expected to be identical seed for seed, because they share the link 2-3 and its
      midpoint station. I am NOT certain the shared link behaves; this is the part of the test that could fail.
  P6  Full episodes of case P4: both routes deliver for the same pair. Less certain than P5 (the application layer maps
      memories to reservations and has not been read in full).

2026-12-22 20:04 IST  SIMULATOR CHECK 1, INSPECTION RESULTS (sim_check/contention_check.py, mode "inspect", seed 42, about 2 CPU-seconds
    each; files sim_check/out/*_inspect_seed42.json).
  P1 HELD. Two customers, ample memory: both approved. Relays 2 and 3 each hold memories 0-9 for customer 1 and 10-19 for
     customer 2; the rules of each reservation name only its own memories.
  P2 HELD. Relays cut to 15 memories: customer 1 approved, customer 2 REJECTED; no booking of customer 2 remains at any node.
  P3 HELD. Same pair, identical requests: both approved; end nodes 0 and 4 book memories 0-4 and 5-9, but the generation
     rules of BOTH reservations name memories 0-4. Memories 5-9 have no generation rule. (Detail I had not predicted: the
     second reservation's swap and purification rules name all ten memories.)
  P4 HELD. Second request ends 1,000 ps earlier: the two reservations' rules name disjoint memories (0-4 and 5-9).
  So: admission-level competition between different customers works as the source says; the September limitation is the
    equality test in Reservation, and it applies only to identical requests for the same pair.
  P5 and P6 (full 1 s episodes: do both customers actually deliver?) launched in the background, 20 episodes, seeds 42-45.
    Results to be appended when they finish.

2026-12-22 20:04 IST  STEP 1 (READ FIRST), DAY 1.
  Search. literature/search_2026-12-22/run_search.py: ten new strings (F1-F10) aimed at the follow-on question, on
    OpenAlex (title and abstract, from 2018) and arXiv (abstract). String F9 was first run with the bare word SeQUeNCe,
    which the indexes read as "sequence" (143,879 and 17,566 hits); those rows were discarded and the string rerun
    without it. 884 records retrieved, 677 unique by title, 101 of them already in the search of 28 November, 642 with
    an abstract. Known papers recovered: Chakraborty 2020, Shi and Qian 2020, RELiQ, Rode, Ni, Teal, Tiapkin, Wu.
    NOT recovered: Mishra and Cheong 2026; so recall is incomplete.
  Screening. Protocol fixed first (search_2026-12-22/screening/protocol.md). Six AI reader agents, abstracts only, no
    human check: A (bears on the design) 66, B (context) 413, X (not relevant) 163, U (no abstract) 35. Merged file
    search_2026-12-22/abstract_screened.csv. Of the 66 class A records 42 were not in the November set.
    No record combines a generative model with quantum-network routing or allocation (one keyword hit, class X).
  Reading. Twelve papers read by AI reader agents from arXiv HTML (first part verbatim, the rest by machine summary,
    marked [S]); two pages refused automated access; notes in literature/reading_notes_2026-12-22.md.
  What the reading changes, in one line each (the assistant's reading, unverified by the author):
    - The multi-customer setting has an exact fluid formulation (Chakraborty 2020), a per-slot integer program with a
      learned comparator (Ni and Ho 2026, two preprints) and a decentralized learned router (RELiQ).
    - The published case for a learned allocator is speed at scale against the exact optimum (Teal: the solver needs
      5.5 hours at about 1,700 nodes). At 30 nodes the integer program is reported at 167 ms [S].
    - Where a learner is reported above an integer program (Ni and Ho, purification), the program ignores the chance that
      a scheduled path fails and plans one slot at a time [S]. Headroom, if any, is in stochastic outcomes and
      look-ahead, not in search.
    - Learned against strong classical solvers on solution quality: the classical solver wins in every paper read.
    - RELiQ: the DOI carries 2025; the journal reference on arXiv gives volume 74 (2026). Year to be checked at the
      publisher before citing.
  Still the author's: subscription databases; the paywalled papers; reading the papers.

2026-12-22 20:18 IST  SIMULATOR CHECK 1, FULL EPISODES, INTERIM: THE TEST AS DESIGNED CANNOT ANSWER P5.
  The eight solo episodes are in (sim_check/out/solo1_full_seed42-45.json, solo2_full_seed42-45.json; 1,095 to 1,174
    CPU-seconds each). Every one was approved, every booked memory was engaged at 0.5 s, and NONE delivered a pair
    (0 of 8). I had assumed without checking that a three-hop route with five memories and link attenuation 5.3 would
    deliver within one second. It does not. With no deliveries alone, "do both deliver together" cannot be compared.
    This is a fault in my design, not a finding about the simulator. The twelve joint episodes still running will be
    recorded when they finish but are not expected to be informative on delivery.
  REDESIGN, PREDICTIONS WRITTEN BEFORE THE RUN. Same network, routes, five memories and window; link attenuation 3.0,
    which the stored calibration (src/surrogate.py, CAL_ATTEN/CAL_SUCCESS) maps to link success 1.00. Cases solo1,
    solo2, two_ample, same_ident, same_offset; seeds 42 and 43; ten episodes.
    R1  Solo: each customer delivers at least one pair in both seeds.
    R2  Two customers together: both deliver in both seeds; pairs per customer within about a factor of two of solo.
        Still the prediction that could fail (shared link 2-3).
    R3  Same pair, identical requests: the pairs delivered in total are about those of ONE route alone.
    R4  Same pair, second request 1,000 ps shorter: both routes deliver; total pairs clearly above solo1.

2026-12-22 20:33 IST STEP 1, SECOND PASS COMPLETE: THE TWELVE PAPERS READ IN FULL BY THE ASSISTANT.
What was done. Each of the twelve papers was opened as its arXiv HTML page in the built-in browser and read end to
end by the assistant, with no reader agent and no machine summary. Reference lists were not read; figures by caption
only; proofs read, not re-derived. Nothing was downloaded. A verified note was written per paper as it was finished,
with corrections against the first-pass (agent) notes marked CORRECTION.
File. literature/reading_notes_verified_2026-12-22.md (notes 1 to 12 and a closing synthesis). The first-pass file
literature/reading_notes_2026-12-22.md is kept unchanged for comparison.
Corrections to my earlier statements. (1) "The classical solver wins on quality in every paper" was too strong: in
both Ni and Ho papers the learned agents are level or ahead on served requests, because the integer program was not
given the success probability. (2) "The GFlowNet is worse than greedy" (Wu et al.) should read 7 settings lower and
7 higher, by my count from their Table 2. (3) Chung et al.: fidelity agreement holds for long-lived memories only.
(4) Kim et al.: the GFlowNet result reverses without local search. (5) Matovic: 14 of 15 matched, not all.
(6) Zhang, Rainone et al.: the GFlowNet is not best on the training objective; it wins on the re-scored target.
Main reading result. In these twelve papers no learned method beats an exact or near-exact classical method on the
objective both were given. Learned methods win on speed at scale, on robustness when the training objective is an
imperfect stand-in, when one model serves many contexts, and when the reward is a whole-object quantity at very
large size. The static multi-customer quantum problem has a linear-program reference (Chakraborty et al. 2020).
Open citation checks. RELiQ year; venues of papers 6, 7, 8, 12; Chung et al. DOI; and a name discrepancy: pages of
2023 and 2025 print "Malkin et al., 2022" for trajectory balance, pages dated Aug and Dec 2026 print "Whitammer".
Reason unknown; not investigated.
Limits. An AI reading; four listed papers unread; Scopus, Web of Science, IEEE Xplore not searched; no reference
list followed.

2026-12-22 20:33 IST SIMULATOR CHECK 1, REDESIGN, INTERIM: R1 HELD.
Files: sim_check/out/solo1_att3_full_seed42.json, solo1_att3_full_seed43.json, solo2_att3_full_seed42.json,
solo2_att3_full_seed43.json. At attenuation 3.0 a single customer alone delivered 71, 71, 70 and 67 pairs in one
simulated second (routes 0-2-3-4 and 1-2-3-5), mean fidelity 0.8757 in all four, 430 to 470 CPU-seconds each.
Prediction R1 (a solo route delivers at least one pair on both seeds) HELD. R2, R3, R4 and the original P5, P6 are
not yet answerable: the joint episodes (two_ample, same_ident, same_offset) were still running at this time.

2026-12-22 20:46 IST SIMULATOR CHECK 1, REDESIGN RESULTS: R1 TO R4 ALL HELD (attenuation 3.0, seeds 42 and 43).
Files: sim_check/out/*_att3_full_seed42.json and *_att3_full_seed43.json (ten episodes, one simulated second each,
5 memories per end node, 50 per relay, 430 to 967 CPU-seconds each). Mean fidelity 0.8757 in every delivering case.
  Case                                   seed 42            seed 43
  solo1  (0-2-3-4 alone)                 71                 71
  solo2  (1-2-3-5 alone)                 70                 67
  two_ample (both, sharing relays 2, 3)  67 and 66          69 and 68
  same_ident (0-2-3-4 and 0-6-7-4,       64 and 0           62 and 0
              identical requests)
  same_offset (same, second request      71 and 67          71 and 63
              1,000 ps shorter)
R1 HELD: every solo run delivered.
R2 HELD: two different customers sharing two relays both delivered, each within 6% of its solo count (67/71, 66/70,
  69/71; 68 against 67 solo). Relay memory was ample (50), so this shows coexistence, not scarcity.
R3 HELD: with identical requests for one pair the second route delivered nothing and the total (64, 62) was no more
  than one route alone (71). At the end nodes the second request's rules were loaded on all ten memories while the
  first held five of them (rule_memories in the JSON), which is the Reservation-equality behaviour read from source.
R4 HELD: shortening the second request by 1,000 ps gave it its own five memories and both routes delivered
  (138 and 134 in total against 71 alone).
Original P5 and P6 (attenuation 5.3) remain unanswerable: solo runs delivered nothing there, and the two joint runs
  finished so far at 5.3 (two_ample_full_seed42.json, two_ample_full_seed43.json; about 2,650 CPU-seconds each) also
  delivered nothing for either customer. With no deliveries there is nothing to compare. The remaining 5.3 episodes
  are still running and are expected to add nothing; they are left to finish and will be noted, not interpreted.
What this does and does not show. SeQUeNCe 1.0.0 can run two customers at once on shared relays and deliver for both,
and two routes for one customer if their requests are made distinguishable. NOT shown: delivery when relay memory is
scarce (only the booking-level rejection was checked, by inspection); more than two customers; any network but this
8-router one; more than two seeds; memory decay (expiry-only settings). Chung et al. (2026) did not cross-validate
simultaneous requests, so these counts have no external check.

2026-12-22 21:05 IST SIMULATOR CHECK 1, ORIGINAL BATCH AT ATTENUATION 5.3 FINISHED: P5 AND P6 NOT ANSWERABLE.
Files: sim_check/out/{solo1,solo2,two_ample,same_ident,same_offset}_full_seed42-45.json (20 episodes, 1,095 to 2,679
CPU-seconds each). Every request in every episode was approved. Pairs delivered across all 20 episodes: 2 in total
(same_ident seed 42, first route, 1 pair; same_offset seed 42, second route, 1 pair); the other 18 episodes
delivered none, including all eight solo runs and all four two_ample runs.
Reading. Two pairs in twenty simulated seconds is too few to compare any case with any other, so predictions P5 and
P6 as written for this setting are neither held nor contradicted; they are not answerable. The earlier statement
that these episodes were expected to add nothing is confirmed in substance (2 pairs, not 0). The design fault was
mine: a one-second window at a link setting where a three-hop route seldom completes. The question P5 and P6 asked is
answered at attenuation 3.0 by R2 to R4 above. Simulator check 1 is closed; no programs from it are still running.

2026-12-22 21:41 IST ANALYSIS (no simulation): HOW STEP 1 CHANGES THE APPROACH, AND WHAT THRESHOLDS ARE REALISTIC.
Asked by the author. Sources read for the answer: the "Basis" sentences under H1 to H4 in GFR_Chapter1to3.docx
(the 40% is "the conservative lower bound of the 40-71% gains GFlowNets have shown over reinforcement learning in
combinatorial and sequence-design tasks (Jain et al., 2022)", "a provisional target open to revision"; the 90% is
"a standard high-availability service-level target"); revision 7 Table 2 and Cycle 2 and 3 text; thesis run log
lines 348 and 946; verified reading notes 5 and 12. I have not checked the 40-71% range against Jain et al.
Recommendation given (for the follow-on only; H1 to H4 of the thesis stay as approved): replace "beat RL by 40%"
with (a) non-inferiority to the certified optimum within 5%; (b) where a gate condition holds, a gain of at least 10%
over the best comparator with the interval above zero (wins in the papers read were 6 to 32%, each conditional);
(c) availability treated as a service requirement measured with no router, not as a router hypothesis. These
figures are my proposals from other domains' results; they are to be fixed after step 3 measures the headroom and
before any learner is trained.

2026-12-22 21:55 IST STEP 2 (AUDIT AND NO-ROUTER MEASUREMENT), PREDICTIONS WRITTEN BEFORE THE RUN.
Checked first, as the standing rule requires: the thesis record already holds (a) an exact joint linear program for
two customers sharing relays, with a capacity threshold below which sequential admission fails (run log 20 Oct, A3;
data/joint_dense.csv), (b) a GFlowNet against annealing under that coupling, which annealing won (20, 21 and 25 Oct),
(c) an occupancy model of contention (contention.py, multitenant.py, lossnet.py), and (d) a gated plan for exactly
this follow-on (GFR_Extension_Proposal_StateConditioned_GATED_2026-11-21.md, gates 1 to 3). All of (a) to (c) were
computed on stored single-route episodes plus an occupancy layer, "a model on a model". None ran two customers in
SeQUeNCe itself. So what is new to measure is what the simulator itself delivers per route and per memory, with and
without a second customer, which the abstract model of step 3 needs as its inputs.
Script: sim_check/route_capacity.py (requests fixed by hand; no router). Network, memory settings, seeding as in
simulator check 1; attenuation 3.0; one simulated second; seeds 42 and 43; 20 episodes; outputs sim_check/out_step2/.
  Runs.  m1, m2, m3, m8: route 0-2-3-4 with 1, 2, 3, 8 memories (5 memories already measured: 71 and 71 pairs).
         h1, h2, h4: 5 memories on 2-3 (1 hop), 0-2-3 (2 hops), 6-0-2-3-4 (4 hops).
         sc20, sc15: customers 0-2-3-4 and 1-2-3-5, 5 memories each, relays 2 and 3 cut to 20 and to 15 memories.
         sp73: the same two customers with 7 and 3 memories, relays at 20.
  Source read for S2: sequence/app/request_app.py lines 133-143: a pair is counted only if its fidelity is at least
    the fidelity named in the request (0.85 here). src/surrogate.py: fidelity = 0.99^hops x 0.95^(hops-1).
  S1  Delivery is proportional to memories: pairs per memory at 1, 2, 3 and 8 memories each within 20% of the
      5-memory figure (14.2). About 70% sure; one memory may be lumpy.
  S2  Fidelity 0.9900 at 1 hop and 0.9311 at 2 hops, to four decimals; pairs rise as hops fall (1 hop > 2 hops > 71).
      The 4-hop route has fidelity 0.8236, below the 0.85 floor, so it is approved and delivers NO counted pair.
  S3  Relays at 20 (exact fit): both approved, each within 10% of its solo count (71 and 70; 71 and 67).
  S4  Relays at 15: customer 1 approved and within 10% of solo; customer 2 rejected, 0 pairs.
  S5  Split 7 and 3: both approved; ratio of pairs between 1.75 and 3.1; total within 15% of the sc20 total.

2026-12-22 21:57 IST STEP 3 (EXACT SOLUTION AND HEADROOM GATE), DESIGN, THRESHOLDS AND PREDICTIONS, WRITTEN BEFORE ANY CODE IS RUN.
Abstract model, built to match what the simulator does (source read in simulator check 1): a request on a route
with m memories books m memories at each end node and 2m at each relay; a node has a fixed number of memories; a
route of more than 3 hops falls below the 0.85 fidelity floor and counts for nothing; delivery is taken as
a_h x m pairs per second for a route of h hops, with a_h to be read from the step 2 measurements.
Static problem. K customers (node pairs), each wanting up to 5 memories, candidate routes = all simple paths of at
most 3 hops (at most 8, shortest first). Choose whole numbers of memories per customer and route.
  Objective O1: total pairs per second. Objective O2: the largest achievable minimum share (each customer's rate
  divided by what it would get alone), ties broken by total.
  Exact method: integer linear program, scipy.optimize.milp (HiGHS), scipy 1.18.0. Linear-program relaxation as bound.
  Simple rules, no solver: (i) first come, first served on the shortest route, all or nothing (what SeQUeNCe does);
  (ii) the same with fall-back to the next route and to a smaller request; (iii) greedy by value per memory used
  (for O2: give the next memory to the worst-served customer).
  Instances: 20-node small-world and random graphs, node memories 10, 20, 50, customers 5, 10, 20, 100 instances per
  cell, seeds fixed in the script.
Timing. Small-world graphs of 20, 50, 100, 200, 500, 1,000 nodes, as many customers as nodes, node memories 20; time
  for route listing plus exact solution, 5 instances per size, 60 s limit.
Dynamic problem, tiny and exact. The 8-router network of the simulator checks. Requests arrive at random (Poisson),
  hold 5 memories for a random time of mean 1 s, three customer classes: A = pair 0-4 with routes 0-2-3-4 and
  0-6-7-4; B = pair 1-5 on 1-2-3-5; C = pair 2-3 on the direct link. Relays 2 and 3 have 20 memories, nodes 6 and 7
  have 10, end nodes 10. Value of an accepted request = pairs delivered in its window. The best possible admission
  and route policy is computed exactly (average-reward dynamic programme on the full state space). Simple rules:
  accept whenever it fits, with either route of A tried first, and the same with a reserve of 0, 5, 10 or 15 relay
  memories kept back from the three-hop classes (trunk reservation). Loads 0.5, 1, 2, 4, 8 times one request per
  second per class. Holding times are assumed exponential; the simulator's window is fixed, so this is a model.
GATE THRESHOLDS, fixed now (they restate gate 2 of the November plan with the figures given to the author today).
  A learner is justified for a problem only if BOTH hold on it:
   (Q) the best simple rule is at least 10% below the exact optimum (median over instances), and
   (T) the exact method takes longer than the decision deadline. Deadline: 1 s (the service window used throughout
       the thesis). I also report against 0.1 s (the memory coherence time used).
  If only (Q) holds the answer is "use the exact method". If neither holds the answer is "use the simple rule".
PREDICTIONS.
  G1  First come, first served on the shortest route is at least 15% below the optimum (median) wherever memory
      binds (node memories 10 or 20 with 10 or more customers). About 75% sure.
  G2  Greedy by value per memory is within 5% of the optimum (median) in every cell for O1. About 65% sure.
  G2b For O2 the worst-served-first rule is within 10% (median) in every cell. About 55% sure.
  G3  Exact solution takes under 1 s (median) up to 200 nodes; the relaxation under 1 s up to 1,000. About 75% sure.
  D1  In the dynamic problem the best simple rule is within 3% of the exact optimum at every load (about 70% sure),
      and accepting everything that fits loses more than 5% at loads 4 and 8 (about 60% sure).
  Overall prediction: the gate is NOT passed for the static problem at these sizes, and not passed for the tiny
  dynamic problem. If so, the follow-on has no case for a learner at the sizes the simulator can reach.

2026-12-22 21:59 IST STEP 3, CODE WRITTEN AND CHECKED; ONE ADDITION TO THE DESIGN BEFORE ANY RESULT.
Files: step3/alloc_model.py (model, integer programs, rules), step3/mdp_dynamic.py (exact dynamic programme),
step3/test_alloc_model.py, step3/headroom_static.py, step3/timing_scan.py, step3/dynamic_headroom.py.
Checks passed (python test_alloc_model.py, test rates only, no measurement used): both integer programs equal
exhaustive enumeration on 40 small instances; every rule output is feasible and never above the optimum; the
dynamic code reproduces the Erlang B blocking formula on three single-class cases, where accept-all is optimal.
Addition, made before running: the dynamic problem is also solved with every capacity doubled (more states), and
the static problem is also run with customer weights 1 to 3. The thresholds and predictions above apply unchanged.
Not yet run: headroom_static.py, timing_scan.py, dynamic_headroom.py. They need the step 2 rates.

2026-12-22 22:02 IST STEP 2, INTERIM (10 of 20 episodes in), AND A SUSPECTED MEASUREMENT ARTEFACT. PREDICTION WRITTEN BEFORE THE CHECK.
Interim, from sim_check/out_step2/*.json: 0-2-3-4 with 1, 2, 3 memories gave 17/18, 29/29, 45/42 pairs (seeds 42/43).
The one-hop route 2-3 with 5 memories gave 50 and 49; the two-hop route 0-2-3 gave 59 and 63 (fidelity 0.9900 and
0.9311 as predicted). The three-hop route gave 71 and 71 earlier. So FEWER pairs arrive on the shorter route.
This contradicts the second half of prediction S2 ("pairs rise as hops fall"). The fidelity half of S2 held.
Suspected cause, from the installed source (read today):
  - app/request_app.py get_memory: the application at the starting node counts the pair and resets ITS memory. The
    application at the destination resets the destination's memory. topology/node.py get_idle_memory (line 470)
    and get_other_reservation (line 489) do nothing when a node has no application.
  - My scripts, and the thesis script src/gfr_env_test.py (line 208, "app = InstrumentedRequestApp(src_node)"), put
    an application on the starting node only. resource_manager.update() sends nothing to the other end.
  - So after a pair is counted, the destination's memory still holds its half and waits for its expiry event
    (components/memory.py _schedule_expiration: coherence time x cutoff ratio, here 0.1 s).
  If this is right, one hop is capped at memories x window / coherence time = 5 x 1 / 0.1 = 50 pairs, which is what
  was measured (50, 49). Longer routes can exceed 50 because the destination's memory was entangled earlier in the
  build-up, so less of its 0.1 s remains when the pair is counted.
CHECK: route_capacity.py --responder-app puts an application on the destination as well. Runs h1r (2-3, 5 memories)
  and m5r (0-2-3-4, 5 memories), seeds 42 and 43, attenuation 3.0, outputs out_step2/.
  A1  With the destination application, the one-hop count rises to more than 100 (at least double). About 85% sure.
  A2  The three-hop count also rises, above 85 (at least 20% over 71). About 70% sure.
  A3  With it, one hop delivers more than three hops (the ordering S2 expected). About 80% sure.
  A4  Fidelity is unchanged (0.9900 and 0.8757).
  If A1 fails, the cap has another cause and I do not know it.
What this would touch, if confirmed: every ABSOLUTE delivery count from this set-up, in the follow-on and in the
thesis runs that used gfr_env_test.py, would be set by destination expiry and not by how fast pairs can be made.
I have not checked whether any thesis conclusion depends on it. Nothing in the thesis is changed by this entry.

2026-12-22 22:15 IST STEP 2 RESULTS (20 episodes, set-up as before, no destination application) AND THE ARTEFACT CHECK (4 episodes).
Source: sim_check/out_step2/*_seed42.json and *_seed43.json. Seeds 42 / 43. Attenuation 3.0, one-second window.
  Route 0-2-3-4, memories 1 / 2 / 3 / 8: pairs 17/18, 29/29, 45/42, 105/106 (5 memories, earlier: 71/71).
    Per memory: 17.5, 14.5, 14.5, 13.2 (5 memories: 14.2).
    S1 (each within 20% of 14.2): HELD at 2, 3 and 8 memories. FAILED at 1 memory (17.5 is 23% above).
  Hops, 5 memories: 1 hop 50/49 at fidelity 0.9900; 2 hops 59/63 at 0.9311; 4 hops approved, 0 pairs counted.
    S2 fidelity: HELD (0.9900, 0.9311). S2 four-hop route counts nothing: HELD (0 and 0, approved both times).
    S2 "pairs rise as hops fall": CONTRADICTED. Fewer pairs arrived on the shorter route. Cause below.
  Two customers, relays cut to 20 memories (exact fit): 67 and 66; 69 and 68. S3 HELD (solo 71, 70, 71, 67).
  Relays cut to 15: customer 1 approved, 71 and 71; customer 2 REJECTED, 0. S4 HELD.
  Split 7 and 3 memories, relays 20: 92 and 42; 91 and 44 (ratios 2.19, 2.07; totals 134, 135 against 133, 137).
    S5 HELD.
ARTEFACT CHECK, with an application on the destination node as well (--responder-app):
  1 hop, 5 memories: 553 and 566 pairs (was 50 and 49). 3 hops, 5 memories: 423 and 446 (was 71 and 71).
  Fidelity unchanged (0.9900; 0.8757). A1 HELD, A2 HELD, A3 HELD, A4 HELD.
WHAT THIS MEANS.
  1. Without an application on the destination, the destination's memory is not released after a pair is counted.
     It waits for its expiry (0.1 s here). The count is then set by memories x window / coherence time, not by how
     fast pairs can be made. One hop: 5 x 1 / 0.1 = 50, measured 50 and 49. With the application: about 11 times more.
  2. Every absolute pair count in simulator check 1 and in the 20 episodes above is this capped figure. The
     booking results (who is approved, who is rejected, the identical-request collision) do not depend on it. The
     two-customer comparisons were made cap against cap; they are repeated below without the cap.
  3. The thesis runner (src/gfr_env_test.py line 208) also puts an application on the starting node only. A
     bounded look at four stored files today (data/stage2_er20_9-11_k20_samples.csv, stage2_ws20_5-8_k20_samples.csv,
     stage2_er20_9-11_t2-1s_samples.csv, stage2_reward_cache_er20_9-11_multiseed_samples.csv): the largest count in
     any one-second episode is 7 pairs (means 0.6 to 2.7). The runner's default is 10 memories, so at a coherence
     time of 0.1 s the cap would be near 100 pairs, far above 7. On that reading the thesis episodes at 0.1 s were
     limited by how rarely pairs are made on those hard links, not by this cap. At a coherence time of 1.0 s the
     cap would be near the number of memories, and the largest count in that file is 7, so an effect there is NOT
     ruled out. I did not confirm the memory count those runs used and I re-ran nothing. Whether a pair arrives at
     all in the window (the delivery figures) is not touched by the cap, because the first pair is not held back.
     THIS IS A CHECK OWED TO THE AUTHOR, NOT A FINDING ABOUT THE THESIS.
  4. It is a property of how the scripts set SeQUeNCe up, not a SeQUeNCe defect: the library's RequestApp expects
     an application at both ends.

2026-12-22 22:15 IST STEP 2, SECOND BATCH: THE SAME MEASUREMENTS WITH A DESTINATION APPLICATION. PREDICTIONS BEFORE THE RUN.
Runs (seeds 42, 43; attenuation 3.0; 1 s; --responder-app): h2r 0-2-3 with 5 memories; m2r and m8r 0-2-3-4 with 2
and 8 memories; sc20r two customers with 5 each and relays at 20; sp73r the 7 and 3 split with relays at 20.
  B1  Two hops lands between three hops and one hop: between 435 and 560 pairs, fidelity 0.9311. About 80% sure.
  B2  Proportional to memories: pairs per memory at 2 and at 8 memories within 20% of the 5-memory figure (86.9).
      About 70% sure.
  B3  Two customers at exact fit: each within 10% of the solo mean (434.5). About 75% sure.
  B4  Split 7 and 3: ratio of pairs between 1.75 and 3.1; total within 15% of the sc20r total. About 70% sure.

2026-12-22 22:27 IST STEP 3, FIRST RESULTS SEEN; AN ADDITION DESIGNED AFTER SEEING THEM (so it is POST HOC and is labelled so).
What prompted it (out/analysis_step3.txt, first pass; timing still running): for the total-rate objective the
best simple rule is 0 to 9.9% (median by cell) below the optimum, just under the 10% line; the linear-program bound
is within 2.3% of the optimum in every cell; the exact integer program stopped at its 60 s limit on the first
1,000-node instance, with an answer already within 0.75% of the bound. For the fairness objective the
worst-served-first rule is up to 33% (median) below the optimum. So two questions were not covered by the design:
(1) how good is the cheap route "solve the relaxation, round down, fill greedily", and (2) how long does a
near-exact answer (within 1% of proven best) take, for both objectives, as the network grows.
Added: alloc_model.rule_lp_round (total) and rule_lp_round_maxmin (fairness); solve_total and solve_maxmin accept a
relative gap (scipy milp option mip_rel_gap, default 0.0001, read from its docstring today);
headroom_static.py and timing_scan.py record the new columns. Everything is re-run with the same seeds.
Note on "exact": the integer programs stop at HiGHS's default relative gap of 0.01%. On the 40 small test
instances they equalled exhaustive enumeration.
Predictions for the addition (thresholds Q and T unchanged):
  L1  Relaxation-and-round is within 3% of the optimum (median) in every cell, total objective. About 70% sure.
  L2  Relaxation-and-round for fairness is within 10% (median) in every cell. About 50% sure.
  L3  The integer program with a 1% gap finishes in under 1 s (median) at 1,000 nodes, total objective. About 65%.
  L4  The fairness programme with a 1% gap finishes in under 1 s (median) up to 200 nodes. About 60% sure.

2026-12-22 22:33 IST STEP 3, ONE MORE TIMING RUN DESIGNED AFTER SEEING THE FIRST (POST HOC). PREDICTION BEFORE IT RUNS.
Reason: in the timing scan the number of customers equals the number of nodes, so a 1,000-node network has only
about 1,400 candidate routes. Teal's crossover came with far more demands than that. timing_scan_dense.py uses five
customers per node (5,000 at 1,000 nodes), the relaxation, relaxation-and-round, greedy, and the integer program at
a 1% gap with a 60 s limit. The fully proven optimum is not computed here, so gaps are against the relaxation's
bound, which is above the optimum; the true gaps are smaller than those reported.
  L5  Relaxation-and-round is within 2% of the bound (median) at every size, and takes under 0.1 s (median) at
      1,000 nodes. About 70% sure.

2026-12-22 22:34 IST STEP 3 RESULTS (no simulation, no learning). Files: step3/out/headroom_static.csv (3,600 instances),
timing_scan_x1.csv, timing_scan_dense_x5.csv, dynamic_headroom.csv; tables in out/analysis_step3.txt; first-pass
copies kept as *_firstpass.*. Rates used: step3/rates_from_step2.json (111.9, 96.1, 86.9 pairs per memory per second
at 1, 2, 3 hops; destination application on; 5 memories; seeds 42, 43).
Timing was taken while six simulator processes were running on the same 18-core machine; treat times as upper-ish.
STATIC PROBLEM, TOTAL RATE (36 cells x 100 instances; gap = 1 - rule / optimum; median by cell).
  First come, first served on the shortest route (what the simulator does): 0% where memory is ample (50 per
    node, 5 or 10 customers), 17% to 37% where memory binds (10 or 20 per node with 10 or 20 customers).
    G1 (at least 15% where memory binds): HELD in all 16 such cells.
  First come, first served with fall-back: 0% to 37%.
  Greedy by value per memory: 0% to 9.9%. G2 (within 5% in every cell): CONTRADICTED. It is 6 to 10% below the
    optimum in 15 of 36 cells.
  Best of the two no-solver rules, per instance: 0% to 9.93%. No cell reaches the 10% line; four are above 8.8%.
  POST HOC rule, relaxation-and-round (a linear program of about 2 ms, round down, fill greedily): 0% to 1.3%
    median; worst single instance 7.2%. L1 (within 3% in every cell): HELD.
  Linear-program bound above the optimum: 0% to 2.2% (median).
STATIC PROBLEM, FAIRNESS (largest minimum share).
  Worst-served-first rule: median gap 0% in 24 cells, 9.6% to 33% in 12 cells; mean gap up to 45%.
    G2b (within 10% in every cell): CONTRADICTED.
  POST HOC relaxation-and-round for fairness: median gap 0% in every cell, mean gap 0 to 4.4%. L2: HELD.
TIMING, customers = nodes (5 instances per size; median / max seconds).
  Nodes 20, 50, 100, 200, 500, 1,000. Proven optimum (0.01% gap): 0.013, 0.011, 0.013, 0.36, 1.4, 49 (one of five
    not proven inside 60 s at 1,000 nodes; one instance took 10 s at 200 nodes).
  Within 1% of proven best: 0.013, 0.010, 0.010, 0.15, 0.06, 0.54. Relaxation-and-round: 0.002 to 0.014, at 0.5 to
    1.1% below the optimum. Greedy: under 0.002, at 8 to 10% below.
  G3 (proven optimum under 1 s to 200 nodes; relaxation under 1 s to 1,000): HELD on the medians.
  L3 (1% gap under 1 s at 1,000 nodes): HELD (0.54, max 0.63).
  L4 (fairness, 1% gap, under 1 s to 200 nodes): HELD (0.06). Note: from 200 nodes most fairness instances have
    an optimum of zero (some customer cannot be served at all), so the fairness timing there says little.
TIMING, five customers per node (POST HOC; gaps against the relaxation bound, so true gaps are smaller).
  5,000 customers on 1,000 nodes, 6,921 routes: relaxation-and-round 0.12 s (median) at 1.5% below the bound;
    listing the routes 0.28 s; integer program at 1% gap 1.4 s; greedy 9.4% below the bound.
  L5: the 2% part HELD (0.5 to 1.6% at every size). The "under 0.1 s at 1,000 nodes" part FAILED (0.12 s).
DYNAMIC PROBLEM (8 routers, three customer classes, exact dynamic programme, 27 and 159 states).
  Best simple rule (keep back a fixed number of relay memories from the three-hop classes; try the route that
    avoids the shared relays first): within 0.00% to 0.26% of the exact optimum at every load and both sizes.
  Accepting everything that fits: 0% at loads 0.5 and 1; 4% at load 2; 13% and 17% at loads 4 and 8. With doubled
    capacity: 0%, 0%, 0.02%, 5% and 17%.
  D1: HELD on both parts. The reserve that is best changes with load (0, 5 or 15), so it must be looked up.
  Caveat: 159 states is tiny. This shows the rule is near-optimal here, not that it is so on a large network.
GATE.
  (Q) best simple rule at least 10% below the optimum: NOT MET. Best no-solver rule 0 to 9.9%; with the
      relaxation-and-round rule 0 to 1.3% (total) and 0% median (fairness). Dynamic: 0 to 0.26%.
  (T) exact method slower than the 1 s deadline: MET ONLY for the fully proven optimum from about 500 nodes
      (1.4 s) and clearly at 1,000 (49 s). NOT MET for an answer within 1% of proven best (0.54 s at 1,000 nodes),
      nor for relaxation-and-round (0.014 s; 0.12 s with 5,000 customers). Against the stricter 0.1 s figure:
      relaxation-and-round meets it except at 5,000 customers (0.12 s, plus 0.28 s to list routes, which can be
      done once and stored because the network does not change).
  VERDICT: THE GATE IS NOT PASSED. On the static multi-customer problem, at every size tested up to 1,000 nodes
  and 5,000 customers, a linear program with rounding is within about 1.5% of the best possible in about a tenth
  of a second. The overall prediction held. Two of my sub-predictions were wrong (G2, G2b): the plain greedy rules
  are worse than I expected, and it is the linear program, not a rule of thumb, that closes the gap.
  What this does NOT cover: uncertain outcomes inside the model (every route here delivers its mean rate);
  storage decay; state that changes during the window on a network too large to enumerate; more than 1,000 nodes.
GATE CONDITION (d), the reward that is not a sum over links. Read from src/gfr_gflownet.py log_reward and
  src/surrogate.py surrogate_metrics: log R = alpha x c_kgr x P + beta x f(h) - gamma x (c_lat / P + c_hop x h), P
  the product of link successes, h the hop count, and a fidelity floor that depends on h only. For a fixed h it
  rises with P. So for each hop count only the route with the largest P matters, and the floor allows at most 3
  hops. step3/check_reward_structure.py: a recursion that keeps the largest P per end node equals full enumeration
  on 300 of 300 random 20-node cases (arbitrary positive parameters). Condition (d) opens no room here.

2026-12-22 22:41 IST STEP 2, SECOND BATCH RESULTS (destination application on; 10 episodes; sim_check/out_step2/*r_seed4[23].json).
Step 2 in all: 34 one-second episodes, 4.68 CPU-hours (sum of cpu_s in the result files).
  Hops, 5 memories (seeds 42 / 43): 1 hop 553/566 at fidelity 0.9900; 2 hops 474/487 at 0.9311; 3 hops 423/446
    at 0.8757. B1 (two hops between 435 and 560, fidelity 0.9311): HELD.
  Route 0-2-3-4 with 2 / 5 / 8 memories: 144/143, 423/446, 715/728. Per memory 71.8, 86.9, 90.2.
    B2 (2 and 8 memories within 20% of 86.9): HELD (17% below at 2 memories; 4% above at 8). Delivery per memory
    is NOT constant: it rises with the number of memories and levels off.
  Two customers, 5 memories each, relays cut to 20 (exact fit): 407 and 414; 418 and 423. Against the solo mean of
    434.5 these are 6%, 5%, 4% and 3% lower. B3 (each within 10% of solo): HELD.
  Split 7 and 3: 604 and 236; 616 and 230. Ratios 2.56 and 2.68; totals 840 and 846 against 821 and 841 for the
    even split. B4: HELD.
  FORMULA AGAINST SIMULATOR (gate condition b), on these two shared cases. The planning model of step 3 says
    86.9 pairs per memory: 434.5 each for the even split, 608.3 and 260.7 for the 7 and 3 split, 869 in total.
    Measured totals are 3% to 6% below the model (821, 841, 840, 846). The 3-memory customer is 9.5% and 11.8%
    below its model figure; the 7-memory customer is within 1.3%. So the model is right about fidelity exactly
    (0.9900, 0.9311, 0.8757, and no counted pair at 4 hops), right about totals to within about 5%, and too
    generous to small requests (up to 17% at 2 memories).
  Does the even split or the 7 and 3 split deliver more in total? 831 against 843 on average, a difference of
    1.4%. With two seeds, whose totals differ by 2.4% within one setting, this is NOT distinguishable.
  Not measured with the destination application: the rejected-customer case (a booking result, which does not
    depend on it), the 4-hop route, more than two customers, storage decay, attenuation other than 3.0.

2026-12-22 22:42 IST STEPS 4 TO 7 WRITTEN; NOTES AND INDEX WRITTEN. No run in this entry.
  Step 4 (choose a problem): notes/Step4_Problem_Choice_2026-12-22.md. Recommendation: no learner now. Two
    candidates left open (chance inside the window; a changing network too large to solve exactly), each with a
    classical test that comes first. Forecast, mine: about 70% that neither gate passes. The choice is the
    author's. The second candidate's test was NOT run today: with 5-memory requests and 20 memories per relay the
    average-rate bound is loose for reasons of chance, so the test could only close the question, not open it.
  Step 5 (conditional hypotheses, comparators) and step 6 (habits): protocol/FollowOn_PreSpecification_v1_2026-12-22.md
    SHA-256 bb1149fe1b34e0bae0e133d0cd749c4da707a4e72b1d003fb839f90fd8d29621
    Seeds: protocol/seeds.json (held-out seeds named, not generated, not run). Environment:
    protocol/requirements_lock_2026-12-22.txt. Checksums: protocol/MANIFEST_sha256_2026-12-22.txt (this log is not
    in the manifest because it is appended to). Sample size: planning values from step 3 give at most 12 abstract
    instances for a 10% difference at 90% power; the simulator episode count is NOT fixed (two seeds per setting
    are too few to estimate the spread).
    Not done under step 6: version control (the folder is outside the repository's tracked list; no commit
    without the author's word) and an independent check (one AI assistant wrote and checked everything).
  Step 7 (business): notes/Step7_Business_Strand_2026-12-22.md; business/break_even.py and break_even_table.csv.
    No price is assumed. With relax and round as the classical method the median headroom is 0% to 1.0%, so a
    perfect learner breaks even only if its extra yearly cost is below that share of the service's revenue.
    Draft panel questions are marked not to be used before the chair and the ethics board clear them.
  Notes for the author: notes/FollowOn_Questions_and_Answers_2026-12-22.md (the questions asked, the 40% and 90%
    figures, the practical numbers); notes/Step1_Literature_in_Plain_Words_2026-12-22.md (the twelve papers in
    plain words, how they change the approach, where room is); step notes 2, 3, 4, 7; FOLLOWON_INDEX.md.
  Tests re-run at the end: step3/test_alloc_model.py passes.
  PREDICTION TALLY FOR TODAY'S STEPS 2 AND 3 (24 predictions, 25 outcomes): held 20 (S2 fidelity and floor, S3, S4, S5, A1 to
    A4, B1 to B4, G1, G3, D1, overall gate, L1 to L4); part held 2 (S1: failed at 1 memory; L5: quality held,
    time missed by 0.02 s); contradicted 3 (S2 ordering of hops, which exposed the destination fault; G2; G2b).
    (S2 is counted twice because its two halves went different ways.)

2026-12-24 11:31 IST CRITICAL REVIEW ASKED BY THE AUTHOR ("analyse all these files, notes kept critically and suggest where do we
have scope still ... we started with unrealistic threshold values ... how else can we shape this thesis now?").
No simulation. Two re-analyses of STORED thesis data are planned, with what I expect written first.
  N1  Noise floor. Per-episode pair counts in data/stage2_*_samples.csv are mostly 0, 1 or 2. I expect the
      spread of one episode to be larger than its mean (coefficient of variation above 1), so that detecting a
      10% difference in mean key rate between two methods at 90% power would need more than 1,000 episodes per
      arm, and a 40% difference more than 100. About 75% sure.
  N2  Destination-application cap. I expect the stored result paths or run settings to show the memory count the
      thesis runs used, and that at a coherence time of 0.1 s the cap is far above the counts seen. I do not have
      a firm expectation for the 1.0 s file.
  N3  (2026-12-24 11:34 IST, written before computing) Ceiling of the availability threshold. From the stored thesis episodes
      (data/grid), I expect that at the 1-s window and coherence time 0.1 s the BEST single route of each node
      pair delivers at least one pair in fewer than 90% of episodes, so that no choice among routes could have
      met a 90% threshold there; and that at the 3-s window the best route exceeds 90%. About 60% sure of the
      first part, 85% of the second.

2026-12-24 11:41 IST RESULTS OF THE CRITICAL REVIEW (no simulation; stored thesis episodes in data/grid, 5,116 files, one script).
  N1  MOSTLY CONTRADICTED. CV of pairs per episode at the median route: 0.95 (ws 5-8 t2 0.1), 0.73 (er 9-11 t2 1),
      0.48 and 0.34 (3-s windows); never above 1. Episodes per arm for 10%: 921-1,889 / 234-1,116 / 270-493 /
      206-239; for 40%: 58-119 / 15-70 / 17-31 / 13-15. "More than 1,000 for 10%" held at the median route in two
      conditions of four; "more than 100 for 40%" in one.
  N2  HELD. memo_size 10 in all 13 conditions. t2 0.1: cap about 100 (300 at 3 s), max count 8 (16). t2 1.0: cap
      about 10, max 7, 6% of episodes at 5 or more.
  N3  PART HELD. Best route at 1 s, t2 0.1: 0.80, 0.75, 1.00, 0.92, 0.90 (below 0.90 in two of five). At 3 s:
      10/10 and 100/100.
  Outside reading (AI, read levels in the note): Inesta et al. 2023 (optimal policy against swap-asap: under 1% on
      3-4 nodes, 5.25% max on 5 nodes with deterministic swaps, 13.2% with probabilistic swaps); Prielinger et al.
      2025 (memory placement in SeQUeNCe: 37.5 requests against under 25 for an even split; within 0.2 of
      exhaustive); Zhu et al. 2026 (78.6% fidelity over 14.5 km); Jain et al. 2022 searched, no "40%" or "71%".
  CONSEQUENCES FOR THE FOLLOW-ON. (1) The gate numbers of pre-specification v1 (10%, 1 s) were unsourced; a v2
      should derive them from ceiling, noise floor and relevance. v1 is not edited. (2) Candidate A of step 4
      (chance inside the window) is downgraded: published ceiling about 1-5% for the chain lengths this simulator
      can use. (3) A new candidate is recorded: placing a memory budget, evaluated on the simulator, where each
      evaluation costs about half a CPU-hour; published baseline exists (Prielinger et al.); gate first.
  FORECAST (follow-on log only): chance that the memory-placement candidate yields a positive result for a
      GFlowNet over the published regression-guided search: below one in three. Basis: that search is already
      within 0.5% of exhaustive on nine nodes; room, if any, is in larger cases, which nobody has measured.
  Prediction tally to date: 27 predictions; of today's three, one held, one part held, one mostly contradicted.
  Note written: notes/Critical_Review_and_Remaining_Scope_2026-12-24.md. Not in the manifest of 22 December.

2026-12-24 12:00 IST VALIDATION OF AN OUTSIDE ASSESSMENT pasted by the author ("Follow-on folder: research assessment and
remaining scope"). One calculation, expectation written first.
  N4  The assessment says gate condition (d) shows only that a classical recursion finds the BEST route per hop
      count, not that the full reward-proportional DISTRIBUTION over routes can be had classically. That is
      correct as logic. My expectation: because the fidelity floor allows at most 3 hops, the number of routes
      per customer stays small enough to list (median under 100, largest under 5,000, on 1,000-node random and
      small-world graphs of mean degree 6), so the exact distribution is obtained by listing every route and
      normalising, in well under a second per customer. About 85% sure.
  N4  (2026-12-24 12:01 IST) HELD. Routes of at most 3 hops per pair, 900 pairs each: ER 1,000 nodes degree 6: median 1, max 4;
      WS 1,000 nodes k=6: median 2, max 15; ER 1,000 nodes degree 20: median 8, max 23; ER 20 nodes degree 8:
      median 18, max 47. Listing takes 0.1 to 2.8 ms per pair. So under the 3-hop ceiling the exact
      reward-proportional distribution is available by listing and normalising. This does NOT cover a relaxed
      ceiling (the thesis used up to 6 hops at swap quality 0.98, 140 routes on the dense network; still listable)
      or distributions over JOINT PLANS of several customers, whose count multiplies.
  CHECKED AT SOURCE: SeQUeNCe changelog (github, master): v1.3.1 (2026-10-17) "Include identity in reservation
      equality (#475)"; v1.3.0 (2026-10-10) "Fix request_app to handle purified pairs (#459)", "Separate a memory's
      qstate key from its joint state on reset (#461)"; PyPI history agrees on the dates. Installed here: 1.0.0.
      Nothing in the changelog mentions the destination application; whether 1.3.1 changes that behaviour is NOT
      known without reading its source. Mishra and Cheong, Phys. Rev. A 114 (4), 2026, doi 10.1103/y3cj-jv95
      (abstract read on arXiv 2603.25563). Chakraborty et al., IEEE Trans. Quantum Eng. 1, 2020,
      doi 10.1109/tqe.2020.3028172 (record). Kelly, Loss networks, Ann. Appl. Probab. 1(3) 319-378, 1991 (record).
  CORRECTIONS TO MY OWN RECORD. (1) Step 2 treated the same-pair collision as a property of the simulator and
      worked around it; an upstream fix exists and I had not looked. (2) Gate condition (d) established the
      optimum only; the distribution is covered by N4, not by the recursion. (3) The downgrade of candidate A in
      the note of 24 December rests on a single-chain result (Inesta et al.); it bounds the swap-and-discard
      policy along one route, not the choice among competing customers. For that choice the only figure on file
      is Ni and Ho's 3 to 5 points over an integer program that was given no success probabilities.
  FORECAST (this log only): a probability-aware classical plan will close most of those 3 to 5 points; chance that
      the stochastic finite-window test leaves room above my old 10% line: about 15%.
  Note written: notes/Validation_of_Outside_Assessment_2026-12-24.md.

2026-12-24 12:35 IST THE AUTHOR ASKED TO START THE SEQUENCE OF THE OUTSIDE ASSESSMENT, ONE STEP AFTER THE OTHER.
STEP 0 DONE. The folder is now a local git repository of its own (no remote; the thesis repository is untouched):
  first commit 21fcff0. New checksum list protocol/MANIFEST_sha256_2026-12-24.txt (264 files; the list of 22 December
  is kept; against it only FOLLOWON_INDEX.md differs, edited today). Not done: an independent human check.
STEP 1, REGRESSION MATRIX. Same 8-router network, attenuation 3.0, one-second window, 5 memories per request,
  applications on BOTH ends unless stated, seeds 42 and 43. First on the installed sequence 1.0.0 (below); the same
  jobs on 1.3.1 only after the author agrees to the download.
  Case A  2-3:5, repeat of h1r                      expect exactly 553 and 566 again (same seeds). 95%.
  Case B  2-3:5, application on the start only      on file: 50 and 49 (not re-run on 1.0.0).
  Case C  0-2-3-4:5 and 0-6-7-4:5, IDENTICAL        expect the second route to deliver 0 and the first about what
                                                     one route delivers alone (423, 446 on file). 80%.
  Case D  the same, second ends 1,000 ps earlier    expect both to deliver 380 to 460 each. 75%.
  Case E  0-2-3-4:5 and 1-2-3-5:5, relays 20        on file: 407/414 and 418/423 (not re-run on 1.0.0).
  Case F  the same, relays 15                       expect the second rejected, the first 400 to 460. 90%.
  Case G  0-6-7-4:5 and 1-2-3-5:5 (no shared node)  expect both 380 to 460. 85%.
  Case H  0-2-3:5 with target fidelity 0.95         read from the installed source: link pairs (0.99) pass, the
          (purification must act: 0.9311 < 0.95)    swapped pair (0.9311) is below target, the end nodes purify two
                                                     such pairs; my arithmetic gives 0.9508 after one round. The 1.3.0
                                                     changelog says request_app was fixed "to handle purified pairs",
                                                     so on 1.0.0 I expect fewer than 10 counted pairs. 70%.
  Case J  6-0-2-3-4:5 (4 hops, 0.8236 < 0.85)       expect approved and 0 counted. 95%.
  For 1.3.1 (written now, before any install): A-B, D-G, J unchanged within 5%; C changes (both routes deliver);
  H changes (pairs are counted). 65% for each of the two changes; I do not know whether the scripts run unported.

2026-12-24 12:41 IST STEP 1, DOWNLOAD. The author agreed to two files from pypi.org: sequence-1.3.1-py3-none-any.whl (246,854 bytes,
  sha256 b4e05c4e...59b959) and lazy_loader-0.6-py3-none-any.whl (8,791 bytes, sha256 77253be3...ed056). Both
  checksums matched the PyPI listing. Unpacked into followon/env_sequence_1_3_1/site and used by putting that
  folder first on PYTHONPATH; the thesis environment still holds 1.0.0 and was not changed.
  READ FROM THE 1.3.1 SOURCE: Reservation.__eq__ and __hash__ now include identity (network_management/
  reservation.py lines 90-107). RequestApp.get_memory now accepts state ENTANGLED or PURIFIED (1.0.0 line 133
  returns unless ENTANGLED). QuantumRouter.get_idle_memory still does nothing without an app (topology/node.py
  line 477), so THE DESTINATION APPLICATION IS STILL REQUIRED on 1.3.1. Smoke test, case B seed 42 on 1.3.1:
  50 pairs, the same capped count as 1.0.0; the scripts ran without porting.
  Both regression matrices (18 episodes each) launched in the background; the first launch through a shell
  wrapper failed at once (xargs "command line cannot be assembled, too long") and produced nothing; replaced by
  sim_check/run_regression.py.
STEP 2 PRE-SPECIFICATION written before any confirmation instance or replay episode exists:
  protocol/Step2_Confirmation_PreSpecification_2026-12-24.md  sha256 95a9f09566c7d20c3da5ffc12e80253342694232dd8b11556f33d1a9a1a48cc0
  Part A: 3,600 new instances, base 20261231, criteria K1-K6. Part B: four hand-built instances replayed in the
  simulator, seeds 44 and 45, expectations RP1-RP5. My expectation for part A: all six criteria hold, 85%.

2026-12-24 12:44 IST STEP 2, PART A: RESULT. step3/confirm_static.py, 3,600 new instances (base 20261231), step3/out/confirm_static.csv.
  K1 HELD  relax and round feasible on 3,600 of 3,600.
  K2 HELD  largest median gap over the 36 settings 1.34% (limit 2.0%; development 1.30%).
  K3 HELD  worst single instance 9.15% (limit 12%; development 7.2%). Mean gap over all instances 0.44%.
  K4 HELD  first come, first served: median gap 16.1% to 39.9% in the 20 settings that qualified (limit: at least 12%).
  K5 HELD  plain greedy: largest median gap 11.24% (limit 12%; development 9.93%). Close to the limit.
  K6 HELD  every optimum proven; slowest 0.73 s.
  The planning-model result is CONFIRMED on unseen instances. My expectation (all six hold) held.
  Read-out for the notes: in settings with equal weights the optimum is 19.8% to 50.0% above first come, first
  served where memory is scarce (development: 20 to 49%); with unequal weights up to 66%.
STEP 2, PART B launched: sim_check/replay_plans.py built 23 distinct plans over I1-I4 (sim_check/out_replay/plans.json);
  46 episodes on seeds 44 and 45, sequence 1.0.0, running in the background with the two regression matrices.

2026-12-24 12:44 IST STEP 3 OF THE SEQUENCE: SMALL STOCHASTIC, FINITE-WINDOW CLASSICAL TEST. Design and expectations BEFORE any code runs.
  Question: when pair generation is a matter of chance and a request succeeds only if it gets its pairs inside the
  window, how much can ANY state-aware controller (learned or not) gain over strong classical methods?
  Model (planning model only, no simulator): a window of T = 5 slots. K = 3 or 4 customers on an 8-node graph
  (small-world or random, mean degree 4), every node with R memories; a request with m memories books m at the
  ends and 2m at relays, as before. In each slot a request with m memories on a route of h hops gets
  Binomial(m, p_h) pairs. A request succeeds when it has collected its need (1 or 2 pairs) by the end of the
  window. Each customer uses one of its two shortest routes (at most 3 hops) and 0 to 5 memories per slot.
  Objective: expected number of successful requests. Everything is computed EXACTLY (no sampling).
  Settings: chance level hard / medium / easy (a 5-memory, 3-hop request expects 0.5 / 2 / 8 pairs in the window:
  p_3 = 0.02 / 0.08 / 0.32); hop ratio flat (1.288 : 1.106 : 1, from step 2) or steep (4 : 2 : 1, capped at 0.95);
  R = 6 or 10; need 1 or 2. 24 settings x 30 instances, base seed 20261225.
  Methods:
   P0  first come, first served, 5 memories, shortest route, all or nothing, held for the window (mean over orders)
   P1  chance-blind plan: maximise expected PAIRS (the mean-rate objective of step 3), held for the window
   P2  probability-aware static plan: maximise expected SUCCESSES, held for the window (exact by enumeration)
   P3  rolling re-plan: at every slot solve P2 for the requests still open and the slots left (classical, no learning)
   P4  random multipath in the spirit of Mishra and Cheong (abstract read only): each request picks a route with
       probability proportional to exp(-beta x hops), then first come, first served; best beta of 0, 0.5, 1, 2, 4
   OPT exact dynamic programme over (slot, open needs): the best any controller could do in this model
  GATE, fixed now. "Room for a learner" = in at least one setting the median of (OPT - best of P0..P4) / OPT is 5%
  or more. Basis of the 5%: a 5-point difference in success rate needs about 900 requests per arm to show in a
  simulator (two-sample proportions, 90% power, rates near 0.9); smaller differences cost more than this study
  can pay. It is a detectability figure, not a figure from practice.
  Expectations:
   S1  P1 (chance-blind) is at least 10% below OPT at the median in the hard, steep settings. 70%.
   S2  P2 (static, probability-aware) is within 5% of OPT at the median in all 8 hard settings, and more than 10%
       below in at least one easy setting with R = 6. 65%.
   S3  P3 (rolling re-plan) is within 1% of OPT at the median in every setting; worst instance within 5%. 70%.
   S4  The gate is NOT passed. 85%.
   S5  P4 is not above P2 at the median in any setting. 85%.
  Checks built into the script: OPT at least every method on every instance; T = 1 gives OPT = P2; a Monte Carlo
  replay of the OPT policy agrees with its computed value.
  Limits known beforehand: slots and binomial draws are a simplification; in SeQUeNCe a booking is fixed for its
  window, so P3 and OPT are not available there without changing the booking protocol; P2 is.

2026-12-24 12:46 IST STEP 3 (stochastic), before the run. step3_stochastic/stoch_model.py written; test_stoch_model.py passed on 24
  instances (optimum at least every method; the optimal policy re-evaluated returns the optimum; a held plan
  evaluated as a policy equals its closed form; a one-slot window gives optimum = best static plan; ample memory
  gives optimum = best static plan) and a Monte Carlo replay agreed (optimal policy computed 3.6994, replayed
  3.6992; rolling computed 3.6989, replayed 3.7006; 200,000 runs each).
  Two points the design left open, settled now and before any result: (1) in each setting instances 0-14 have 3
  customers and 15-29 have 4; even-numbered instances are small-world, odd are random; (2) "best of P0..P4" in
  the gate is taken per instance.

2026-12-24 12:49 IST STEP 3 (stochastic): RESULT. step3_stochastic/run_stoch.py, 720 instances, out/stoch_headroom.csv. Exact values, no sampling.
  Gap = (best possible - method) / best possible, median within a setting.
  GATE: NOT PASSED. Largest setting-median gap between the best possible controller and the best classical method
  is 0.10% (limit 5%); largest single instance 4.47%.
  What produces that: the ROLLING RE-PLAN (P3) is within 0.10% at the median in every setting; 1.7% of instances
  are more than 1% off.
  Without re-planning (plans held for the whole window) the best static method is up to 8.70% below the best
  possible at the median (medium chance level, flat ratio, 6 memories, need 1) and up to 23.15% on one instance;
  26.9% of instances are more than 5% off. So reacting to what has already been delivered IS worth something in
  this model, and a simple classical re-planner takes nearly all of it.
  Chance-blind plan (P1, the mean-rate objective of the earlier step 3): median gap up to 26.44% (medium, steep,
  6 memories, need 1). Probability-aware static plan (P2): up to 8.70%.
  Expectations:
   S1 CONTRADICTED. Chance-blind at least 10% off in the hard, steep settings: medians 11.5%, 7.3%, 0.0%, 0.6%
      (one of four). The large chance-blind gaps are at the MEDIUM level, not the hard one.
   S2 CONTRADICTED on both parts. Static within 5% in all hard settings: two are at 5.90% and 5.52%. More than
      10% in an easy 6-memory setting: the largest is 2.74%.
   S3 HELD. Rolling within 1% at the median everywhere (0.10%), worst instance 4.47% (limit 5%).
   S4 HELD. Gate not passed.
   S5 HELD. Random multipath is not above the static plan in any setting or instance.
  LIMITS. (1) First come, first served looks very poor here (up to 66.6%) for a reason of the design: a 5-memory
  request needs 10 memories at a relay, so with 6 memories per node it can only ever use one-hop routes. That
  figure must not be set beside the 17 to 37% of the earlier step 3. (2) 8 nodes, 3 or 4 customers, 5 slots,
  binomial draws: a small model, solved exactly; nothing here says what happens at 20 nodes or 20 customers,
  where the exact optimum is out of reach. (3) Planning model only; the simulator fixes a booking for its window,
  so the rolling re-plan cannot be run there without changing the booking protocol. (4) The 5% gate is a
  detectability figure of mine, not a figure from practice.

2026-12-24 12:51 IST STEP 4 OF THE SEQUENCE: THE CHANGING-NETWORK (ADMISSION) PROBLEM ON LARGER NETWORKS, WITH A TIGHTER UPPER BOUND.
  Design and expectations BEFORE any code runs. Planning model only, no learning.
  Why: on 22 December the exact optimum was only available for the 8-router network (27 or 159 states); the outside
  assessment asked for larger topologies and a bound tighter than the mean-rate one.
  Model (as step3/mdp_dynamic.py): requests of K classes arrive at random (Poisson, rate lambda per class); an
  accepted request holds 5 memories at its ends and 10 at each relay for a random time (exponential, mean 1 s) and
  earns the pairs its route delivers (559.5 / 480.5 / 434.5 for 1 / 2 / 3 hops). On arrival the controller picks a
  route or rejects. Objective: value per second in the long run.
  UPPER BOUNDS on what ANY controller can earn:
   U1  mean-rate (fluid) linear programme, the standard bound in network revenue management
       (Gallego and van Ryzin 1997, Operations Research 45(1) 24-41; record checked at Crossref, paper not read).
   U2  node-by-node decomposition: split each route's value over its nodes, let every node decide alone, solve
       each node exactly, add up; minimise over the split by a subgradient method. Any split gives a valid bound.
       (Lagrangian relaxation of the dynamic programme: Adelman 2007, Operations Research 55(4) 647-661;
       Topaloglu 2009, Operations Research 57(3) 637-649. Records checked at Crossref; the papers were NOT read,
       the method is written from my memory of it, and the validity argument is my own: any real policy is one
       where all nodes take the same decision, so it is allowed in the relaxed problem and earns the same there.)
  CLASSICAL POLICIES (lower bounds), value estimated by simulating the chain (batch means, 20 batches):
   A0  first come, first served on the shortest route only
   A1  first come, first served, next route if the first does not fit
   R   reserve rule: a request of 2 or more hops is taken only if every relay on its route keeps r units free
       afterwards; r in 5, 10, 15, 20 chosen on one random seed and scored on another
       (trunk reservation; Key 1990, Probab. Eng. Inf. Sci. 4(2) 203-242, record checked, paper not read)
   B   fixed bid prices from the linear programme's duals (Talluri and van Ryzin 1998, Management Science 44(11)
       1577-1593, record checked, paper not read)
   D   state-dependent bid prices from the node problems of U2
  Checks before any reading: on the ten 8-router cases of 22 December, U2 and U1 must not be below the exact
  optimum, and the simulator's value for a reserve rule must agree with the exact evaluation.
  Networks: 20 nodes, small-world and random, 10 or 20 classes with up to 3 routes each (at most 3 hops),
  20 or 40 memories per node, lambda = 0.5, 1, 2, 4. 16 settings x 10 instances, base seed 20261226.
  GATE, fixed now: with gap = (U2 - best classical policy) / U2 at the median of a setting,
   - under 5% in every setting  -> NO ROOM for a learner in this problem at this size (a firm reading);
   - 5% or more in some setting -> NOT SETTLED (the bound may be loose or there may be room; the test cannot tell).
  The test can therefore close the question but cannot open it. 5% is the same detectability figure as before.
  Expectations:
   D1  On the ten 8-router cases U2 is within 3% of the exact optimum (60%); U1 is more than 10% above it in at
       least five (70%).
   D2  On the 20-node networks the gap is under 5% at lambda = 0.5 in every such setting, and 5% or more in at
       least one heavier setting (60%).
   D3  Policy D is the best classical policy, or within 1% of it, at the median in every setting (60%).
   D4  The tuned reserve rule beats A1 by 5% or more at the median at lambda = 4 (75%).
   D5  Gate reading: NOT SETTLED (55%).

2026-12-24 12:55 IST STEP 4, CHECKS on the ten 8-router cases (step4_dynamic/check_8router.py, out/check_8router.csv):
  Neither bound is below the exact optimum in any case. Decomposition bound (U2): 0.00% to 2.71% above the exact
  optimum. Mean-rate bound (U1): 0.44% to 46.68% above; more than 10% above in 8 of 10.
  D1 HELD on both parts (U2 within 3% in all ten; U1 more than 10% above in at least five).
  Policy D simulated: between 0.23% above and 0.45% below the exact optimum (within simulation noise of it).
  Simulator against the exact value of accept-all: nine of ten within 1.6 standard errors, one at -2.77. Followed
  up on eight more seeds in three cases: relative difference -0.19%, -0.11%, +0.03% (z of the mean -1.98, -2.02,
  +0.24). So the simulator agrees to about 0.2%; a small downward bias at the larger capacity is possible and
  not explained. It is far below the 5% gate and, if real, makes policies look slightly worse, never better.

2026-12-24 12:56 IST STEP 5 OF THE SEQUENCE: THE GATE FOR BUILDING A GFLOWNET, written while the step 4 run is still going and
  before its result has been read.
  A learner is built only if ALL of these hold:
   (1) ROOM IS PROVEN. In some setting the best classical method is 5% or more, at the median, below a PROVEN
       optimum (an exact solution), not below an upper bound. A gap to an upper bound alone does not pass,
       because the bound may be loose; what it triggers is a tighter bound or an exact solution at a middle size.
   (2) THE ROOM IS NOT TAKEN BY A SIMPLE CLASSICAL METHOD of the same kind of information (for example a
       re-planner that looks at the current state).
   (3) THE GAIN CAN BE SHOWN in the simulator with the computing time there is: 5 points of success rate needs
       about 900 requests per arm.
   (4) THE SETTING IS ONE A PROVIDER COULD FACE (memory scarce, several customers at once).
  Where this stands before the step 4 result: the static problem failed (1) on 22 December and again today on
  3,600 new instances (relax and round within 1.34% at the median). The stochastic finite-window problem failed
  (1)-(2) today (re-planner within 0.10%). Step 4 can only add a failure of (1) ("no room") or a "not settled";
  it cannot by itself pass (1), because no exact optimum exists at 20 nodes. So the gate CANNOT pass today
  whatever step 4 shows. I record this now so that the reading of step 4 is not bent afterwards.

2026-12-24 13:06 IST STEP 4: RESULT on 20 nodes. step4_dynamic/run_dynamic.py, 160 instances, out/dynamic_20node.csv.
  Policies simulated for 300,000 events each; relative standard error of policy D: median 0.26%, largest 0.44%.
  GATE READING: NOT SETTLED. Median gap between the decomposition bound and the best classical policy is 5% or
  more in 11 of 16 settings; largest 10.69% (20 classes, 20 memories, lambda 1), smallest 0.62% (10 classes,
  40 memories, lambda 0.5). By arrival rate: 2.94% / 6.45% / 7.27% / 7.74% at lambda 0.5 / 1 / 2 / 4.
  Under 5% in 5 settings: (10 classes, 20 memories, 0.5) 4.97%; (10, 40, 0.5) 0.62%; (10, 40, 1) 2.71%;
  (20, 40, 0.5) 1.59%; (20, 40, 1) 4.98%. In those five there is no room at the 5% level.
  No policy was above the bound in any instance (worst margin +0.02%).
  Policy D (state-dependent bid prices from the node problems) was the best classical policy in 160 of 160
  instances. It is above first come, first served with fallback by 1.0% to 13.1% at the median by setting, and
  above fixed bid prices by 1.9% to 3.5% by arrival rate.
  The decomposition bound is far tighter than the mean-rate bound: the mean-rate bound is 0.33% to 45.55% above
  it at the median by setting. In ONE instance of 160 the decomposition bound was above the mean-rate bound
  (2519.09 against 2514.50): the subgradient search had not converged in 300 steps. Using the smaller of the two
  bounds changes no setting's reading (still 11 of 16; smallest 0.60%).
  Expectations:
   D2 CONTRADICTED in its first part: at lambda 0.5 the gap is under 5% in three of four settings, and 8.97% with
      20 classes and 20 memories. Second part held (5% or more in a heavier setting).
   D3 HELD. Policy D best in every instance.
   D4 CONTRADICTED. My reserve rule is BELOW first come, first served with fallback at lambda 4 in two of four
      settings (-12.55%, -1.75%, +1.69%, +3.15%) and below it in most other settings. The tuning picked the
      smallest reserve on the grid (5) in 146 of 160 instances, which says the rule as I generalised it
      (hold back every request of two or more hops at every relay) is a poor rule; it is not evidence about
      trunk reservation in general, and the 0.26% result of 22 December on the 8-router network stands for
      that network only.
   D5 HELD. Not settled.
  What the reading does NOT say: that there is room for a learner. The bound was 0 to 2.71% above the exact
  optimum on the 8-router cases, but nothing shows how loose it is at 20 nodes.

2026-12-24 13:06 IST STEP 4b: A MIDDLE-SIZE EXACT CHECK, which the step 5 gate names as what a "not settled" triggers.
  Design and expectations BEFORE the code runs.
  Question: how much of the 5 to 11% gap is the bound being loose, and how much is policy D falling short?
  Networks small enough to solve exactly but larger than the 8-router one: 10 nodes (small-world and random),
  5 classes with up to 2 routes each, 20 memories per node, lambda = 1, 2, 4; 10 instances each (30), base seed
  20261227. Instances with more than 400,000 states are skipped and counted.
  Exact optimum by relative value iteration (step3/mdp_dynamic.py, tolerance 1e-6 of value per second);
  decomposition bound; policy D, first come with fallback and fixed bid prices by simulation (300,000 events).
  Reading rule (this is condition (1) of the step 5 gate): room is PROVEN if policy D is 5% or more below the
  exact optimum at the median in some setting.
  Expectations:
   E1  Policy D is within 2% of the exact optimum at the median in all three settings (70%).
   E2  The decomposition bound is 3% or more above the exact optimum at the median in at least one setting (60%).
   E3  Condition (1) is not met (85%).
  Limit known beforehand: 10 nodes and 5 classes is still small; if the bound is loose here, that shows the
  20-node gap CAN be looseness, not that it is.

2026-12-24 13:07 IST STEP 4b: RESULT. step4_dynamic/midsize_exact.py, 30 instances, none skipped (states: median 2,480, largest
  7,788), out/midsize_exact.csv. The new exact solver reproduces the 22 December optimum on two 8-router cases
  (1388.5416 and 4186.5828 from both).
  Policy D below the EXACT optimum, median by arrival rate 1 / 2 / 4: 0.09% / 0.53% / 0.77%. Worst single
  instance 3.13%. More than 2% below in 3 of 30 instances; more than 5% in none.
  Decomposition bound above the exact optimum, median: 4.91% / 7.98% / 4.40%; largest 12.54%. Never below it.
  Mean-rate bound above the exact optimum, median: 24.63% / 42.38% / 38.95%.
  Of the gap between the bound and policy D, the share that is the bound being loose: 0.98 / 0.95 / 0.80 (median).
  First come with fallback below the exact optimum: 1.46% / 3.32% / 6.04% (median), largest 15.15%.
  Fixed bid prices: 1.46% / 2.40% / 4.57%.
  Expectations: E1 HELD (within 2% at the median in all three). E2 HELD (bound 3% or more above in all three).
  E3 HELD: condition (1) of the step 5 gate is NOT met.
  Reading: where the truth can be computed, the 5 to 8% gap to the bound is almost all bound, and the classical
  policy is within 1% of the best possible. That makes the same reading the likely one for the 20-node gap, but
  it does not prove it: 10 nodes and 5 classes is not 20 nodes and 20 classes, and the bound's looseness grew
  from at most 2.71% (8 routers) to 4 to 8% here, so it may grow again.
  STEP 5 GATE: NOT PASSED. Conditions (1) and (2) fail in every problem tested. No GFlowNet is built.

2026-12-24 13:47 IST A SECOND OUTSIDE REVIEW of the progress report arrived (pasted by the author). Its regression list names two
  behaviours my matrix does not cover: identical requests on the SAME path (my cases C and D use two different
  paths for the same pair), and memory expiry as a variable of its own (every case runs at 0.1 s coherence).
  ADDITIONS TO THE REGRESSION MATRIX, with expectations written before cases C and D have been read:
   K  0-2-3-4:5 twice, same path, identical requests, no offset, both ends with an application
   L  the same with the 1,000 ps offset
   M  2-3:5, start application only, coherence 0.05 s (to be run after the present jobs finish, because it needs
      a new option in route_capacity.py and that file must not change while episodes are still being started)
  Expectations. 1.0.0: K second request delivers nothing, first 380-460 (80%); L both deliver 380-460 each (75%).
  1.3.1: K both deliver (65%); L both deliver (85%). M on both versions: 100 +- 3 counted pairs, twice case B,
  because the cap is memories x window / coherence time (85%).

2026-12-24 13:49 IST CORRECTIONS AND ANSWERS after the second outside review. No result changed; wording and records did.
  1. TOO BROAD, WITHDRAWN. In my progress message I wrote that "in every problem tested, a classical method is
     within about 1% of a proven optimum". At 20 nodes there is no proven optimum. Correct wording: wherever an
     exact optimum was computed, the strongest classical method was within about 1.3% of it at the median
     (static plans: relax and round, at most 1.34% by setting, worst instance 9.15%; stochastic window: re-plan
     each slot, at most 0.10%, worst instance 4.47%; changing network at 10 nodes: state-dependent bid prices,
     at most 0.77%, worst instance 3.13%). At 20 nodes the best classical policy is 0.6 to 10.7% below an UPPER
     BOUND and its distance from the optimum is not known.
  2. That a bound is never below the exact optimum is a check that my code is right. It says nothing about how
     tight the bound is. The two figures to keep apart: bound above optimum (8 routers 0 to 2.71%; 10 nodes
     4.40 to 7.98% at the median); classical policy below optimum (10 nodes 0.09 to 0.77% at the median).
  3. MANIFEST. "Only the index differs" was true of the 123 files the 22 December manifest lists. The 24 December
     manifest has 264; 139 of the extra files date from 22 December and had no earlier checksum. Recorded in
     protocol/PROVENANCE_2026-12-24.md.
  4. Processor times recorded today are not benchmarks (up to 40 episodes on 18 cores). The 126.4 s against
     80.1 s for case B on the two versions says nothing about the versions.
  5. The review's "read the 23-plan replay against the six criteria" mixes two things. The six criteria K1-K6
     belong to part A (planning model) and were read. Part B has five expectations RP1-RP5. The 23 plans are not
     a sample: they are EVERY distinct plan (each first-come order, greedy, relax and round, the two exact
     plans) of four instances I built by hand to make memory scarce, all fixed in the pre-specification.
  6. THE REVIEW'S MAIN QUESTION: is the 0.10% of step 3 measured against a certified optimum? Yes, in this
     sense: for each of the 720 instances the reference is computed by backward induction over every state
     (slot, pairs still needed by each customer), taking the maximum over EVERY feasible joint action; no
     search, no solver tolerance, no sampling. Limits: it is the optimum of the MODEL and of its action set
     (each customer on one of its two shortest routes per slot, 0 to 5 memories); it is computed in floating
     point; its correctness rests on the five checks of test_stoch_model.py, written by the same hand as the
     model. The re-planner works within the same action set.
  7. The review says the bid-price policy "performed better than expected". I had expected it to be best (D3, 60%);
     the surprise was the reserve rule.
  GATE B (for sizes with no exact optimum) written and hashed, nothing run under it:
     protocol/Step5_Gate_B_Scalable_PreSpecification_2026-12-24.md  sha256 870283d0e0e443649482d8f73df0a0034f14814b0b1d1c109308f090a25feaa6
     One change to the review's proposal: "the learner shows incremental value" cannot be a condition for
     BUILDING a learner; it is kept as the condition for CLAIMING anything (Gate B2).

2026-12-24 14:03 IST STEP 1, REGRESSION ON 1.0.0: all 18 episodes finished (sim_check/out_reg_v100/). Pairs counted, seeds 42 / 43.
   A  2-3:5, both ends with an application           553 / 566                      expectation (exactly 553/566) HELD
   B  2-3:5, start application only                   50 / 49                       as on 22 December
   C  same pair on two paths, identical, no offset    372 + 0 / 372 + 0             second delivers nothing: HELD;
                                                                                    first "about 423/446": CONTRADICTED
                                                                                    (372, 12 to 17% lower)
   D  the same with the offset                        423 + 390 / 446 + 372         "both 380-460": one value of four
                                                                                    is 372, so narrowly CONTRADICTED
   E  shared relays, 20 memories                      407 + 414 / 418 + 423         identical to 22 December
   F  shared relays, 15 memories                      423 + rejected / 446 + rejected   HELD
   G  disjoint routes                                 390 + 437 / 372 + 431         "both 380-460": one value 372,
                                                                                    narrowly CONTRADICTED
   H  0-2-3:5, target fidelity 0.95                   0 / 0                         "fewer than 10": HELD
   J  4 hops                                          0 / 0 (approved)              HELD
  Notes. The route 0-6-7-4 delivers 372 to 390 where 0-2-3-4 delivers 423 to 446, though both are 3 hops; my
  ranges assumed one figure per hop count. In case C the colliding second request also costs the first one
  (372 against 423/446): on 1.0.0 the collision is not harmless to the request that survives.

2026-12-24 14:19 IST A THIRD OUTSIDE REVIEW (pasted by the author) asks for four refinements. Work started on each; expectations
  written before any of the results exist.
  (a) EVENT TRACE of regression cases H and J on both versions (sim_check/trace_events.py, seed 42). It wraps three
      methods at run time and edits nothing: what state and fidelity each memory has when it is handed to an
      application, whether it is counted, and each purification round's start and outcome.
      Until it is read, the record says only: 1.0.0 counted nothing in H and J, 1.3.1 counted pairs; the
      purification explanation is a hypothesis from arithmetic (0.9311 -> 0.9508 and 0.8236 -> 0.8603 for one
      round of the standard recurrence), not an observed mechanism.
      Expectations: T1 on 1.3.1 every counted memory in H arrives in state PURIFIED at 0.9508, and memories
      arriving ENTANGLED at 0.9311 are not counted (80%). T2 on 1.0.0 purification rounds also start and some
      succeed, but the PURIFIED memories handed to the application are neither counted nor released (70%).
      T3 on 1.3.1 every counted memory in J is PURIFIED at 0.8603, from kept memories at 0.8236 (75%).
  (b) INDEPENDENT CHECK of the step 3 optimum. A separate AI agent, given only a written specification and the
      720 instances as plain data (graph, customers, need, probabilities), and told not to open any script of
      mine, writes its own solver in the standard library only and then compares with my values
      (step3_stochastic/independent_check/). This is a second implementation by a second AI process. It is not
      a check by a person, and the specification it works from was written by me.
      Expectations: V1 optimum and best static plan agree to 1e-9 on every instance it covers (85%).
      V2 the re-planner's value agrees to 1e-9 on all but a few instances where near-ties resolve differently (75%).
  (c) Wording of the step 3 result, of the replay, and of the manifest: taken over with two corrections of the
      review's own text (below, when written into the note).
  (d) Gate B to be re-issued as a new file with the build decision and the claim decision kept apart.

2026-12-24 14:19 IST STEP 1, REGRESSION ON 1.3.1: all 18 episodes finished (sim_check/out_reg_v131/). Both versions side by side.
  WHAT THE NUMBERS ARE: end-to-end pairs handed to the START node's application inside the one-second window with
  fidelity at or above the requested one; one episode per seed; written "seed 42 / seed 43"; "a + b" is the first
  and second request of the same episode. They are counts of pairs, not successes over attempts.
   case                                            1.0.0                          1.3.1
   A  one hop, application on both ends            553 / 566                      553 / 566
   B  one hop, application on the start only       50 / 49                        50 / 49
   C  same pair, two paths, identical, no offset   372 + 0 / 372 + 0              423 + 390 / 446 + 372
   D  the same with the 1,000 ps offset            423 + 390 / 446 + 372          423 + 390 / 446 + 372
   E  shared relays, 20 memories                   407 + 414 / 418 + 423          407 + 414 / 418 + 423
   F  shared relays, 15 memories                   423 + rejected / 446 + rejected    the same
   G  disjoint routes                              390 + 437 / 372 + 431          390 + 437 / 372 + 431
   H  two hops, requested fidelity 0.95            0 / 0                          140 / 147, fidelity 0.9508
   J  four hops, requested fidelity 0.85           0 / 0                          110 / 86, fidelity 0.8603
  Same script, same settings, same seeds for both columns; the only difference is the sequence package imported
  (recorded in each result file).
  READING.
   - A, B, D, E, F, G are identical count for count, not merely within 5%. Expectation (unchanged) HELD.
   - B: the destination application is needed on 1.3.1 exactly as on 1.0.0 (50 / 49 against 553 / 566).
   - C: on 1.3.1 identical requests for the same pair no longer collide; without the offset they deliver what
     they deliver with it. Expectation (C changes) HELD.
   - H: pairs are counted on 1.3.1 and none on 1.0.0. Expectation (H changes) HELD.
   - J: pairs are counted on 1.3.1 and none on 1.0.0. Expectation (J unchanged) CONTRADICTED.
  The cause of H and J is not established by these counts; the event trace is running.

2026-12-24 14:20 IST TIME PER DECISION of the classical methods (measured on this machine while other jobs were running, so these
  are upper figures, not benchmarks): state-dependent bid prices 4.8 microseconds per arrival at 20 nodes and
  20 classes, after 2.4 s of preparation once per network; first come with fallback 0.6 microseconds;
  re-planning by listing every joint choice 0.10 ms per slot with 3 customers (1,331 choices) and 0.21 ms with
  4 (14,641). The number of joint choices is 11 to the power of the number of customers: 1.77 million at six,
  25.9 billion at ten. So for the changing-network problem there is no speed case for a learner; for the
  stochastic window the listing re-planner stops being possible somewhere above six customers, and what a
  non-listing classical re-planner achieves there has not been tested.
GATE B VERSION 2 written and hashed; the first version is kept unchanged. No threshold changed.
     protocol/Step5_Gate_B_v2_Build_and_Evidence_2026-12-24.md  sha256 1541c1dfa1446ea1c26f3d167b9de5f9bcf2aa4a0dd43021b6aeb005f864dc3d
     Status recorded there: 20-node changing network "not passed; not fully evaluated"; stochastic window with
     more customers "not evaluated". Neither is evidence about GFlowNets in general.

2026-12-24 14:30 IST INDEPENDENT CHECK OF THE STEP 3 OPTIMUM: RESULT (step3_stochastic/independent_check/; the agent's own report is
  comparison.txt; I re-read its three result files myself and the figures below are from that re-reading).
  The second implementation (938 lines, standard library only, written from the specification without my code)
  covered all 720 instances.
   - Best possible controller: largest difference between the two implementations 9.8e-15. None above 1e-9.
   - Best static plan: largest difference 5.8e-15. None above 1e-9.
   - Re-planner: 13 instances differ by more than 1e-9, the largest by 0.00101 (in expected successes).
  V1 HELD (optimum and static plan agree everywhere).
  V2 HELD ONLY IN PART. I expected "a few" near-tie differences at the 1e-12 level. There are 13, and they are
  up to 0.001. The agent found why before it opened my values: when two joint choices have the same held-fixed
  value, WHICH one the re-planner takes changes what it earns later, and my written tie rule does not settle
  that (floating point and exact arithmetic break the ties differently). 49 of 720 instances are sensitive to
  this; the widest range is 0.0133 expected successes (1.73% of the optimum). My values lie inside the possible
  range on all 720.
  DOES THIS CHANGE THE STEP 3 RESULT? No. Taking the WORST tie-break in every state: largest setting median gap
  to the optimum 0.0985% (the same), worst instance 4.47% (the same), instances more than 1% off 2.08%
  (1.67% in my implementation, 1.53% with the best tie-break). The gate reading stands.
  WHAT IT DOES CHANGE: "the re-planner" is not one controller but a small family, and the record must say so.
  The earlier statement "1.7% of instances are more than 1% off" becomes "1.5% to 2.1%, depending on how ties
  are broken".
  LIMITS: both implementations are by AI processes; the specification both follow is mine, so an error in the
  specification itself (for example in what the model should be) would not be caught by this check.

2026-12-24 14:31 IST EVENT TRACE, 1.0.0 half read (sim_check/out_trace_v100/trace_H_seed42.json, trace_J_seed42.json). The 1.3.1 half is
  still running.
  Case H (two hops, requested 0.95), 1.0.0: the start node's application was handed a memory 36 times; every one
  was in state PURIFIED at fidelity 0.9508 with the destination as its partner; none was counted. The destination's
  application was handed 48 in state ENTANGLED at 0.9311 and 36 PURIFIED at 0.9508; none counted (it never counts).
  Case J (four hops, requested 0.85), 1.0.0: start node handed 37 PURIFIED at 0.8603, none counted; destination
  handed 69 ENTANGLED at 0.8236 and 37 PURIFIED at 0.8603.
  T2 HELD in its main part: on 1.0.0 END-TO-END pairs below the requested fidelity ARE purified, the purified
  pairs are above the request, and the application does not count them. The line that drops them was read at
  source earlier today (1.0.0 app/request_app.py line 133: return unless state is ENTANGLED).
  NOT OBSERVED: my wrappers on the purification class recorded nothing (the rounds are evidently run by a class
  other than the one I wrapped), so the number of rounds started, succeeded and failed is still unknown. A second
  pass with a wrapper on the base class is needed for that.
  WHAT THIS TOUCHES IN THE THESIS RECORD (read today, nothing changed):
   - Thesis run log, 19 September, experiment B ("purification 0 of 50 four-hop attempts rescued"), and its
     explanation that the simulator "purifies each link ... so it never fires". In the follow-on configuration
     on the same version the opposite is observed: end-to-end pairs are purified. Whether B's 0 of 50 was this
     counting behaviour is NOT shown; B used the thesis runner, 10 memories and a 1 s coherence time, and only a
     trace of a B episode could show it. That would be a thesis simulation and needs the author's word.
   - The 5,116 stored grid episodes: every route at the 0.85 threshold has end-to-end fidelity 0.8772 to 0.9605
     (read from data/grid), above the request, so the purification rule has nothing to act on there, and the
     90 swap-sweep episodes used a 0.5 threshold. Those results are not touched by this.
   - Rev 7, paragraph on the physical model: "Purification is installed in the simulator but is not exercised by
     these settings, in which link pairs are created at a fidelity above the one requested." The conclusion holds
     for the stored grid; the reason that matters is that END-TO-END pairs are above the request, not link pairs.
     Rev 7 does not state a hop ceiling or the 0 of 50 (searched).

2026-12-24 14:34 IST THE AUTHOR SAID: "yes, trace one Experiment B episode". This lifts the November ruling (no further thesis
  simulation) for this one diagnostic episode only.
  THE EPISODE, read from data/exp_abc.sh and the stored result file data/grid/er_20n_seed42/9-11/t2_1_memo10/
  9-0-16-3-11__seed42.json: topology er_20n_seed42, route 9-0-16-3-11 (four hops), seed 42, coherence 1.0 s,
  10 memories, raw fidelity 0.99, requested fidelity 0.85, default swap quality, one-second window. Stored
  outcome on 19 September: 0 pairs accepted (cpu 2,509 s).
  HOW: sim_check/trace_thesis_expB.py calls the thesis function surrogate.run_episode_on with exactly those
  arguments. That function writes no file; nothing under data/ or src/ is written or changed, and the trace
  output goes to followon/sim_check/out_trace_expB_*/ only. Two methods are wrapped at run time on their base
  classes (the application's get_memory; the protocols' update_resource_manager); site-packages is not edited.
  The same single episode is run on 1.0.0 (the thesis version) and on 1.3.1.
  EXPECTATIONS, before the run:
   X1  1.0.0 reproduces the stored outcome: 0 accepted (97%).
   X2  1.0.0: the start node's application is handed at least one memory in state PURIFIED at fidelity 0.8603
       and does not count it (75%). If so, this episode's zero was the application not counting purified
       pairs, and the 19 September explanation ("it never fires") is wrong for it.
   X3  1.0.0: between 1 and 10 such memories (60%), because an uncounted memory is not released and the thesis
       runner has no application on the destination.
   X4  1.3.1: at least one pair is accepted, at 0.8603 (70%).
  What one episode cannot show: how many of the 50 would have been "rescued"; it shows the mechanism for one.
  CORRECTION to my entry on the stored grid earlier today: my table dropped the 624 episodes that have no swap
  value recorded (they ran at the default swap quality). The statement that every stored route at the 0.85
  threshold is above the request covered only the episodes run at swap quality 0.98. Recounted below.

2026-12-24 14:34 IST STORED GRID RECOUNTED (data/grid, 5,116 episodes; a missing swap value read as the default 0.95, a missing
  threshold as 0.85). Episodes on routes whose end-to-end fidelity (0.99^hops x swap^(hops-1)) is below the
  requested fidelity: 60, all on er_20n_seed42 pair 9-11, four hops at 0.8236 against 0.85: 50 at coherence
  1.0 s and 10 at 0.1 s. These are exactly the 60 episodes of Experiment B. None of the 60 has a pair accepted.
  The other 5,056 episodes are on routes at or above the request (the 90 swap-sweep episodes because their
  threshold was 0.5), so the purification rule has nothing to act on in them. Whatever the trace shows, it
  concerns Experiment B and no other stored result.
  Experiment B trace launched on both versions (background).

2026-12-24 14:35 IST EVENT TRACE, case H on 1.3.1 read (sim_check/out_trace_v131/trace_H_seed42.json; seed 42 only).
  The start node's application was handed 140 memories, all in state PURIFIED at 0.9508, and counted all 140
  (the regression count for this seed). The destination was handed 200 ENTANGLED at 0.9311 and 140 PURIFIED.
  T1 HELD. The two versions therefore do the same thing up to the hand-over (purify end-to-end pairs from 0.9311
  to 0.9508) and differ at the counting line: 1.0.0 drops a PURIFIED memory, 1.3.1 counts it. 1.0.0 handed
  over 36 where 1.3.1 handed over 140, which fits the uncounted memories not being released on 1.0.0; that
  last point is an inference from the numbers, not something the trace recorded.

2026-12-24 14:47 IST EVENT TRACE, case J on 1.3.1 read (sim_check/out_trace_v131/trace_J_seed42.json; seed 42 only).
  The start node's application was handed 110 memories, all PURIFIED at 0.8603, and counted all 110. The
  destination was handed 178 ENTANGLED at 0.8236 and 110 PURIFIED at 0.8603. T3 HELD.
  So for both cases, on the one seed traced: both versions purify end-to-end pairs that are below the request
  (0.9311 to 0.9508; 0.8236 to 0.8603); 1.0.0 hands the purified memory to the application, which drops it;
  1.3.1 counts it. This is now an observation, with two limits: one seed per case, and the number of
  purification rounds started and failed was not recorded.
ADDED CASES on 1.0.0 (same path, identical requests; pairs counted, seeds 42 / 43):
   K  no offset     473 + 0 / 495 + 0       second delivers nothing: HELD; first "380-460": CONTRADICTED (higher)
   L  with offset   431 + 431 / 417 + 442   both deliver: HELD (all four values inside 380-460)
  In K the surviving request delivers MORE than a single such request does alone (423 / 446), where in case C
  (two different paths) it delivered less (372). I have no explanation for either and do not offer one.
  The 1.3.1 runs of K and L are still going.

2026-12-24 15:09 IST A FOURTH OUTSIDE REVIEW (pasted by the author) points out that my message said the two versions "differ only
  at the counting line", while the hand-over counts themselves differ (36 against 140; 37 against 110).
  ACCEPTED: that sentence claimed more than was observed. What is observed:
   - Both versions hand end-to-end pairs to the start node's application in state PURIFIED at the same fidelity.
   - 1.0.0 does not count them; 1.3.1 does. One seed per case.
   - The number handed over differs between versions. Cause not established.
   - New, read from the two trace files already on disk: in BOTH cases the FIRST hand-over happens at the same
     picosecond on the two versions (case H: 1,001,419,612,510 ps; case J: 1,017,900,112,510 ps) and the
     histories part after it. So the versions run the same events up to the first purified pair, and diverge
     from the moment the counting line first acts.
  HYPOTHESIS (mine, not yet tested): the line that counts a memory is also the line that releases it. On 1.0.0
  an uncounted purified memory stays occupied until it expires, so fewer pairs follow. If so, the different
  hand-over counts are a consequence of the same line and not a second difference.
  TEST, expectations before the run: sim_check/trace_events2.py, three arms for H and J at seed 42: 1.0.0 plain,
  1.3.1 plain, and 1.0.0 with the application's get_memory replaced AT RUN TIME by the 1.3.1 logic (nothing in
  site-packages edited). It also records every update each protocol sends to the resource manager (generation,
  swapping, purification), which the first pass failed to record.
   Y1  1.0.0 with the 1.3.1 logic counts exactly 140 (H) and 110 (J), with hand-over times identical to 1.3.1 (80%).
   Y2  The protocol update counts of that arm equal those of 1.3.1, class by class (70%; class names may differ
       between versions, in which case the comparison is by role).
  If Y1 fails, there is a second difference between the versions that I have not found.
  STORED GRID, method of the recount (asked for by the review): 624 of the 5,116 files have no swap value and 124
  have no threshold. The runner passes "no value" through to the simulator, which then uses its default; the
  default swap quality is 0.95 (read today in 1.0.0 topology/node.py, line 351 region, and stated in
  src/surrogate.py) and the runner's default threshold is 0.85 (src/grid_runner.py, --floor). End-to-end
  fidelity was then RECONSTRUCTED as 0.99^hops x swap^(hops-1); it is not a stored field. Cross-check: for all
  1,858 episodes with a pair accepted, the stored mean accepted fidelity equals the formula to 3e-16, including
  the 460 of them that have no swap value recorded. The formula has no storage-decay term, which matches the
  expiry-only model of these runs.

2026-12-24 15:09 IST CORRECTION to the entry just above, on where the default swap quality comes from. I named
  topology/node.py; that file sets the node's value to None. The 0.95 is the default of the swapping protocol
  itself, used when the node passes None (1.0.0: entanglement_management/swapping/swapping_circuit.py line 53,
  degradation=0.95; resource_management/action_condition_set.py lines 344-347 pass a value on only if it is not
  None). The recount is unchanged, and the cross-check against 1,858 stored fidelities stands.

2026-12-24 15:32 IST EXPERIMENT B EPISODE TRACED ON BOTH VERSIONS (sim_check/out_trace_expB_v100/ and out_trace_expB_v131/,
  file trace_expB_9-0-16-3-11_seed42.json in each). Episode: er_20n_seed42, route 9-0-16-3-11, seed 42, coherence
  1.0 s, 10 memories, raw fidelity 0.99, requested 0.85, default swap quality, one-second window.
   1.0.0 (the thesis version): 0 pairs accepted, as stored on 19 September (cpu 2,620 s now, 2,509 s then).
       The start node's application was handed 2 memories, both in state PURIFIED at fidelity 0.8603 with the
       destination as partner, at 1.5423 s and 1.7827 s of simulated time; it counted neither.
       Purification protocol (class BBPSSWCircuit): at each end, the kept memory was set to PURIFIED twice
       (fidelity 0.8603) and the measured memory set to RAW twice (0.8236); no failed round was recorded.
   1.3.1: 1 pair accepted, fidelity 0.8603, latency 0.5423 s. One hand-over, PURIFIED at 0.8603, counted, at
       the same picosecond as the first hand-over on 1.0.0 (1,542,270,762,510 ps). One purification round.
  X1 HELD (0 accepted reproduced). X2 HELD (purified pairs above the request handed over and not counted).
  X3 HELD (2 such memories). X4 HELD (1 pair accepted on 1.3.1).
  WHAT IS ESTABLISHED: in this one episode of Experiment B, purification DID fire on 1.0.0, on end-to-end pairs,
  and lifted them from 0.8236 to 0.8603, above the 0.85 requested. The zero recorded on 19 September for this
  episode was the application not counting a purified pair. The explanation written that day ("it purifies
  each link ... so it never fires") is wrong for this episode.
  WHAT IS NOT ESTABLISHED: how many of the 50 (or of the 10 control episodes) would have delivered; this is one
  episode, one seed, one route. Nor that purification is useful: the yield here is one pair in the second.
EVENT TRACE, SECOND PASS, case H (two hops, requested 0.95, seed 42), three arms (sim_check/out_trace2_*/):
                                         1.0.0 plain   1.0.0 with 1.3.1 logic   1.3.1 plain
   counted                                0             140                      140
   handed to the start application        36            140                      140
   purification, kept set to PURIFIED     72            280                      280     (both ends together)
   purification, kept set to RAW (failed) 24            118                      118
   link pairs created (BarretKokA)        384           1,598                    1,598
   swaps completed                        192           798                      798
  The hand-over times of the middle and right arms are identical, picosecond for picosecond.
  Y1 HELD and Y2 HELD for case H: replacing the one method on 1.0.0 reproduces 1.3.1 exactly, in counts, in
  times and in every protocol's update counts. For this case and seed the versions differ in that method and in
  nothing else that these records can see. The lower hand-over count on plain 1.0.0 is a consequence of the
  same method (it also releases the memory), not a second difference. Case J's three arms are still running.
  Purification rounds on 1.3.1 in this case: 140 succeeded and 59 failed at each end (success 70%).
  The class that runs purification is BBPSSWCircuit, which is why my first-pass wrapper on BBPSSW_BDS saw nothing.
ADDED CASES K and L on 1.3.1 (same path, identical requests; pairs counted, seed 42 / 43):
   K  no offset     1.0.0  473 + 0 / 495 + 0        1.3.1  431 + 431 / 417 + 442
   L  with offset   1.0.0  431 + 431 / 417 + 442    1.3.1  431 + 431 / 417 + 442
  Expectations for 1.3.1 HELD (both deliver in K and in L). Three findings, kept apart:
   1. 1.0.0, no offset: the second identical request delivers nothing (both seeds; also in case C on two paths).
   2. With the offset on 1.0.0, and on 1.3.1 with or without it: both requests deliver, and the counts are
      identical across those three conditions.
   3. 1.0.0, no offset: the surviving request delivers 473 / 495, more than one such request alone (423 / 446),
      while on two different paths (case C) it delivered less (372). Not explained.

2026-12-24 15:37 IST EVENT TRACE, SECOND PASS, case J (four hops, requested 0.85, seed 42), three arms (sim_check/out_trace2_*/):
                                         1.0.0 plain   1.0.0 with 1.3.1 logic   1.3.1 plain
   counted                                0             110                      110
   handed to the start application        37            110                      110
   purification, kept set to PURIFIED     74            220                      220     (both ends together)
   purification, kept set to RAW (failed) 62            134                      134
   link pairs created (BarretKokA)        1,160         2,860                    2,860
   swaps completed                        822           2,136                    2,136
  Hand-over times of the middle and right arms identical; protocol update counts identical class by class AND
  node by node (also re-checked node by node for case H: identical).
  Y1 HELD and Y2 HELD for both cases. In these two cases, at seed 42, replacing the application's get_memory on
  1.0.0 with the 1.3.1 logic reproduces 1.3.1 exactly. The different hand-over counts are a consequence of that
  one method (it also releases the memory), not a second difference between the versions. Limits: one seed; two
  cases; cases without purification were already identical count for count in the regression matrix.
  One oddity, not explained: on plain 1.0.0 in case J a swapping protocol set a memory to RAW 26 times
  (EntanglementSwappingB_Circuit), which does not occur in the other two arms.
STEP 2 PART B, REPLAY OF THE 23 PLANS READ (sim_check/out_replay/, 46 episodes, seeds 44 and 45, all exit 0;
  table printed by sim_check/read_replay.py). Simulated totals (mean of the two seeds) against the planning model:
   instance   first come (mean of orders)   greedy    relax-and-round = exact (same plan)   gain of exact over first come
   I1         853.2                         844.0     1,251.5                               simulated +46.7%, model +50.0%
   I2         436.5                         560.0       835.0                               simulated +91.3%, model +100.0%
   I3         935.8                       1,122.5     1,157.5                               simulated +23.7%, model +22.6%
   I4         458.4                         470.0       518.5                               simulated +13.1%, model +26.0%
  RP1  first part HELD (exact plan above first come in all four); second part CONTRADICTED in I4 (12.9 points
       from the model's gain; the other three within 8.7 points).
  RP2  CONTRADICTED as written: requests of 1 or 2 memories delivered 6.9% to 42.5% less per memory than a
       5-memory request; 12 of 16 fall inside 10-30%. One-memory three-hop requests are the worst (18-43% less).
  RP3  HELD: no planned request was rejected.
  RP4  CONTRADICTED: the two seeds differ by 5.1% to 5.4% in 3 of 23 plans (I3p4, I4p2, I4p4); under 5% in 20.
  RP5  HELD, but EMPTY: in all four instances relax-and-round and the exact plan are the same plan, so the replay
       cannot tell them apart. It tests the planning model against the simulator, not one rule against another.
  WHAT THE REPLAY SHOWS: the ordering first come < exact holds in the simulator in all four instances. The
  planning model overstates plans that use small requests: the plan built for the fairest shares in I4 (requests
  of 1 and 2 memories) simulated 19.1% under the model and BELOW the best first-come order (451.5 against 479.5).
  The model's assumption that pairs scale in proportion to memories is wrong below 3 memories in this simulator.
  Limits: four hand-built instances on one 8-router network, two seeds, SeQUeNCe 1.0.0 only.
ADDED CASE M (2-3:5, start application only, coherence 0.05 s; with B2 = case B re-run after the script change):
   M   1.0.0  89 / 91      1.3.1  89 / 91        B2  50 / 49 on both (equal to case B, so the new option changed
   nothing at its default). Expectation "100 +- 3" CONTRADICTED: halving the coherence time raised the count
   from 50 / 49 to 89 / 91, not to 100. Identical across versions: HELD. So the count without a destination
   application rises as coherence falls, and "memories x window / coherence" is an upper figure, not the count.

2026-12-26 12:25 IST CODE REVIEW OF THE FOLLOW-ON SCRIPTS (asked by the author: "review all the files for any technical glitches").
  Three independent AI reviewers read the scripts in three groups (sim_check; step3 + step3_stochastic + business;
  step4_dynamic + the literature search script). They were given the code and not my conclusions. Their scratch
  work is outside the project. Findings below are those I then confirmed myself, unless marked "reviewer only".
  THE MOST SERIOUS, confirmed at source and by an attribute read on both versions:
   update_memory_params("raw_fidelity", 0.99) sets memory.raw_fidelity (the TRACKED fidelity that applications
   compare and that result files report) and does NOT change memory.encoding["raw_fidelity"], which stays at the
   default 0.85 and is what the BSM uses to build the actual two-qubit state (components/memory.py lines 116-118
   and 240; components/bsm.py lines 489-492; identical in 1.0.0 and 1.3.1). After the two calls I read:
   raw_fidelity 0.99, encoding["raw_fidelity"] 0.85, on both versions. The same call is in the thesis runner
   (src/surrogate.py line 110). So in every episode, thesis and follow-on, fidelity is book-kept from 0.99 while
   the simulated states are those of 0.85 links. Where no purification runs, the real state is never consulted
   (swaps always succeed), so counts should not move; where purification runs, its success or failure is decided
   by a circuit on the real states (purification/bbpssw_circuit.py), so those COUNTS depend on the defect, while
   the reported 0.9508 / 0.8603 are bookkeeping.
  TEST, expectations before the run. New option --fix-encoding in sim_check/route_capacity.py (off by default;
  default behaviour unchanged). Cases A, E, H, J, seeds 42 and 43, both versions, into out_fidfix_v100/ and
  out_fidfix_v131/.
   Z1  A and E (no purification): counts identical to the runs without the option, both versions (90%).
   Z2  1.3.1, H and J: more pairs than without the option (H 140 / 147; J 110 / 86): H 160-200, J 120-165 (65%).
   Z3  1.0.0, H and J: still 0 counted (97%).

2026-12-26 12:34 IST CODE REVIEW, the other confirmed findings (each re-checked by me unless marked "reviewer only").
MECHANICAL CHECKS (mine): 30 Python scripts compile; 362 JSON files parse; no CSV has ragged rows; result files hold
  3,600 / 720 / 160 / 30 rows; all 120 simulator outputs record the simulator copy of their folder; no run log has
  a traceback; both test scripts pass. The manifest of 24 Dec lists 264 files and the folder now tracks more than
  600, so a new dated manifest is written at the end of this pass.
REPRODUCTION (reviewers): all rows of confirm_static.csv, headroom_static.csv and stoch_headroom.csv regenerate
  bit for bit from the recorded seeds; U1 and U2 reproduce for 160 of 160 twenty-node instances and exact, U1, U2
  and policy D for 30 of 30 mid-size instances. (Mine: U2 at 300 steps reproduces the stored value in 160 of 160.)
A. CORRECTIONS TO WHAT I LOGGED ON 24 DECEMBER
 A1 Step 3, chance-blind plan (P1). "Median gap up to 26.44%" depends on which of several plans with the same mean
    number of pairs is taken; the code takes the first. 329 of 720 instances have such ties and in 242 the tied
    plans differ in value. Largest setting median: 15.08% under the kindest tie-break, 27.29% under the harshest;
    in the setting quoted (medium, steep, 6, need 1) 11.25% to 27.29%. THE FIGURE IS A RANGE, 15% TO 27%, NOT 26.44%.
    S1 stays contradicted either way (hard steep settings 8.0-12.6%, 5.8-10.2%, 0.0%, 0.6%). The gate is decided by
    the re-planner and is unaffected. Script: step3_stochastic/analyse_stoch.py ties.
 A2 Step 4, the decomposition bound U2 was NOT CONVERGED at 300 subgradient steps. Any step count gives a valid
    upper bound; more steps tighten it. At 1,500 steps (step4_dynamic/u2_convergence.py, all 160 instances) U2 is
    lower by 0.92% at the median (0.04% to 5.73%). With the policy values of the original runs:
       settings with a median gap of 5% or more: 11 of 16 at 300 steps, 10 of 16 at 1,500;
       largest 10.69% -> 9.71%; smallest 0.62% -> 0.46%;
       by arrival rate 0.5 / 1 / 2 / 4: 2.94 / 6.45 / 7.27 / 7.74% -> 2.16 / 5.25 / 6.28 / 6.80%.
    The reading "NOT SETTLED" stands. The reviewer reports the bound still falling at 1,500 steps in 33 of 160, so
    these are not converged values either and the count could fall further.
 A3 Step 4b, 10 nodes. U2 above the exact optimum, median by arrival rate 1 / 2 / 4: 4.91 / 7.98 / 4.40% at 300
    steps, 3.90 / 6.25 / 1.85% at 3,000 (mine); the reviewer gives 3.66 / 5.90 / 1.73% at 8,000. The largest stays
    near 12.4%, and U2 is never below the exact optimum (smallest margin 0.31% at 3,000). So part of what I called
    "looseness of the bound" on 24 Dec was unfinished optimisation, most of all at arrival rate 4, and my sentence
    that looseness "grew to 4 to 8%" overstated it. Policy D against the exact optimum is unchanged
    (0.09 / 0.53 / 0.77%, worst 3.13%), which is the figure the conclusion rests on.
 A4 Step 4, "possible small downward bias of the chain simulator" (logged as unexplained). check_8router.py uses
    seed 1 for all ten accept-all runs and seed 2 for all ten policy D runs (lines 21-22, read today), so the ten
    z values share one random stream and are not independent. Reviewer only: with 60 to 150 fresh seeds the
    simulator agrees with Erlang B and with exact evaluation (+0.003% +- 0.025%; +0.02 to +0.045% +- 0.03-0.04%),
    and the batch-means standard error matches the spread across seeds. I have not repeated those runs. The
    "bias" entry is withdrawn as a finding about the simulator; it was an artefact of my seed choice.
 A5 Regression case C on 1.0.0 (two paths, same pair, no offset). "372 + 0" is a split between REQUEST LABELS, not
    between routes. In C seed 43 the 372 pairs first arrive at 0.00434131251 s, which is the first arrival of route
    0-6-7-4 in case D to the picosecond, and they are labelled 0-2-3-4. Reviewer only: in a short run every swap
    was at nodes 6 and 7. So what delivers in case C is the SECOND route, credited to the first request. This
    explains my "oddity" that the surviving request delivered 372 where alone it delivers 423 / 446: 372 / 390 is
    what route 0-6-7-4 delivers. Counts are unchanged; the sentence "the second request delivers nothing" should
    read "all pairs are credited to one request". Case K (473 / 495) remains unexplained.
 A6 The word "exact" for the static optimum has two limits now written into step3/alloc_model.py: the route list
    is cut to 8 per customer, and the solver's default relative gap is 1e-4. Reviewer only: at gap zero the 7,200
    twenty-node optima differ by at most 2.3e-9; with the uncut route list the optimum is higher in 36 of 3,600
    confirmation instances (mean +0.021%, largest +15.5%) and the setting medians are unchanged (1.34%, 11.24%).
    In the timing table the 500-node "exact" values are within 0.01% and one 1,000-node row is a time-limited
    incumbent (status 1), which analyse_step3.py already prints.
B. SCRIPT FAULTS, FIXED TODAY (none changes a stored result)
 B1 sim_check/read_regression.py listed cases A-J only: now also K, L, M, B2, and it refuses a file whose recorded
    simulator copy does not match its folder.
 B2 sim_check/trace_events.py: docstring now says its purification lists are always empty (wrong class wrapped).
 B3 step3/check_reward_structure.py: docstring now says its "recursion" is a path enumeration and does not test
    the Bellman-Ford claim (reviewer only: the true recursion gives 300 of 300 on the same cases).
 B4 business/break_even.py printed the median headroom where its own inequality needs the mean. Two mean columns
    added; original columns unchanged. Median headroom is zero in 14 of 18 settings and the mean is above zero in
    9 of those; largest mean 1.22%, largest median 0.99%. The conclusion "headroom is small" stands.
 B5 No saved analysis code existed for the figures of steps 2A, 3, 4 and 4b (they came from inline code). Added:
    step3/analyse_confirm.py, step3_stochastic/analyse_stoch.py, step4_dynamic/analyse_dynamic.py. All figures
    logged on 24 Dec reproduce from them (K1-K6; gate 0.0985% and 4.47%; 8.70%, 23.15%, 26.9%; 11 of 16; the
    by-lambda medians; 160 of 160; 146; the 10-node medians).
C. KNOWN AND LEFT AS THEY ARE (recorded, not fixed)
  sequence_version is "unknown" in every output (the package does not expose it in either copy; sequence_file
  identifies the version); the tests of alloc_model score with the module's own bookkeeping (the reviewer's
  independent enumeration on 358 small instances found no disagreement); best-of-five policies on one random
  draw is slightly optimistic (reviewer: well under 0.3 points); the literature search script would cut a result
  set above 600 (OpenAlex) or 300 (arXiv) records, which did not happen in the run of 22 Dec (reviewer), and the
  code that made records_unique.csv is not in the folder.

2026-12-26 13:02 IST THE HALF-APPLIED LINK FIDELITY: RESULT of the controlled check (sim_check/out_fidfix_v100/, out_fidfix_v131/;
  16 episodes, all exit 0; same cases, seeds and settings as the regression runs, with --fix-encoding).
  Pairs counted, seed 42 / seed 43, WITHOUT the option -> WITH it:
     case                         1.0.0                        1.3.1
     A  one hop                   553 / 566 -> 553 / 566       553 / 566 -> 553 / 566
     E  two requests, 3 hops      407+414 / 418+423 -> same    407+414 / 418+423 -> same
     H  2 hops, requested 0.95    0 / 0 -> 0 / 0               140 / 147 -> 189 / 212
     J  4 hops, requested 0.85    0 / 0 -> 0 / 0               110 / 86  -> 168 / 169
  Z1 HELD: without purification the counts are identical, 8 of 8 comparisons. The reported fidelities are also
     identical (0.99; 0.8757), as expected, since they are bookkeeping from the tracked value.
  Z2 direction HELD, ranges CONTRADICTED on the high side: H 189 / 212 (I wrote 160-200), J 168 / 169 (120-165).
     With the real states made at the fidelity that is book-kept, purification delivers 35 to 44% more pairs in
     case H and 53 to 97% more in case J.
  Z3 HELD: 1.0.0 still counts nothing.
  WHAT THIS MEANS
   - Every purification count logged on 24 December (H, J, the three-arm tables, the Experiment B episode) was
     produced with link states at 0.85 and fidelities book-kept from 0.99. The counts are those of that mixed
     configuration. The mechanism finding (1.0.0 hands over purified pairs and does not count them; replacing
     one method reproduces 1.3.1 exactly) does not depend on it.
   - Results without purification do not move in these checks. That is evidence for the thesis's main results
     only by analogy: the check ran on my 8-router script, not on the thesis runner or its networks.
   - Fidelity in this simulator is a book-kept number in all these runs. It is not measured from the state.
  Also fixed now that no run is in progress: run_jobs.py and run_regression.py delete an earlier result file before
  a job starts and exit non-zero if any job fails.

2026-12-26 13:03 IST NEW CHECKSUM LIST protocol/MANIFEST_sha256_2026-12-26.txt written (every tracked file except itself and this log's later lines; the log is hashed as it stood just before this entry). The list of 24 Dec is kept unchanged. Plain-language note: notes/Code_Review_2026-12-26.md. Thesis side: chair report section 164, thesis run log entry of 26 Dec.

2026-12-26 13:20 IST GITHUB. On the author's word, this folder was pushed as a new private repository, dmanoja/GFR-followon (branch main, 16 commits, latest 0974f4b at the time of the push). Checked before the push: no PDF, no licensed export, no credential and no e-mail address among the tracked files; two open-source wheels and the raw OpenAlex / arXiv responses are tracked. env_sequence_1_3_1/site/ is ignored. The thesis repository dmanoja/GFR was brought level the same day (commit ae3d228: the k=4 support check of 20 December and the second reading order of 28 November). No run, no result changed.

2026-12-26 13:34 IST OUTSIDE REVIEW OF THE THESIS REPOSITORY (pasted by the author, no words of their own; a source-level review of dmanoja/GFR at ae3d228, nothing executed by that reviewer). Nine findings. I am checking each against the code and the stored data. One needs a run: finding 2 says the thesis's two-node link calibration (src/link_calibration.py) counts memories left ENTANGLED at Node_B, which the reviewer suspects is a leftover count and not the accepted count.
  WHAT I READ FIRST (no run): the calibration has an application at Node_A only. In 1.0.0 app/request_app.py lines 132-141 the application resets a memory to RAW only on the node where it is installed; node.py line 476 hands memories to an application only if the node has one. So Node_B never frees a memory in that episode, and with coherence_time -1 nothing expires. src/capture_findings.py lines 69-73: the five recorded points used memo_size 50, a window from 1.0 to 2.0 s, one seed (41, 28 and 5 of 50 at attenuation 5.0, 5.3, 6.0).
  PREDICTIONS, written before any run of sim_check/calib_check.py (thesis venv, sequence 1.0.0, my own script, two nodes):
   C1. With the application at Node_A only, the application's counter at Node_A equals the number of memories ENTANGLED at Node_B at the end, in every episode (difference 0).
   C2. With the calibration's own seeding, attenuation 5.0 / 5.3 / 6.0 and memo 50 give 41 / 28 / 5 of 50 again (same code path, same seeds); if not exactly, within 5 of 50.
   C3. The success probability of ONE generation attempt at attenuation 5.3 is below 0.01. My arithmetic: optical_channel.py line 115 gives a transmission of 10^(-5*5.3/10) = 0.0022 per half link, and the recorded 0.82 / 0.56 / 0.10 fit 1 - exp(-c * transmission^2) (0.81 / 0.56 / 0.15), which is the shape of many attempts each with a small chance. So 0.56 is the share of memory pairs formed within one second, not a per-attempt probability.
   C4. With reseeded replicates (5 seeds) at 5.3 the share varies by more than 0.05 between seeds (28 of 50 has a 95% Wilson interval of about 0.42 to 0.69).
   C5. With applications at both ends and low attenuation (3.0), the counter at Node_A exceeds memo_size (memories recycle), so that count is not a share of pairs.

2026-12-26 14:07 IST CALIBRATION CHECK, FIRST EPISODE OF 21 (sim_check/out_calib/a3_m50_one_orig.json; attenuation 3.0, 50 memories,
  application at Node_A only, the calibration's own seeding; 1,160 s CPU, 23 min wall).
    application counter at Node_A 50; ENTANGLED at Node_B at the end 50; ENTANGLED at Node_A at the end 0.
    attempts on the initiating side 70,672, of which 50 succeeded: 0.000707 per attempt.
  Against the predictions written above, as far as one episode goes:
    C1 HOLDS in this episode (50 = 50).
    C2, C4: not yet (those episodes are running).
    C3 (per-attempt success at 5.3 below 0.01): not yet measured at 5.3, but at 3.0, where the link is far better,
       it is already 0.0007. So "1.00" in the calibration table is a share of memory pairs filled in the window
       and nothing like a per-attempt probability.
    C5 (apps at both ends, counter above the memory size): not yet.
  Observation the predictions did not cover: with the application at one end only and no memory expiry, a
    two-node link cannot deliver more than memo_size pairs in a window, because nothing frees the memories at
    Node_B. The 50 successes equal the 50 memories. So the calibration's rate is capped at 1.00 by construction.
  ESTIMATE for the rest, with its basis: the 20 remaining episodes do not fill their memories, so they attempt for
    the whole one-second window. A stored thesis episode on a three-hop route with 10 memories took 2,709 s CPU
    (data/grid/er_20n_seed42/9-11/t2_0.01_memo10/9-0-1-11__seed42.json); scaled by memories times links (50
    against 30) that is about 75 min CPU each. Twelve run at a time, so roughly 2.5 hours of wall time in all.
    This is an estimate from one stored episode, not a measurement.
  The thesis-side work of the same day (four code corrections, the REINFORCE re-run) is in the thesis run log and
  chair report section 165; it is not follow-on work and is not repeated here.

2026-12-26 14:33 IST CALIBRATION CHECK, 4 OF 21 EPISODES (sim_check/out_calib/; application at Node_A only; 50 memories).
    tag                 app count A   ENTANGLED at B   share    attempts    per attempt   CPU s
    a3_m50_one_orig          50             50          1.00       70,672    7.1e-4        1,160
    a5_m50_one_orig          41             41          0.82    7,720,926    5.3e-6        2,601
    a5_m50_one_rs1           38             38          0.76    8,016,905    4.7e-6        2,638
    a5_m50_one_rs5           40             40          0.80    8,060,911    5.0e-6        2,665
  C1 holds in 4 of 4 so far. C2 holds at 5.0 (41 of 50, the recorded value, exactly). C3 is not yet measured at
  5.3; at 5.0 the per-attempt success is 5e-6, three orders of magnitude below the 0.01 I wrote as the bound.
  My CPU estimate (about 75 min an episode) was too high: these took 43 to 44 min. The other 17 are running.
  A second outside review (of thesis commit e860d32) asked that the completed record show, for each episode, both
  counts, the attenuation, how the nodes were seeded and the window; the result files already hold the first
  three, and the window is fixed at 1.0 to 2.0 s in calib_check.py.

2026-12-26 15:16 IST CALIBRATION CHECK COMPLETE: 21 of 21 episodes, no error in any log (sim_check/out_calib/; 50 memories; window
  1.0 to 2.0 s; "orig" = the calibration's own seeding, timeline seed 42 and node seeds from the JSON; "rsN" = every
  node, BSM node included, reseeded with N*100003 + index as src/surrogate.py does).
  ONE-ENDED (application at Node_A only): count at A / ENTANGLED at B / share of 50 / attempts / per attempt
    3.0 orig   50 / 50 / 1.00 /     70,672 / 7.1e-4
    5.0 orig   41 / 41 / 0.82 /  7,720,926 / 5.3e-6      rs1..5: 38, 33, 33, 33, 40  (0.66 to 0.80)
    5.3 orig   28 / 28 / 0.56 / 11,152,505 / 2.5e-6      rs1..5: 20, 24, 24, 27, 25  (0.40 to 0.54)
    6.0 orig    5 /  5 / 0.10 / 13,737,082 / 3.6e-7      rs1..5:  4,  5,  5,  2,  7  (0.04 to 0.14)
  BOTH ENDS (application at Node_A and Node_B), orig seeding:
    3.0        count at A 5,528; ENTANGLED at B at the end 0; 13,856,207 attempts; 4.0e-4 per attempt
    5.3        count at A    32; ENTANGLED at B at the end 0; 14,113,743 attempts; 2.3e-6 per attempt
  AGAINST THE PREDICTIONS (written 13:34, above):
    C1 HELD: the application's count at Node_A equals the ENTANGLED memories at Node_B in 19 of 19 one-ended
       episodes. The calibration's figure is not a leftover count; the outside review's finding 2 does not hold.
    C2 HELD exactly: 41, 28 and 5 of 50, the three recorded values.
    C3 HELD by a wide margin: 2.5e-6 per attempt at 5.3 (I wrote "below 0.01").
    C4 HELD: at 5.3 the five reseeded shares run from 0.40 to 0.54, a spread of 0.14 (I wrote "more than 0.05").
    C5 HELD: with applications at both ends at 3.0 the count is 5,528, far above the 50 memories.
  WHAT THE PREDICTIONS DID NOT COVER
   - All five reseeded replicates fall below the recorded single value at 5.0 (0.82) and at 5.3 (0.56). Pooled:
     5.0: 177/250 = 0.708 (95% Wilson 0.649 to 0.761); 5.3: 120/250 = 0.480 (0.419 to 0.542); 6.0: 23/250 = 0.092
     (0.062 to 0.134). The recorded points are each one episode of 50 memories (their own intervals: 0.69 to 0.90,
     0.42 to 0.69, 0.04 to 0.21), so each is compatible with the pooled value as a single draw, but both sat on
     the high side. If the pooled values replace the three middle points of the curve in src/topology_gen.py
     (same piecewise-linear interpolation), the attenuations chosen for nominal targets of 0.3 / 0.5 / 0.7
     correspond to shares of about 0.26 / 0.43 / 0.60. Five replicates a point and an interpolation: an estimate.
   - With an application at both ends, memories are freed and reused, so the count is a throughput (5,528 pairs
     in one second at 3.0), not a share. The one-ended count is capped at the memory size.
   - Per-attempt success falls with attenuation roughly as the square of the half-link transmission:
     5.0 -> 5.3 by a factor 1.9 (10^0.3 = 2.0); 5.3 -> 6.0 by 6.4 (10^0.7 = 5.0).
  COST: 2,167 to 3,435 CPU-seconds an episode at 5.0 to 6.0 (my estimate of about 75 minutes was too high by
  roughly half); about 1 h 40 min of wall time for the batch.
  NOT COMMITTED: calib_check.py, jobs_calib.txt, out_calib/ and today's lines of this log are in the working tree
  only; no commit of this folder was asked for after 0543850.

2026-12-30 11:05 IST STATE-FIDELITY CHECK ON THE THESIS RUNNER: PREDICTIONS, written before any run. Asked for by the author on
  30 December ("close the open checks"). Script sim_check/state_fidelity_check.py; output sim_check/out_statefid/.
  Two stored thesis episodes, each run twice through surrogate.run_episode_on with the stored arguments (as the
  thesis runs it; and with the link-fidelity value also written to the copy used to build states):
    E1 data/grid/er_20n_seed55_deg8/0-12/t2_0.1_memo10_swap0.98/0-8-15-12__seed49.json (stored: 2 pairs, 0.9318751596)
    E2 data/grid/ws_20n_seed42/5-8/t2_0.1_memo10/5-6-8__seed63.json (stored: 6 pairs, 0.931095)
  One episode was named to the author; a second, on the other network behind the main results, is added at my own
  choice because it costs no extra wall-clock time. Cost basis: stored cpu_s 1,975 s and 1,298 s, so about
  1.8 CPU-hours for the four runs, about 35 minutes of wall-clock time in parallel.
  S1. The as-is run reproduces the stored record exactly (pairs, fidelity, latency) in both episodes.
  S2. As-is, every state is built with the value 0.85; with the correction, 0.99. The share of link pairs given the
      intended Bell state should be near those values (the count of pairs built is not known in advance, so the
      share will be noisy).
  S3. The corrected run gives the same pairs, fidelity and latency as the as-is run, in both episodes. Mechanism:
      no purification on these routes (0.9319 and 0.9311 against a request of 0.85); the state-building call draws
      one random number whatever the value (numpy Generator.choice with p, as I understand it: one uniform draw;
      not re-verified in numpy's source), and a swap draws one number for its measurement whatever the state.
      If S3 fails, the state does enter the main results and section 164's "no reason to think" is wrong.

2026-12-30 11:24 IST STATE-FIDELITY CHECK ON THE THESIS RUNNER: RESULT (sim_check/out_statefid/, four files; no errors).
  E1 dense network, route 0-8-15-12, seed 49: as-is 2 pairs, fidelity 0.9318751596, first delivery 0.65496056251 s;
     corrected: the same three values. 6,620 link-pair states built in each run; value given 0.85 in all 6,620 as-is
     (5,653 got the intended Bell state, 0.854) and 0.99 in all 6,620 corrected (6,559, 0.991).
  E2 small world, route 5-6-8, seed 63: as-is 6 pairs, 0.931095, 0.36780393751 s; corrected: the same. 5,572 states
     built; 0.85 as-is (4,739 intended, 0.851); 0.99 corrected (5,514, 0.990). Formalism: ket vector in all four.
  S1 HELD: both as-is runs equal the stored record in pairs, fidelity and latency, digit for digit.
  S2 HELD: 0.85 as-is, 0.99 corrected, shares 0.854/0.851 and 0.991/0.990.
  S3 HELD: corrected equals as-is in both episodes.
  My cost estimate was too high: 1,051 and 787 CPU-s an episode against the stored 1,975 and 1,298 (the stored runs
  shared the machine with many others). Limits: two episodes, two routes (three hops and two hops), one seed each;
  no purification on either; the storage-decay runner (bds_screen) not examined.

2026-12-30 11:27 IST COMMIT AND PUSH on the author's word ("yes, commit and push to the follow-on repository"): calibration check
  (26 Dec) and state-fidelity check (30 Dec), with their outputs, the index and this log, to the private repository
  dmanoja/GFR-followon.

2026-12-30 13:21 IST SOLVER EVIDENCE FOR THE THESIS RECORD (no simulation; stored tables only). An outside register lists the
  Experiment 3 and weighted-share solver checks as archived in commit 46fd575. They are not: both were run inline on
  30 Dec and only their results were written down (chair report 167.5, 168.1). Script sim_check/lp_reference_check.py
  now repeats them and keeps the commands, versions, statuses, residuals and an optimality certificate that does not
  rest on the solver's own success flag (a dual-feasible point whose bound equals the primal value).
  PREDICTION (before the run): P1 Experiment 3 values 0.199064426 and 0.291902980 by both methods; P2 weighted values
  0.221534, 0.210815, 0.217842; P3 primal value and dual bound agree to 1e-8 in every program; P4 no whole-percent
  cell of the 100 changes.

2026-12-30 13:22 IST SOLVER EVIDENCE: RESULT (sim_check/out_lp/lp_reference_check.json and log.txt). P1 HELD: 0.199064426 and
  0.291902980 by dual simplex and by interior point, status 0. P2 HELD: 0.221533987, 0.210814601, 0.217841754.
  P3 HELD: dual bound minus primal value at most 1.7e-16 in all ten solutions; largest constraint violation 2.8e-17.
  P4 HELD: 0 of 100 cells change as a whole percentage (7 in the third decimal, all on the random graph).
  The best sets of three and four routes are pairwise link-disjoint, so their values also follow from the closed form.
  Versions and file digests are in the JSON. Not committed (no word from the author yet).

2026-12-30 13:30 IST COMMIT AND PUSH on the author's word ("yes, commit and push to the follow-on repository"): the solver-evidence
  script, its output, the index and this log, to the private repository dmanoja/GFR-followon.

2026-12-30 13:45 IST SAMPLER FINAL-DRAWS-ONLY RUN: PROTOCOL AND PREDICTIONS, written before any run.
  AUTHORITY. The author lifted the no-training ruling for this run on 30 Dec ("yes, run the 40 sampler trainings").
  QUESTION. Scored on its final 4,096 draws alone, does the portfolio sampler still find the reference value, and how
    does that compare with REINFORCE scored the same way?
  FOUND IN THE RECORD FIRST (I had told the author these scores were never stored; that was wrong at the level of
    totals). Before the scoring change of 25 Oct the sampler WAS scored on final draws only, and those files are kept:
    data/enumfree_dense_postfix.csv (25 Oct 15:17) and exp_enumfree_postfix.log: 3 routes 10/10, mean = best =
    0.2022816286349308; 4 routes 10/10, mean = best = 0.21006169127473584; 5 routes mean = best = 0.21472972885861888;
    6 routes mean 0.1998172366722631, best 0.21395172259463835. With training credit (enumfree_dense_symmetric.csv,
    25 Oct 18:40) mean = best at all four sizes. Thesis run log, entry of 25 Oct: "the GFlowNet reported only the best
    of its final samples". Those files predate the repository (first commit 28 Nov), so they carry no code identity
    and no per-seed values; where mean = best exactly, every seed is implied equal.
  DESIGN. Thesis code unchanged and not edited: enumfree.train_tracking_best then portfolio_gfn.sample_portfolios,
    called in the order enumfree.run_gfn calls them (same random stream). Table er_20n_seed55_deg8/0-12/
    t2_0.1_memo10_swap0.98, 140 routes, lam 100; 12,000 iterations x batch 64; 4,096 final draws at epsilon 0; seeds
    0-9; k = 3, 4, 5, 6; one torch thread a run (as the REINFORCE re-run). Script sim_check/sampler_final_only.py;
    one JSON a run in sim_check/out_sampler_final/. Three scores kept apart: final (PRIMARY), training best
    (diagnostic), larger of the two (reproduction check only).
  ORDER AND GATE. (1) seed 0 at each k (pilots; they count). (2) seeds 1-9 at k = 3, 4. (3) GATE: every run's larger-
    of-two score must equal the stored value of enumfree_dense_symmetric.csv to 1e-12. If any differs: stop, report,
    change nothing. (4) seeds 1-9 at k = 5, 6; the same check applies there (stored mean = best, so each seed is
    implied). No run is replaced or dropped.
  COMPARISON, FIXED NOW. REINFORCE figures are those already stored (data/reinforce_evalprotocol_2026-12-26.csv):
    primary = row-wise exploration, final draws at epsilon 0.0 (hits 2, 5, 4, 8 of 10); also shown = batch exploration
    at 0.0 (3, 4, 0, 9) and both at 0.1. Hit = final score within 1e-9 of the reference. Fisher exact test, two-sided,
    one per k, never pooled; not a paired test (a seed sets each method's own random start, the table is shared).
    k = 3, 4 are the result (certified optimum); k = 5, 6 are descriptive (reference = best value on record).
  PREDICTIONS.
    R1 every one of the 40 larger-of-two scores equals the stored value for its k (gate passes).
    R2 mean count of near-optimal portfolios among final draws: 2.0, 5.0, 6.5, 7.4 (stored log).
    F1 final-only hits: 10 of 10 at k = 3; 10 of 10 at k = 4; 10 of 10 at k = 5; between 1 and 4 of 10 at k = 6, with
       mean final score 0.1998 there (the 25 Oct final-only file).
    F2 final-only is below the larger-of-two score only at k = 6.
    C1 against REINFORCE on final draws (row-wise, 0.0): sampler ahead at k = 3, 4 and 5; REINFORCE ahead at k = 6.
    WHAT WOULD CONTRADICT ME: any gate failure (the stored results do not reproduce under today's code); final-only
    below 10 of 10 at k = 3 or 4 (then the 25 Oct file was not final-only scoring, or the code has moved).
    IF C1 HOLDS, the correction drafted for the chair ("difference not established") is true only of the scoring that
    credits both methods with training; on final draws the sampler would be ahead at three and four routes.
  COST. Not known for the sampler; the pilots measure it. Only basis so far: REINFORCE at 62.5 s a training.

2026-12-30 13:50 IST SAMPLER FINAL-DRAWS-ONLY RUN: RESULT (sim_check/out_sampler_final/, 40 JSON, four logs, summary.csv; thesis
  commit 42ce400; no run failed, none replaced). Pilots 13:45-13:46, k=3,4 13:46-13:47, gate, k=5,6 13:47-13:48.
  R1 HELD: larger-of-two score equals the stored value in 40 of 40 runs (gate PASS at 20, and at 40).
  R2 HELD: mean near-optimal among final draws 2.0, 5.0, 6.5, 7.4.
  F1 HELD: final-only hits 10, 10, 10 of 10 at k = 3, 4, 5; 1 of 10 at k = 6 (seed 2), mean final score
     0.1998172366722631 there, equal to the 25 Oct final-only file to the last digit.
  F2 HELD: final below larger-of-two only at k = 6 (nine of ten runs).
  C1 HELD: against REINFORCE final draws, row-wise, epsilon 0.0 (2, 5, 4, 8 of 10): Fisher two-sided p = 0.0007,
     0.033, 0.011, 0.0055; the sampler ahead at 3, 4, 5 and REINFORCE ahead at 6. Against the stored REINFORCE
     (batch, 0.1: 4, 5, 1, 9): p = 0.011, 0.033, 0.0001, 0.0011, same directions.
  NOT PREDICTED, SEEN: share of the 4,096 final draws that land on the reference set falls fast with size: mean 799,
     204, 9.8 and 0.1 draws at k = 3, 4, 5, 6. The trained sampler keeps most of its draws elsewhere.
  COST, MEASURED: 18.6, 25.5, 32.8, 40.6 s a training at k = 3, 4, 5, 6 (one thread); 1,175 CPU-s in all; about three
     minutes of wall time. My only prior basis (REINFORCE 62.5 s) was about twice too high.
  WHAT IT MEANS. The manuscript's "ten of ten against four and five" is, in numbers, a final-draws comparison on both
     sides: the sampler's ten and ten do not depend on the training credit at three and four routes. My statement of
     26 Dec that the like-for-like figures are "seven and seven" described one of two consistent scoring rules only.

2026-12-30 13:51 IST COMMIT AND PUSH on the author's word ("yes, commit and push to the follow-on repository"): the sampler
  final-draws script, its 40 result files, logs and summary, the index and this log, to the private repository
  dmanoja/GFR-followon.

2026-12-30 14:50 IST THESIS-SIDE RE-ANALYSIS kept here (not follow-on science): Experiment 3 under fixed hash seeds.
  Commands, from GFR_Implementation/src, for h in 0 1 2:
    PYTHONHASHSEED=$h ../.venv/bin/python tournament.py --pool ../data/grid/er_20n_seed42/9-11/t2_0.1_memo10_swap0.98 --out ../followon/sim_check/out_hashseed/tournament_er_hash$h.csv
    PYTHONHASHSEED=$h ../.venv/bin/python tournament.py --pool ../data/grid/ws_20n_seed42/5-8/t2_0.1_memo10_swap0.98 --out ../followon/sim_check/out_hashseed/tournament_ws_hash$h.csv
  then .venv/bin/python followon/sim_check/tournament_hashseed_check.py > followon/sim_check/out_hashseed/compare.txt
  Prediction and result are in the thesis run log (same date); write-up in chair report section 171.3. NOT committed.

2026-12-30 15:05 IST COMMIT AND PUSH on the author's word ("yes, add both to the chair note, commit and push"): the Experiment 3
  hash-seed comparison script, its six re-run files, logs and compare.txt, the index and this log, to the private
  repository dmanoja/GFR-followon.

2026-12-30 15:47 IST sim_check/out_hashseed extended: tournament_{er,ws}_hash{3..9}.csv and logs (thesis src/tournament.py, unchanged, stored
  episodes, PYTHONHASHSEED 3..9). Pooled with 0..2 = 100 runs per cell. 0 of 2,000 sampler runs above the shortest-path rule
  on either network. Details and the prediction U1-U3 (all held): thesis run log, same date; chair report section 172.
  NOT committed. Correction: "CPU-s" in the 30 Dec entry on the 40 sampler trainings is elapsed wall time.
  Note: this repository is PUBLIC as of today's check (gh repo view); earlier entries here call it private.

2027-01-01 17:38 IST THESIS SUPPLEMENT FROZEN on the author's word ("add a checksum list for the 30 and 31 December outputs to the
  follow-on repository, commit it and tag it"). protocol/MANIFEST_sha256_2027-01-01.txt lists the SHA-256 of every tracked
  file except itself; protocol/THESIS_SUPPLEMENT_MAP_2027-01-01.md maps the five output sets (out_calib, out_statefid,
  out_lp, out_sampler_final, out_hashseed) to Table 4, Table 5 and Table 7 of the working draft of 1 January 2027.
  Tag: thesis-supplement-2027-01-01. No run, no output changed. NOT pushed: the author asked for commit and tag only.
  The repository was PUBLIC at the check of 1 January 2027.

2027-01-01 21:33 IST THESIS SUPPLEMENT, DQN COMPARISON: PROTOCOL FROZEN AND COMMITTED BEFORE ANY CODE.
  Owed from earlier today: commit 312c497 and tag thesis-supplement-2027-01-01 were PUSHED on 1 January 2027 on the author's word.
  protocol/Thesis_Supplement_DQN_Comparison_PreSpecification_2027-01-01.md, frozen 2027-01-01 21:27 IST on the author's word
  ("yes, accept the reward and the settings search, freeze the protocol").
  SHA-256 539442a5d982e60d4c41b25d5714780dc95f30643dcc3949ed61879c1150e1de
  The two drafts are committed beside it. At this commit no DQN code exists, nothing has been trained, and no method has been
  scored on held-out episodes. The author lifted the no-further-training ruling for this supplement only ("lift the ruling for
  the DQN supplement"): DQN code, unit tests, the settings search of section 5.2, and the one supplementary run.
  This log is a tracked file, so the manifest of 1 January (MANIFEST_sha256_2027-01-01.txt) no longer matches it; a new dated
  manifest follows with the outputs. Thesis run log and chair report sections 179 to 182 hold the reasoning.

2027-01-01 21:44 IST DQN SUPPLEMENT: CODE, TESTS AND ANALYSIS WRITTEN; NOTHING RUN ON STORED EPISODES YET.
  30 of 30 tests pass; six planted defects caught; agreement with the original functions on 550 comparisons.
  Implementation record: protocol/Thesis_Supplement_DQN_Comparison_Addendum_1_2027-01-01.md. SHA-256 before the search and the run:
  e901563e2f1585442ba6529541bb40e919c622f8129331d41543f05286668e36  sim_check/dqn_supplement.py
  93ab0f19f0b9d4c3bf1b884b81d9f7156256eac8859665c672a4cb0f8266590c  sim_check/test_dqn_supplement.py
  be73e1d035bc84931ba4c871106a1cb4ef32830b4ad404743c76d6585d54966f  sim_check/dqn_supplement_analysis.py
  205e026472ac0e3fcf7fbcdfa45dba9f679e42623a9829a75aa104845ef9a79f  protocol/Thesis_Supplement_DQN_Comparison_Addendum_1_2027-01-01.md

2027-01-01 21:48 IST DQN SUPPLEMENT: SETTINGS SEARCH, THE ONE RUN, ANALYSIS. RESULT RECORDED.
  Search (21:44, 30 s, six processes): chosen learning rate 0.001, 1 gradient step, discount 0.99 (mean 0.4368;
  eight means 0.3642, 0.3594, 0.4368, 0.4284, 0.3819, 0.3744, 0.4042, 0.4170). Prediction (four steps best) did NOT hold; discount mattered little (held).
  Run (21:44:57 to 21:45:04, 6 s): 2,200 rows = 4 partitions x 5 budgets x 10 algorithm seeds x 11 methods. One run; nothing re-run.
  Code hashes at the run equal those logged above (dqn_supplement.py e901563e..., analysis be73e1d0...).
  PRIMARY ENDPOINT (WS-30, budget 200, held-out seeds 52 to 61): sampler setting 10 0.5194, DQN 0.5423,
  gain -4.2%, 95% interval -19.0% to +14.8%, p = 0.53, d = -0.18. None of the three H1 conditions reached.
  Swapped split: gain -1.9%, -7.1% to +10.5%. Shortest-path rule 0.5838, above every learned method.
  Against the best learned baseline by training score (epsilon-greedy): gain +0.1%, -6.5% to +18.4%; d 1.01 is arithmetic
  only (spread over algorithm seeds close to zero).
  Budgets 10 and 25: gain +244.2% and +118.8% over a DQN that has barely trained; simpler methods above both.
  ER-20 at 200: -15.2% (-31.9% to +18.9%). ER-67 at 200: -12.2%, no interval claimed.
  Predictions: 1, 5, 6 held; 2 and 4 did not hold in full; 3 did not hold. H1 and H4 keep their recorded status.
  Result note: notes/Thesis_Supplement_DQN_Comparison_Result_2027-01-01.md. Chair report section 183.
2027-01-01 21:48 IST NEW CHECKSUM LIST protocol/MANIFEST_sha256_2027-01-01_dqn_supplement.txt: the files of the DQN supplement, the index, and this log as it stood just before this entry.
2027-01-01 21:48 IST The checksum list was rewritten after three wording corrections to the result note (a p-value shown as 0.00 now 0.0002; a caution on the interval; one sentence on the worst-failure value). No output file changed. The list holds this log as it stood just before this line.
2027-01-02 07:56 IST COMMIT AND PUSH of the DQN supplement on the author's word ("yes, commit and push to the follow-on repository"): code, tests, analysis script, outputs, implementation record, result note, checksum list, index and this log. The protocol was already in the repository (ab50cbd), pushed before any code existed.
