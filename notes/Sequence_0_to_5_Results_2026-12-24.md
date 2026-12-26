# The sequence of six steps: what was done and what came out

> **Read with `notes/Code_Review_2026-12-26.md`.** A code review on 26 December corrected five statements in this
> note (the 26.44% figure, the 20-node and 10-node bound figures, the case C wording) and found that the purification
> counts in step 1 were produced with link states at 0.85. The text below is left as written on 24 December.

Written 24 December 2026. Follow-on study, **outside the dissertation**. Everything here was produced by an AI
assistant; no other person has checked the scripts. Every figure below is read from `FollowOn_Run_Log.md` or from
the output file named beside it. The log also holds what I expected before each run and whether it held.

The author asked on 24 December: "So can you start with the sequence mentioned one after the other ?" The sequence
came from an outside assessment. Four further outside reviews were pasted during the day; what each one changed is
in section 8.

## The short answer

1. **No GFlowNet was built, and none is justified by today's evidence.** Wherever an exact best answer could be
   computed, a simple classical method was already within about 1.3% of it at the median.
2. **The simulator finding of the day matters to the thesis record.** In SeQUeNCe 1.0.0 the application does not
   count a pair that has been purified. One stored episode of the September "purification" experiment was traced
   again and shows exactly this.
3. **The planning model is only roughly right about the simulator.** It holds for requests of 3 to 5 memories and
   overstates requests of 1 or 2.

## Step 0. Records under version control

- A local git repository now holds the follow-on folder. It has no remote and nothing was pushed. The thesis
  repository was not touched.
- `protocol/MANIFEST_sha256_2026-12-24.txt` lists a checksum for 264 files.
- `protocol/PROVENANCE_2026-12-24.md` says what can and cannot be shown about the 22 December files:
  123 files were in a 22 December checksum list and 122 are identical today; the other one is the index, which
  gained two dated lines. For 139 other files of 22 December there is no earlier checksum, so their content on
  that day cannot be verified. File dates are supporting information and not checksum evidence.

## Step 1. The simulator on version 1.3.1

The newer version was unpacked into `env_sequence_1_3_1/` (two files downloaded from PyPI with the author's
permission). The thesis environment still holds 1.0.0 and was not changed.

The same script, settings and seeds (42 and 43) were run on both versions. Pairs counted, seed 42 / seed 43:

| Case | 1.0.0 | 1.3.1 |
|---|---|---|
| A. One request, application at both ends | 553 / 566 | the same |
| B. One request, application at the start only | 50 / 49 | the same |
| C. Two requests for the same pair on two paths, no offset | 372 + 0 / 372 + 0 | 423 + 390 / 446 + 372 |
| D. The same with a small time offset | 423 + 390 / 446 + 372 | the same |
| E, F, G. Other two-request cases | identical on both | |
| H. Two hops, requested fidelity 0.95 | 0 / 0 | 140 / 147 at 0.9508 |
| J. Four hops, requested fidelity 0.85 | 0 / 0 | 110 / 86 at 0.8603 |
| K. Two identical requests on the same path, no offset | 473 + 0 / 495 + 0 | 431 + 431 / 417 + 442 |
| L. The same with the offset | 431 + 431 / 417 + 442 | the same |
| M. As B, coherence time halved to 0.05 s | 89 / 91 | the same |

What this shows:

- **The destination application is still needed on 1.3.1** (cases A and B). The thesis runner has an application
  at one end only, as noted on 22 December.
- **The same-pair collision is gone on 1.3.1** (cases C and K). On 1.0.0 the second identical request delivers
  nothing unless the two are offset in time.
- **Purified pairs are counted on 1.3.1 and not on 1.0.0** (cases H and J). This is the important one; see below.
- Not explained, and recorded as such: in case K on 1.0.0 the surviving request delivers more than one request
  alone (473 / 495 against 423 / 446), while in case C it delivers less (372). In case M the count rose to about
  90 and not to the 100 I expected.

### The purified-pair difference, traced

