# Validation of an outside assessment of the follow-on folder

**Written 24 December 2026** by the AI assistant, at the author's request ("Do you align with the sequence of
steps provided here and two places where there is strong recommendation to proceed? ... validate each and every
step"). I do not know who or what produced the assessment. It saw only the top-level files of the folder; it
did not see `protocol/`, `step3/`, `sim_check/`, or the critical-review note of 24 December. Its text is two
drafts joined together (it counts 11 files, then 12). It refers to "Rev6"; the current manuscript is revision 7.

## 1. Verdict in two lines

I agree with the order of work and with its rule that no GFlowNet is built before a gate is passed.
Of its two strong recommendations I agree fully with one (replay the joint-planning result in the simulator)
and only in part with the other (the stochastic finite-window problem is worth a cheap test, but I do not expect
it to leave room).

## 2. Its outside claims, checked at source

| Claim | Check | Result |
|---|---|---|
| SeQUeNCe v1.3.1 of 17 October 2026 fixes "Include identity in reservation equality" | Project changelog on GitHub; PyPI release history | **Confirmed.** Installed here: 1.0.0 |
| v1.3.0 fixes request applications and purified pairs | Same changelog | **Confirmed**: "Fix request_app to handle purified pairs"; also a memory-reset fix |
| Mishra and Cheong, *Physical Review A*, 15 October 2026, stochastic multipath routing | Crossref record; arXiv abstract | **Confirmed.** Abstract read only. Volume 114, issue 4 |
| Chakraborty et al.: polynomial-time linear program for many pairs under a fidelity floor | Our verified reading note (paper 4); Crossref | **Confirmed**, with its assumptions: long-run average rates, no chance except the swap |
| RELiQ is a published state-conditioned learned router | Our verified note (paper 3) | **Consistent.** Its year and venue are still on our list to check |
| Choi, 8 December 2026: classical methods exact when costs add up; the GFlowNet's edge is computational | Our verified note (paper 11) | **Confirmed** as we read it; a preprint |
| Ni and Ho: the integer program saw no success probabilities | Our verified note (paper 1) | **Confirmed** |

## 3. Its figures from our folder

| It says | Our file says | Verdict |
|---|---|---|
| Relax-and-round "within approximately 1.5%" | 0 to 1.3% (median by setting) in the static test; about 1.5% in the large timing test; worst single instance 7.2% | Right, but it merges two tests and omits the worst case |
| First come, first served leaves 17 to 37%; joint planning gains 20 to 49% | Same (`step3/out/analysis_step3.txt`, `business/break_even_table.csv`) | Right |
| Median headroom 0 to 0.99% | 0.0 to 0.0099 in the table | Right |
| 200 episodes cost about 80 CPU-hours | Step 4 note: yes, and it calls this a floor measured on easy links | Right |
| Small changing-network case: 27 or 159 states, reserve rule within 0.26% | Same | Right |
| Protocol, seeds and checksums "not accessible" | They exist on disk; all 123 files matched the manifest on 24 December | A limit of what it was shown, not a gap in the folder |

## 4. The sequence, step by step

| Step | Do I agree? | Why, and what I would add |
|---|---|---|
| 0. Recover all files; version control | **Yes** | The files are there. Version control needs the author's word. An independent human check is still missing |
| 1. Regression tests on v1.3.1, with applications on both ends | **Yes, before any further simulator work** | The changelog says nothing about the destination application, so that must be read in the new source. v1.3.0 changes the programming interface, so scripts may need porting. Thesis results stay on 1.0.0. Installing a new version is a download and needs the author's go-ahead; use a separate environment |
| 2. Revalidate the relax-and-round and joint-planning result: more seeds, simulator replay | **Yes. This is the best-supported next step** | The effect is large (20 to 49% in the model) and easy-link noise is small (553 against 566 pairs on two seeds), at about 0.14 CPU-hour per episode. It must be pre-specified on fresh instances because the method was added after seeing results. Include first come, first served with fallback and the greedy rule, not only the weakest rule |
| 3. Small stochastic finite-window classical test | **Yes as a test; no as "the best opportunity"** | See section 5 |
| 4. Changing network with a tighter bound and larger topologies | **Yes** | Theory gives a prior that reserve rules stay near-optimal in large loss networks (Kelly, 1991; record checked, content from my memory) |
| 5. Build a GFlowNet only if a pre-specified gate is passed | **Yes** | The gate's numbers must first be derived from ceiling, noise and relevance. The assessment still leans on my unsourced 10% |

One change of order I would make: the abstract part of step 3 needs no simulator and costs hours, not weeks. It
can run alongside step 1, because it decides whether any learner question exists at all.

## 5. The two strong recommendations

**(a) "Strongest immediate operational value": joint capacity planning and admission. I agree, with one caveat.**
It matches the pattern in the note of 24 December: tens of percent sit in coordination and design. The caveat is
novelty. The assessment itself says the static multi-customer problem "is already well covered by classical
optimization" (Chakraborty et al., 2020), and memory placement has been optimised in this simulator already
(Prielinger et al., 2025). So the contribution would be a measured size of the coordination gain and its
meaning for an operator, not a new method. "Standalone paper" is not something I can promise.

**(b) "Best research opportunity": stochastic, finite-window, multi-customer scheduling. I agree in part.**
- It is right that step 3 of the follow-on did not cover chance, and right that the classical test comes first.
- It also exposes an error of scope in my own note of 24 December. I downgraded this candidate using a result
  for one chain (Iñesta et al., 2023). That result limits the swap-and-discard policy along a route. It does not
  limit the choice among competing customers.
- For that choice the only number on file is 3 to 5 points for learners over an integer program that was given
  no success probabilities (Ni and Ho). Their own remark is that the lead may vanish once it is given them.
- Telling 3 to 5 points apart at success rates near 0.9 needs roughly 900 to 2,400 requests per arm (my
  calculation, two-sample proportions, 90% power).
- In SeQUeNCe 1.0.0 swaps always succeed, purification is inactive, and a booking is fixed for its window. A
  controller that reacts inside the window needs changes to the booking protocol, or a move to an abstract model.
- My expectation, which is a judgement: the classical test will close most of the gap.

## 6. Its critique of gate condition (d)

**It is correct.** The recursion in `step3/check_reward_structure.py` finds the best route per hop count. It
says nothing about sampling routes in proportion to reward. I tested the missing piece today: with at most 3
hops, a pair has at most 47 routes on a 20-node graph and at most 23 on 1,000-node graphs (900 pairs each), so
the exact distribution is obtained by listing every route. That closes single-route sampling. It does not close
distributions over joint plans for several customers, which is the narrower GFlowNet opening the assessment
names, and I agree that one stays conditional. The thesis record also bears on it: reward-proportional spread
lost to a simple rule (regime 2), and equal weights did as well as the sampler's mixture (regime 11).

## 7. What the assessment does not have

- The noise floor of the simulator in the thesis regime (a 10% claim needs about 900 to 1,900 episodes per arm).
- That all thesis runs used 10 memories, which narrows the destination-application check to the 1.0 s runs.
- The memory-placement direction and its published baseline.
- That the gate's own thresholds are unsourced.

## 8. Its administrative point

It asks whether the practitioner panel promised in the approved proposal is still owed to the dissertation.
That is a fair question for the chair and is already Decision 1 in the chair note of 26 November.
