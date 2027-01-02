# Follow-on study: where everything is kept

Opened 22 December 2026 on the author's word ("a follow on to this thesis"). **Outside the dissertation.** Nothing
here changes Chapters 1 to 3, hypotheses H1 to H4, revision 7 or any thesis result. Folder:
`GFR_Implementation/followon/`. Not in the GitHub repository (the repository tracks a named list of folders, and
this is not on it); nothing is committed without the author's word.

Everything in this folder was produced by an AI assistant. Literature notes are an **AI reading**: nothing in them
may be cited until the author has read the passage in the paper.

## Start here

| If you want | Read |
|---|---|
| The questions asked so far and the answers, including the 40% and 90% figures and the practical numbers | `notes/FollowOn_Questions_and_Answers_2026-12-22.md` |
| The twelve papers in plain words, how they change the approach, where room might be | `notes/Step1_Literature_in_Plain_Words_2026-12-22.md` |
| What the simulator audit found (including the destination-application fault) | `notes/Step2_Simulator_Audit_Result_2026-12-22.md` |
| The exact solution and the headroom gate | `notes/Step3_Headroom_Gate_Result_2026-12-22.md` |
| Which problem to take up, and the decision asked of the author | `notes/Step4_Problem_Choice_2026-12-22.md` |
| Conditional hypotheses, comparators, seeds, sample size, habits (steps 5 and 6) | `protocol/FollowOn_PreSpecification_v1_2026-12-22.md` |
| The business strand: break-even rule, draft panel questions | `notes/Step7_Business_Strand_2026-12-22.md` |
| The dated record of every run, with predictions written first and outcomes beside them | `FollowOn_Run_Log.md` |

**Added 30 December 2026 (two checks made for the thesis record; results in chair report sections 166.7 and 168.3):** `sim_check/calib_check.py`, `sim_check/jobs_calib.txt`, `sim_check/out_calib/`: the link calibration re-built, 21 episodes (26 December). `sim_check/state_fidelity_check.py`, `sim_check/out_statefid/`: the states of new link pairs read directly in two stored thesis episodes, as run and corrected (30 December). Predictions and outcomes are in `FollowOn_Run_Log.md`.

**Added 30 December 2026 (solver evidence for the thesis record; chair report section 169.3):** `sim_check/lp_reference_check.py`, `sim_check/out_lp/`: the two Experiment 3 reference values and the three weighted-share values, each solved by two methods and proved by a matching dual bound. Stored tables only.

**Added 30 December 2026 (supplementary run for the thesis record, after submission; chair report section 170):** `sim_check/sampler_final_only.py`, `sim_check/out_sampler_final/`: the thesis portfolio sampler trained again (40 runs, thesis code imported unchanged) and scored on its final draws alone, beside REINFORCE scored the same way. Protocol, predictions and outcomes are in `FollowOn_Run_Log.md`.

**Added 30 December 2026 (re-analysis for the thesis record; chair report section 171):** `sim_check/tournament_hashseed_check.py`, `sim_check/out_hashseed/`: the thesis Experiment 3 comparison re-run unchanged on its stored episodes under three fixed Python hash seeds, compared with the stored result files. Commands are in `FollowOn_Run_Log.md`; prediction and result are in the thesis run log.

**State on 26 December 2026:** code review done; read `notes/Code_Review_2026-12-26.md` before the note of 24 December, which it corrects.

**State on 24 December 2026, after the sequence of six steps:** no gate passed, no learner built; read `notes/Sequence_0_to_5_Results_2026-12-24.md` first. The table below is the state of 22 December and is kept as it was.

## The seven steps: state on 22 December 2026

| Step | State | Where |
|---|---|---|
| 1 Read first | Done for twelve open-access papers (AI reading). Four papers unread; library databases not searched | `literature/` |
| 2 Audit the simulator, measure with no router | Done on one network, two customers, two seeds | `sim_check/`, note above |
| 3 Solve exactly, headroom gate | Done. **Gate not passed** | `step3/`, note above |
| 4 Choose a problem | Evidence and a recommendation written. **The choice is the author's** | note above |
| 5 Conditional hypotheses, comparators | Written. Three comparators do not exist yet. No learner built | `protocol/` |
| 6 Late habits from day one | In place except version control and an independent check | `protocol/` |
| 7 Business strand | Break-even rule and draft questions written. No price known. Panel needs chair and ethics clearance | `business/`, note above |

## Every file

### Notes (plain language)

**Added 26 December 2026:** `notes/Code_Review_2026-12-26.md`: review of all follow-on scripts by three AI reviewers, re-checked; the half-applied link-quality setting (also in the thesis runner; chair report section 164); five corrections to the note of 24 December; script faults fixed; new analysis scripts (`step3/analyse_confirm.py`, `step3_stochastic/analyse_stoch.py`, `step4_dynamic/analyse_dynamic.py`, `step4_dynamic/u2_convergence.py`); new checksum list `protocol/MANIFEST_sha256_2026-12-26.txt`.

**Added 24 December 2026 (sequence of six steps):** `notes/Sequence_0_to_5_Results_2026-12-24.md`: what each of the six steps did and found, in plain words; the simulator-version comparison (1.0.0 against 1.3.1), the purified-pair finding and the one traced episode of the thesis's Experiment B; the replay of plans in the simulator; the gates; my own corrections; what is still open. Its last table lists every new file and folder of the day (`protocol/` manifest, provenance and gate documents; `env_sequence_1_3_1/`; `sim_check/out_reg_*`, `out_trace*`, `out_replay`; `step3/confirm_static.py`; `step3_stochastic/`; `step4_dynamic/`). The folder is now a local git repository with no remote.