Files: `sim_check/out_trace2_v100/`, `sim_check/out_trace2_v131/` (seed 42).

| | 1.0.0 | 1.0.0 with the one method replaced | 1.3.1 |
|---|---|---|---|
| Two hops: counted | 0 | 140 | 140 |
| Two hops: handed to the application | 36 | 140 | 140 |
| Four hops: counted | 0 | 110 | 110 |
| Four hops: handed to the application | 37 | 110 | 110 |

In plain words: both versions purify the finished end-to-end pair when it is below the requested fidelity
(0.9311 to 0.9508; 0.8236 to 0.8603). Version 1.0.0 then ignores the purified pair, because its application
accepts only a memory whose state is called ENTANGLED. It also does not release that memory, which is why fewer
pairs follow. When that one method is replaced at run time by the 1.3.1 logic, version 1.0.0 gives the 1.3.1
result exactly: the same counts, the same times to the picosecond, the same activity of every protocol at every
node.

Limits: one seed, two cases.

### One episode of the thesis's Experiment B

The author approved this one episode ("yes, trace one Experiment B episode"). Files:
`sim_check/out_trace_expB_v100/`, `sim_check/out_trace_expB_v131/`. Thesis-side record: chair report section 163
and a dated entry in the thesis run log.

| | 1.0.0 | 1.3.1 |
|---|---|---|
| Pairs accepted | 0, as stored on 19 September | 1, at 0.8603 |
| Handed to the application | 2 purified pairs at 0.8603, neither counted | 1, counted |

The explanation written on 19 September ("purification acts on each link and never fires") is wrong for this
episode. It does not show how many of the 50 episodes would have delivered, and one pair in a second is not
evidence that purification is useful.

**How far it reaches:** of the 5,116 stored episodes, 60 are on routes below the requested fidelity, and they are
the 60 of Experiment B. The other 5,056 are not touched. (End-to-end fidelity was reconstructed by formula; the
method and its cross-check are in the log and in chair report section 163.3.)

## Step 2. The planning result, checked again

**Part A, 3,600 new instances** (`step3/out/confirm_static.csv`). All six criteria fixed beforehand held.

| | Result |
|---|---|
| Relax and round, below the proven optimum | 1.34% at the largest setting median; 9.15% in the worst instance |
| First come, first served, below the optimum | 16.1% to 39.9% at the median, in the 20 settings that qualified |
| Optimum above first come (equal weights) | 19.8% to 50.0% |

**Part B, replay in the simulator** (`sim_check/out_replay/`, 23 plans of four hand-built instances, two seeds).

| Instance | First come | Exact plan | Gain, simulated | Gain, model |
|---|---|---|---|---|
| I1 | 853.2 | 1,251.5 | +46.7% | +50.0% |
| I2 | 436.5 | 835.0 | +91.3% | +100.0% |
| I3 | 935.8 | 1,157.5 | +23.7% | +22.6% |
| I4 | 458.4 | 518.5 | +13.1% | +26.0% |

- The exact plan beats first come in the simulator in all four.
- Requests of 1 or 2 memories deliver 7% to 43% less per memory than a 5-memory request. A plan that relies on
  them falls short: the fairest-shares plan of I4 simulated 19.1% under the model and below the best first-come
  order.
- The replay cannot compare relax-and-round with the exact plan, because in all four instances they are the same
  plan.
- Of my five expectations, two held, one held in part, two were contradicted (details in the log).

## Step 3. Chance and a short window

`step3_stochastic/out/stoch_headroom.csv`, 720 small instances, solved exactly.

- Re-planning every slot is within **0.10%** of the exact optimum at the largest setting median; **4.47%** in the
  worst instance.
- A plan held for the whole window is up to 8.70% below at the median; a plan that ignores chance, up to 26.44%.
- A second, separately written program agrees with the optimum on all 720 instances
  (`step3_stochastic/independent_check/`). It also showed that the re-planner's value depends on how ties are
  broken in 49 instances; the headline does not change.
- **Gate not passed.** The room is taken by a simple classical method.

