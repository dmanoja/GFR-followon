"""Run jobs_regression.txt (seeds 42 and 43) with a chosen interpreter, 14 at a time.
usage: run_regression.py <python> <out-subdir> [directory to put FIRST on PYTHONPATH]"""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
py, out = sys.argv[1], sys.argv[2]
env = dict(os.environ)
if len(sys.argv) > 3:
    env["PYTHONPATH"] = sys.argv[3]
(HERE / out).mkdir(exist_ok=True)
jobs = []
for seed in (42, 43):
    for line in (HERE / "jobs_regression.txt").read_text().splitlines():
        if line.strip():
            label, reqs, relay, *flags = line.split()
            jobs.append((label, seed, [py, str(HERE / "route_capacity.py"), label, reqs, "--relay", relay,
                                       "--seed", str(seed), "--out", out] + flags))

def go(job):
    label, seed, cmd = job
    with open(HERE / out / f"log_{label}_{seed}.txt", "w") as fh:
        rc = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, env=env).returncode
    return label, seed, rc

with ThreadPoolExecutor(14) as ex:
    for label, seed, rc in ex.map(go, jobs):
        print(label, seed, "exit", rc, flush=True)
print("finished")
