# Provenance of the follow-on folder on 24 December 2026

Three things are kept apart, as the second outside review asked.

## 1. The files as they stood before the sequence started

- Commit `21fcff0` of the local repository in this folder (no remote; nothing pushed) holds every file as it was
  at 12:33 on 24 December, before step 1.
- Checksums, in three groups (wording corrected after a third outside review: file dates are not proof of content):

  | Files | What can be said |
  |---|---|
  | 123 files listed in `protocol/MANIFEST_sha256_2026-12-22.txt` | Checked by checksum on 24 December. 122 identical. One differs, `FOLLOWON_INDEX.md`: two lines beginning "Added 24 December 2026" were added that day to list two new notes. |
  | 139 files dated 22 December that the first manifest left out (run logs, topology files and result files in `sim_check/`, raw search downloads in `literature/`, five files in `step3/`) | No earlier checksum exists. Whether their content is what it was on 22 December CANNOT be verified. Their file dates are consistent with no change since then; that is supporting information, not checksum evidence. |
  | All 264 files in `protocol/MANIFEST_sha256_2026-12-24.txt` (the 262 above and the two notes of 24 December) | Checksums recorded from 24 December on; every later change is also a commit. |

## 2. The working scripts

Every later change is a commit in the same repository (`git log`). The scripts that produced an output are the
ones in the commit named beside it below. `sim_check/route_capacity.py` was last changed in commit `54fa751`
and was not changed while any episode was running.

## 3. Outputs, with what produced them

| Output | Script | Commit holding the script | Seeds | Software |
|---|---|---|---|---|
| `sim_check/out_reg_v100/` | `run_regression.py`, `run_jobs.py`, `route_capacity.py` | `54fa751` (added cases K, L: after `16bc2ee`) | 42, 43 | sequence 1.0.0 (thesis environment) |
| `sim_check/out_reg_v131/` | the same | the same | 42, 43 | sequence 1.3.1 + lazy_loader 0.6, see `protocol/requirements_lock_sequence_1_3_1_2026-12-24.txt` |
| `sim_check/out_replay/` | `replay_plans.py`, `run_jobs.py`, `route_capacity.py` | `0d33672` | 44, 45 | sequence 1.0.0 |
| `step3/out/confirm_static.csv` | `step3/confirm_static.py` | `54fa751` | base 20261231 | scipy 1.18.0 (HiGHS) |
| `step3_stochastic/out/stoch_headroom.csv` | `run_stoch.py`, `stoch_model.py` | `3e95ec0` | base 20261225 | numpy, scipy |
| `step4_dynamic/out/check_8router.csv` | `check_8router.py`, `dyn_model.py` | `3e95ec0` | 1, 2 | numpy, scipy |
| `step4_dynamic/out/dynamic_20node.csv` | `run_dynamic.py`, `dyn_model.py` | `3e95ec0` | base 20261226 | numpy, scipy |
| `step4_dynamic/out/midsize_exact.csv` | `midsize_exact.py`, `dyn_model.py` | `16bc2ee` | base 20261227 | numpy, scipy |

Every simulator result file records its seed, its settings and the path of the `sequence` package it imported.
The planning-model result files record the seed of every instance.

**Limits.** The outputs do not carry the commit hash inside the file; the table above is the link. Processor
times in the simulator result files were recorded while up to 40 episodes shared 18 cores and are not
benchmarks. No person other than the author's AI assistant has checked any script.