**Added 24 December 2026:** `notes/Validation_of_Outside_Assessment_2026-12-24.md`: each claim and each step of an outside assessment checked; it also corrects the scope of the candidate A downgrade in the critical-review note of the same day.

**Added 24 December 2026:** `notes/Critical_Review_and_Remaining_Scope_2026-12-24.md`: critical review of the follow-on notes and the thesis record; audit of the hypothesis thresholds; three anchors for setting a threshold; where scope remains; how the thesis could be shaped. It supersedes the step 4 note on one point (candidate A is downgraded). Results that touch the thesis are in chair report section 162.
- `notes/FollowOn_Questions_and_Answers_2026-12-22.md`
- `notes/Step1_Literature_in_Plain_Words_2026-12-22.md`
- `notes/Step2_Simulator_Audit_Result_2026-12-22.md`
- `notes/Step3_Headroom_Gate_Result_2026-12-22.md`
- `notes/Step4_Problem_Choice_2026-12-22.md`
- `notes/Step7_Business_Strand_2026-12-22.md`

### Log
- `FollowOn_Run_Log.md`: dated, append-only. Forecasts are allowed here and nowhere chair-facing.

### Step 1, literature
- `literature/reading_notes_verified_2026-12-22.md`: the detailed notes on the twelve papers, with corrections
  to the first pass and a closing synthesis.
- `literature/reading_notes_2026-12-22.md`: the first-pass notes, kept unchanged for comparison.
- `literature/search_2026-12-22/`: the search script, the search log, 677 records, the screening files.

### Step 2, simulator
- `sim_check/contention_check.py`, `sim_check/out/`: simulator check 1 (two customers; the identical-request
  collision). Pair counts there are the capped figures (see the step 2 note).
- `sim_check/route_capacity.py`, `sim_check/out_step2/`: 34 episodes; those whose label ends in `r` have the
  destination application on.

### Step 3, exact solution and gate
- `step3/alloc_model.py`: the planning model, the integer programs, the rules.
- `step3/mdp_dynamic.py`: the exact dynamic programme for the changing network.
- `step3/test_alloc_model.py`: checks against enumeration and the Erlang B formula.
- `step3/headroom_static.py`, `timing_scan.py`, `timing_scan_dense.py`, `dynamic_headroom.py`,
  `check_reward_structure.py`, `analyse_step3.py`.
- `step3/rates_from_step2.json`: the measured rates the model uses.
- `step3/out/`: result files and `analysis_step3.txt`; first-pass copies are kept as `*_firstpass*`.

### Steps 5 and 6, protocol
- `protocol/FollowOn_PreSpecification_v1_2026-12-22.md` (its SHA-256 is in the log).
- `protocol/seeds.json`: development and held-out seeds.
- `protocol/requirements_lock_2026-12-22.txt`: the exact package versions.
- `protocol/MANIFEST_sha256_2026-12-22.txt`: checksums of every script and result file.

### Step 7, business
- `business/break_even.py`, `business/break_even_table.csv`.

## Pointers kept outside this folder

- `GFR_Implementation/GFR_Run_Log.md`: one dated pointer entry per day of follow-on work.
- `GFR_Implementation/GFR_Progress_Report_for_Chair.md`, sections 160 and 161: pointers and results only, no
  forecasts.
- The assistant's memory file for the follow-on (so a later session starts from the current state).

## Open items that only the author or the chair can close

1. The choice in the step 4 note.
2. Check whether the destination-application fault affected any thesis number (step 2 note, finding 1).
3. The author's own reading of the papers before anything is cited; library database searches; the four unread
   papers.
4. Permission to download RELiQ's code, if it is to be a comparator.
5. Whether to place the follow-on under version control (a commit needs the author's word).
6. The expert panel: chair's decision and ethics clearance.
7. Citation checks listed in the literature notes (RELiQ's year; one author name; venues; one placeholder DOI;
   the 40 to 71% range attributed to Jain et al.).

**Added 26 December 2026 (GitHub):** on the author's word ("push both to github, follow-on as a new private repository") this folder is now the private repository `dmanoja/GFR-followon` on GitHub (branch `main`). This supersedes the two earlier lines above that say the folder is "not in the GitHub repository" and "a local git repository with no remote"; open item 5 in the list above is settled. Not tracked there: `env_sequence_1_3_1/site/` (the unpacked simulator package), caches. The thesis repository `dmanoja/GFR` is separate and was brought level the same day (commit ae3d228).

**Added 1 January 2027 (thesis supplement, DQN comparison):** a route-level comparison of the per-route sampler with one
conventional DQN on the stored episodes of Experiment 3, made on the author's word after the protocol was frozen and pushed.
- Protocol (frozen before any code): `protocol/Thesis_Supplement_DQN_Comparison_PreSpecification_2027-01-01.md`; its two drafts beside it.
- Implementation record (before any run): `protocol/Thesis_Supplement_DQN_Comparison_Addendum_1_2027-01-01.md`.
- Code and tests: `sim_check/dqn_supplement.py`, `sim_check/test_dqn_supplement.py`, `sim_check/dqn_supplement_analysis.py`.
- Outputs: `sim_check/out_dqn/` (settings search, runs, means, analysis, summary).
- Result: `notes/Thesis_Supplement_DQN_Comparison_Result_2027-01-01.md`. Primary endpoint: gain of the sampler over the DQN
  -4.2% (95% interval -19.0% to +14.8%); the 40% threshold is not reached. H1 and H4 keep their recorded status.
- Checksums: `protocol/MANIFEST_sha256_2027-01-01_dqn_supplement.txt`.
