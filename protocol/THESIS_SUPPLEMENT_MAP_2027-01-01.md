# Thesis supplement: outputs of the checks made after submission, and what each supports

Written 1 January 2027. This repository holds the follow-on study, which is outside the dissertation. It also holds
five sets of outputs that are checks on the dissertation itself, made after Chapters 1 to 3 were submitted. This file
says what each set is, how it was produced, and which check or table of the working draft of Chapters 1 to 5
(1 January 2027) it supports. The digests are in `protocol/MANIFEST_sha256_2027-01-01.txt`, which lists every tracked
file of this repository except itself.

To verify, from the repository root:

    shasum -a 256 -c protocol/MANIFEST_sha256_2027-01-01.txt

Tag of this state: `thesis-supplement-2027-01-01`.

## The five sets

| Set | Folder (files) | Added in commit | Script | What was run | Supports in the working draft |
|---|---|---|---|---|---|
| Link calibration check | `sim_check/out_calib/` (62: 21 result files, logs) | 46fd575 | `sim_check/calib_check.py`; job list `sim_check/jobs_calib.txt` | 21 two-node episodes, 50 memories, one-second window, SeQUeNCe 1.0.0: 4 with the original seeding (attenuation 3.0, 5.0, 5.3, 6.0), 15 with every node reseeded (5 each at 5.0, 5.3, 6.0), 2 with an application at both ends (3.0 and 5.3). Run on 26 December 2026 | Table 4, check 1 |
| State of new link pairs | `sim_check/out_statefid/` (8) | 46fd575 | `sim_check/state_fidelity_check.py` | Two stored thesis episodes (dense network, route 0-8-15-12, seed 49; small world, route 5-6-8, seed 63), each run as the thesis runs it and with the link-fidelity value also given to the state builder: four runs. 30 December 2026 | Table 4, check 3 |
| Reference values of Experiment 3 | `sim_check/out_lp/` (2) | aa0ef5e | `sim_check/lp_reference_check.py` | Linear programs on the stored route values; no simulation. 30 December 2026 | Table 4, check 6; the reference values in the note to Table 5 |
| Portfolio sampler, final draws | `sim_check/out_sampler_final/` (45: 40 result files, 4 logs, `summary.csv`) | 460a852 | `sim_check/sampler_final_only.py` (`run`, then `collect`) | 40 trainings: 3, 4, 5 and 6 routes, seeds 0 to 9, 12,000 steps of 64 sets, then 4,096 draws; thesis code unchanged. Each result file records the thesis commit (42ce400), the digest of the script, and the Python and torch versions. 30 December 2026 | Table 4, check 8; the two sampler columns of Table 7; the counts of near-optimal sets in Chapter 4 |
| Experiment 3 under fixed hash seeds | `sim_check/out_hashseed/` (41: 20 result files, 20 logs, `compare.txt`) | ec348f7 (seeds 0 to 2), bf640ee (seeds 3 to 9) | thesis `src/tournament.py`, unchanged, run with `PYTHONHASHSEED` 0 to 9 on the two stored episode pools; `sim_check/tournament_hashseed_check.py` compares with the stored files | Ten re-runs of the comparison on each network; stored episodes, no new simulation. 30 and 31 December 2026. Commands are in `FollowOn_Run_Log.md`, entry of 30 December 14:50 | Table 4, check 7; the pooled means in the text under Table 5 |

## What is not in this repository

- The REINFORCE columns of Table 7 come from `data/reinforce_evalprotocol_2026-12-26.csv` and `src/reinforce_rowwise_rerun.py`
  in the repository of the study itself (commit 42ce400).
- Table 4, check 4 (the traced purification episode) is in `sim_check/out_trace_expB_v100/`, already listed in
  `protocol/MANIFEST_sha256_2026-12-26.txt`.
- Table 4, checks 2, 5 and 9 are analyses of the stored thesis files; they are written up in the thesis chair report
  (sections 168 and 172) and have no output set here.
- The historical results of the thesis. Those stored before December 2026 carry no record of the code version that
  produced them; nothing here changes that.

## Limits

The scripts were written and run by an AI assistant for the author and have not been checked by another person. A
digest shows that a file has not changed since this manifest was written; it does not show that the file is right.