## Step 4. A network whose requests come and go

`step4_dynamic/out/`.

- At 20 nodes the best policy is 0.6% to 10.7% below an **upper bound**, and 5% or more in 11 of 16 settings.
  That is distance to a bound, not to the optimum.
- At 10 nodes, where the optimum can be computed exactly (30 instances), the same policy is 0.09% to 0.77% below
  it at the median, 3.13% in the worst instance. The bound itself is 4.4% to 8.0% above the optimum at the median.
- So most of the 20-node gap is probably the bound being loose. That is an inference from the smaller size, not a
  measurement at 20 nodes.

## Step 5. The gate

- **Gate A** (room of at least 5% against a proven optimum, not taken by a simple classical method): **not
  passed** anywhere.
- **Gate B** (`protocol/Step5_Gate_B_v2_Build_and_Evidence_2026-12-24.md`), for sizes where no optimum can be
  computed: not passed for the 20-node changing network; not evaluated for the chance-and-window problem with
  more customers.
- No learner was built or trained.
- The 5% figure is mine. It is what about 900 requests per arm can detect; it does not come from practice.

## 6. Corrections I made to my own statements today

- "In every problem tested, a classical method is within about 1% of a proven optimum" was too broad. There is no
  proven optimum at 20 nodes.
- "Only the index differs" was true only for the 123 files that had an earlier checksum.
- "The versions differ only at the counting line" claimed more than had been observed when I wrote it. The
  three-arm test has since shown it for two cases at one seed.
- I named the wrong source file for the default swap quality and corrected it in the log.
- My own reserve rule in step 4 did worse than plain first come with fallback. That is a fault in how I
  generalised the rule and says nothing about reservation in general.

## 7. What is still open

- Whether sections 35.3 and 35.4 of the chair report, and the thesis evidence register, get a qualifier. This is
  the author's and the chair's decision. I have not touched revision 7 or the register.
- Whether Experiment B should be run again in full. I have not proposed it and it is outside the November ruling.
- The same-path oddities on 1.0.0 (case K) and the count in case M.
- An independent check of the scripts by a person.
- The decisions already waiting since 22 December (the problem choice of step 4, the panel, the author's own
  reading of the papers).

## 8. The four later reviews and what each changed

| Review | What it changed |
|---|---|
| Second | Withdrew the over-broad "within 1%" sentence; added cases K, L, M; wrote the provenance statement |
| Third | Independent second program for step 3; Gate B split into a build gate and an evidence gate; first event trace; manifest in three categories |
| Fourth | Withdrew "differ only at the counting line"; ran the three-arm test; wrote down how the 624 files without a swap value were classified |
| (the first, before the sequence) | Proposed the sequence itself; checked in `notes/Validation_of_Outside_Assessment_2026-12-24.md` |

## Where things are

| What | Where |
|---|---|
| Dated record with expectations and outcomes | `FollowOn_Run_Log.md` |
| Checksums and provenance | `protocol/MANIFEST_sha256_2026-12-24.txt`, `protocol/PROVENANCE_2026-12-24.md` |
| What was fixed before step 2 ran | `protocol/Step2_Confirmation_PreSpecification_2026-12-24.md` |
| The two gate documents | `protocol/Step5_Gate_B_Scalable_PreSpecification_2026-12-24.md`, `protocol/Step5_Gate_B_v2_Build_and_Evidence_2026-12-24.md` |
| Newer simulator and its lock file | `env_sequence_1_3_1/`, `protocol/requirements_lock_sequence_1_3_1_2026-12-24.txt` |
| Regression, traces, replay | `sim_check/` (folders `out_reg_v100`, `out_reg_v131`, `out_trace*`, `out_replay`) |
| Step 2 part A | `step3/confirm_static.py`, `step3/out/confirm_static.csv` |
| Step 3 | `step3_stochastic/` |
| Step 4 | `step4_dynamic/` |
| Thesis-side record of the Experiment B episode | chair report section 163; thesis run log, entry of 24 December |
