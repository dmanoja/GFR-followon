# Thesis supplement, DQN comparison. Addendum 1: implementation record, written before any run

**Written 2027-01-01 21:44 IST**, after the code and its tests and before the settings search and the supplementary run.
It changes nothing in the frozen protocol (`Thesis_Supplement_DQN_Comparison_PreSpecification_2027-01-01.md`,
SHA-256 539442a5d982e60d4c41b25d5714780dc95f30643dcc3949ed61879c1150e1de). It records the details the protocol left to the
code, so that none of them can be chosen after results are seen. Written by an AI assistant.

The author lifted the no-further-training ruling for this supplement on 1 January 2027 ("lift the ruling for the DQN
supplement"). The scope is that of section 11 of the protocol: the DQN code, its tests, the settings search, and one run.

## 1. Files

| File | What it is |
|---|---|
| `sim_check/dqn_supplement.py` | Partitions, measurement rule, the ten re-stated methods, the DQN, the settings search, the run |
| `sim_check/test_dqn_supplement.py` | 30 tests: the three stopping rules of section 11, the partitions, the analysis functions |
| `sim_check/dqn_supplement_analysis.py` | The analysis of sections 6 and 8, written before the run |
| `sim_check/out_dqn/` | Outputs. Empty at the time of writing |

## 2. Details fixed by the code

**Seeds.** A text label becomes a seed by taking the first eight bytes of its SHA-256 as an integer. Labels: the order of
episodes, "stream|partition|algorithm seed|budget"; a method's own random choices, "method|partition|method|algorithm
seed|budget"; the DQN's initial weights, "torch|partition|dqn|algorithm seed|budget". In the settings search: the network,
"generated|k"; the run, "generated|k|i" followed by "|stream", "|method" or "|torch", where i is 0 to 7 in the protocol's order.

**Generated networks.** For each of the 30 routes of WS-30 in order: one delivery rate drawn uniformly between 0 and 1, then
ten episodes, each delivered with that rate. Key bits are those of WS-30. No stored episode is inside a generated network.

**The re-stated methods.** Each rule and each number is that of `src/tournament.py` (exploration 0.2; UCB constant 1.4;
learning rate 0.3 for the per-route learner; sampler weights 20 on fidelity and 0.1 on latency). The one change: a measurement
is chosen among routes that still have episodes. Exhaustive greedy passes over a route with none left to the next in its round.
UCB1 takes the first unmeasured route that has episodes. Final allocations are over all routes, as before.

**The DQN.** ReLU units. Adam with PyTorch's default moments. Huber loss with threshold 1, averaged over the batch. Before
measurement t+1 the exploration rate is 1.0 − 0.95 × min(1, t / (budget / 2)). An exploring step picks uniformly among routes
with episodes left; a greedy step picks the highest online-network Q-value among them. The share of budget left in the state
is (budget − t) / budget. The target network is copied after the gradient steps of every 20th measurement. One CPU thread.

**Choices by training score (section 6).** Made once for each partition at budget 200, from means over the ten algorithm
seeds, and then used at every budget of that partition. A tie goes to the method named first: the DQN, the per-route learner,
epsilon-greedy, UCB1, Thompson; and sampler settings 0.1, 1, 3, 10. The choices are not made again inside the resampling.

**Resampling (section 8).** NumPy's default generator, seeded from the label "bootstrap|partition|budget|comparator|both"
(or "|algo" for algorithm seeds only). The 95% limits are the order statistics at 2.5% and 97.5% of the 10,000 gains. The
p-value is twice the smaller of the two shares of gains at or below zero and at or above zero, and not above 1. A resample in
which the comparator scores zero gives an infinite gain, or an undefined one if both score zero; the count of each is printed.
Cohen's d is the mean of the ten seed-by-seed differences divided by their standard deviation (n − 1).

**The swapped split** is run as a fourth partition, "WS-30-swapped", at all five budgets, with the same analysis.
**ER-67:** the gain is printed with the four values obtained by leaving out one held-out seed, at every budget.

## 3. Tests passed before this record was written

30 of 30 tests pass. They cover: the replay buffer holds every transition; batches come only from transitions so far; the
target network is separate and copied every 20 measurements; the target rule uses the target network, the mask and the
last-step rule; no route is measured beyond its store; one exploration draw at every step on the stated schedule; the final
allocation is read with one measurement left over all routes; results do not depend on Python's hash seed; known answers on
toy pools for the ten methods; held-out episodes play no part in any run; scoring by hand and against the thesis functions.

**Agreement with the original functions (the third stopping rule).** On a toy pool where no route can run out, all ten
re-stated methods returned the same allocation and the same sequence of measurements as the original functions, at all five
budgets and five seeds (250 comparisons). The same holds on WS-30, ER-20 and the swapped split at budget 10, where no route
can run out (300 comparisons). Allocations were compared, not scored.

**Planted defects.** Six defects were planted one at a time in a copy of the code (target network never copied; target
without the mask; a different learning rate in the per-route learner; exploration fixed at its start value; batches drawn
from transitions not yet made; the stream re-using an episode). The tests failed on each.

One test helper and one test expectation were wrong at first (a call counter that also counted calls made inside the
library, and a p-value expected above 1). Both were errors in the tests, found by the tests failing, and corrected. The
runner was not changed because of them.

## 4. What has been run so far, and a time estimate

Nothing has been scored on held-out episodes. One DQN run at budget 200 was timed on a generated network outside the search
range (index 1,000,000): 0.9 seconds with four gradient steps, including start-up, and 0.07 seconds with one. On that basis
the search (1,600 runs) is about 13 minutes of computing at most, a few minutes on six processes, and the supplementary run
(200 DQN runs and 2,000 quick ones) a few minutes. These are estimates from two timings, not measurements of the whole.

The analysis script was dry-run once on made-up allocations (a random route for every row) written to a scratch folder, to
check that it runs. That output says nothing about any method and is not kept.

## 5. A prediction for the settings search, recorded before it is run

The setting with four gradient steps and learning rate 0.001 scores highest, and the discount makes little difference.
Confidence is low: it rests on the general point that 200 observations are few and more fitting per observation should help.

## 6. The reviewer's four safeguards of 1 January 2027, read against the frozen protocol

1. **Nothing is chosen on held-out results.** The reviewer's note speaks of three DQN settings of which one is primary. The
   protocol has one DQN configuration: "three settings" means three quantities (learning rate, gradient steps, discount),
   eight combinations, one chosen on generated networks. There are no other two configurations to report, and none is added,
   because the protocol allows one run and no further exploratory runs. The eight mean scores of the search are reported.
2. **Choosing settings is kept apart from training beforehand.** The generated networks choose three settings and nothing
   else. No weights are carried over: the DQN starts untrained in every run. The generator is recoverable from section 2.
3. **Splits and units.** WS-30 primary, ER-20 secondary, ER-67 exploratory, reported apart. Algorithm seeds are not
   presented as simulator replications; held-out seeds are resampled separately. All five budgets are reported.
4. **The hypothesis record does not change.** H1 stays "Not tested as specified, and so not established" and H4 "Not tested".
