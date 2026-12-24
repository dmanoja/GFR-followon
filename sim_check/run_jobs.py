"""Run a job list through route_capacity.py, 12 at a time.
usage: run_jobs.py <python> <jobs file> <out-subdir> <seeds, comma separated> [directory to put FIRST on PYTHONPATH]"""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
py, jobfile, out, seeds = sys.argv[1], sys.argv[2], sys.argv[3], [int(s) for s in sys.argv[4].split(",")]
env = dict(os.environ)
if len(sys.argv) > 5:
    env["PYTHONPATH"] = sys.argv[5]
(HERE / out).mkdir(exist_ok=True)
jobs = []
for seed in seeds:
    for line in (HERE / jobfile).read_text().splitlines():
        if line.strip():
            label, reqs, relay, *flags = line.split()
            jobs.append((label, seed, [py, str(HERE / "route_capacity.py"), label, reqs, "--relay", relay,
                                       "--seed", str(seed), "--out", out] + flags))

def go(job):
    label, seed, cmd = job
    with open(HERE / out / f"log_{label}_{seed}.txt", "w") as fh:
        rc = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, env=env).returncode
    return label, seed, rc

with ThreadPoolExecutor(12) as ex:
    for label, seed, rc in ex.map(go, jobs):
        print(label, seed, "exit", rc, flush=True)
print("finished")
