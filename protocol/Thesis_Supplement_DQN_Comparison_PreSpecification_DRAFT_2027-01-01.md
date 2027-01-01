# Thesis supplement: a route-level DQN comparison on the stored episodes of Experiment 3. Pre-specification, DRAFT.

**Status: DRAFT of 1 January 2027, written by an AI assistant for the author's decision. Not approved, not frozen, not committed.**
No code has been written and nothing has been trained. When the author approves a version, it is saved under a new name without
"DRAFT", its SHA-256 is recorded in the run log, and it is not edited afterwards; a change means a new file.

## 1. What this is and what it is not

- A supplementary comparison made after submission. It asks whether a conventional deep Q-network (DQN), given the same
  measurements as the other methods of Experiment 3, changes the reading of that experiment.
- It does not change the recorded status of H1 ("Not tested as specified, and so not established") or of H4 ("Not tested").
  Its result is reported in a dated supplementary section, whatever it is.
- It is not blind. Every stored outcome is already known to the analyst, and the results of the ten existing methods on the
  full pools are in `data/tournament_er.csv` and `data/tournament_ws.csv`. The protocol can only fix the rules before the DQN
  exists and before any method is scored on held-out episodes.
- No new network simulation. Stored episodes only.

## 2. What the Stage 1 audit found (chair report sections 179 and 180)

- Small world (WS), node pair 5 to 8: 30 routes, 20 episodes each, simulation seeds 42 to 61.
- Random graph (ER), node pair 9 to 11: 67 routes. All have seeds 42 to 49. Twenty routes also have seeds 50 to 61. Those twenty
  are the routes that ranked at the top on the first eight seeds and were then taken to 20 seeds (chair report section 40.4).
  They are a selected set, and their rates on seeds 42 to 49 are biased upward by that selection.
- All 1,376 records parse, have status "ok", one set of fields, a true or false outcome, and a hop count that agrees with the
  route. No (route, seed) pair occurs twice.
- In the stored results a method is scored against the rate over all episodes of a route, including those it drew, and at a
  budget of 200 about half of some methods' measurements came from a fitted distribution. Neither is carried into this test.

## 3. Data partitions (fixed by rule, by simulation seed)

| Name | Routes | Training seeds | Held-out seeds | Standing |
|---|---|---|---|---|
| WS-30 | all 30 | 42 to 51 | 52 to 61 | **Primary** |
| ER-20 | the 20 routes with 20 seeds | 42 to 51 | 52 to 61 | Secondary; a selected set, not the random graph as a whole |
| ER-67 | all 67 | 42 to 45 | 46 to 49 | Exploratory; four held-out episodes per route |

The split 42 to 51 against 52 to 61 is the one already used for the replay check of section 41.2. One sensitivity run swaps the
two halves on WS-30 only.

## 4. Measurement, budget and scoring (the same for every method)

- **A measurement** reveals one training episode of the chosen route, without replacement, in an order fixed by the stream seed.
- **A route with no training episodes left cannot be chosen.** No outcome is drawn from a fitted distribution.
- **Budget** is the number of training episodes revealed: 10, 25, 50, 100, 200. On ER-20 the store holds 200 episodes, so at 200
  every method has seen all of it; that cell is reported but cannot separate the methods' exploration.
- Re-use of revealed episodes inside a method (a replay buffer) is model fitting and is not a measurement.
- **Score** of an allocation: the sum over routes of share times held-out delivery rate times the key bits of the route. The
  value under the worst single link failure is computed on the same held-out rates and reported separately; it is not the endpoint.
- `src/tournament.py` and the stored result files are not changed. The new runner is a new file.

## 5. Methods

The ten methods of Experiment 3, each with its rule unchanged except that it chooses among routes that still have episodes:
shortest-path rule, exhaustive greedy, epsilon-greedy, UCB1, Thompson sampling, the per-route value learner that the thesis
calls Q-learning, and the sampler at settings 0.1, 1, 3 and 10. Added: the DQN in two variants.

**DQN, variant 1 (primary): learns inside the budget.**
- State: for each route, the number of measurements, the number of deliveries, the current rate estimate and the known key bits;
  plus the share of the budget left. Nothing about the true rates.
- Action: the next route to measure; routes with no episodes left are masked in the choice and in the target.
- Reward: delivered (1 or 0) times the key bits of the route. Discount 0.99. The episode ends when the budget is spent.
- Network: two hidden layers of 64 units. Replay buffer of every transition of the run. Separate target network, copied every
  20 measurements. Four gradient steps on batches of 32 after each measurement. Adam, learning rate 0.001, Huber loss.
- Exploration: epsilon from 1.0 to 0.05, linearly over the first half of the budget, drawn independently at each step.
- Output: all traffic on the route with the highest Q-value in the final state.

**DQN, variant 2 (secondary): trained beforehand on made-up networks.** The same network and rules, trained on generated
networks with the same routes and key bits but with delivery rates drawn at random (uniform between 0 and 1) and ten episodes
per route, then run on the real training stream with learning continued as in variant 1. It never sees a stored episode before
the run. It answers the objection that variant 1 is starved of data. Its training on made-up networks is stated and is not
counted as measurement.

**Tuning.** None on stored episodes. The settings above are the defaults. One small search (learning rate 0.001 or 0.0003;
one or four gradient steps) is made on 200 made-up networks and the better setting is used for both variants.

## 6. Seeds

- Algorithm seeds 0 to 9. Simulation seeds as in section 3. The two are recorded separately in every output row.
- Every random stream is derived from SHA-256 of a text label (partition, method, algorithm seed, budget). Python's `hash()`
  is not used. The measurement order depends on partition, algorithm seed and budget only, so every method meets the same
  episodes in the same order for a given route.

## 7. Endpoint and analysis

- **Primary endpoint:** WS-30, budget 200, held-out score when nothing fails. Gain = (mean of the sampler at setting 10 minus
  mean of DQN variant 1) divided by the mean of DQN variant 1, over the ten algorithm seeds.
- Budget 200 is primary because H1 names the best-performing baseline, and the largest budget is where a learner has had the
  most measurements. It is also the budget of Table 5 and of the thresholds recorded on 1 January (0.1670 and 0.3929).
  **In the stored results the gain over the per-route value learner depends strongly on the budget** (section 8), so this
  choice must be the author's and must be made before any run.
- Reported for the endpoint: the gain with a 95% interval from 2,000 resamples of algorithm seeds (the methods share the
  measurement stream of each seed, so differences are taken seed by seed); a Wilcoxon signed-rank test; Cohen's d of the
  seed-by-seed differences. The three conditions of H1 (gain above 40%, p below .05, d above 0.5) are each stated as
  reached or not.
- The interval covers the randomness of the algorithm and of the measurement order. It does not cover the uncertainty of the
  held-out rates, which rest on ten episodes a route (four on ER-67). Under random halves of 20 episodes the held-out rate of
  a route with 18 deliveries in 20 has a standard deviation of 0.069. The swapped split is the only check on this.
- Every other cell (other budgets, ER-20, ER-67, variant 2, the robust value) is secondary or exploratory and is labeled so.
- **The classical rows are printed beside every result.** A gain above 40% over a weak learned baseline, in a cell where the
  shortest-path rule or greedy search scores above both, is reported as exactly that.

## 8. What the stored results already show (read on 1 January 2027; full-pool scoring, not held-out)

Gain of the sampler at setting 10 over the per-route value learner, value when nothing fails, means of ten runs:

| Budget | ER: sampler | ER: learner | ER: gain | WS: sampler | WS: learner | WS: gain |
|---|---|---|---|---|---|---|
| 10 | 0.1784 | 0.1506 | +18.5% | 0.5291 | 0.2265 | +133.6% |
| 25 | 0.1876 | 0.1271 | +47.7% | 0.5339 | 0.1988 | +168.6% |
| 50 | 0.1993 | 0.1623 | +22.8% | 0.5354 | 0.3574 | +49.8% |
| 100 | 0.2161 | 0.2374 | -9.0% | 0.5484 | 0.5067 | +8.2% |
| 200 | 0.2338 | 0.3314 | -29.5% | 0.5500 | 0.5324 | +3.3% |

At every budget on WS the shortest-path rule scored 0.5838, above the sampler. On ER exhaustive greedy scored 0.3291 to 0.3711
and the shortest-path rule 0.2376, both above the sampler at every budget.

## 9. Predictions, recorded before any code is written

1. **Primary endpoint:** the gain is below 40%, so the first condition of H1 is not reached. Confidence is moderate, not high:
   a network trained from at most 200 transitions may do worse than the per-route learner.
2. **Small budgets (10 to 50) on WS-30:** the gain over DQN variant 1 is above 40%, as it already is over the per-route learner
   in the stored results, and the shortest-path rule is above both.
3. DQN variant 1 scores at or below the per-route value learner on mean at budget 200 on WS-30.
4. DQN variant 2 scores at or above variant 1 at every budget on WS-30.
5. No learned method scores above the best classical row in any cell.

This replaces the shorter prediction in the run log of 1 January ("H1 not met in either arm"), which was stated from the
budget-200 figures only.

## 10. Stopping rules

- If the unit tests of the DQN fail (replay buffer, target network, masking, per-step exploration, stable seeds), nothing is run
  on stored episodes.
- If the existing methods under the new runner do not reproduce their own rules on a toy pool with known answers, nothing is run.
- One run of the full grid. No re-run after seeing results, except to correct a defect, which is then logged with both outputs kept.

## 11. Decisions for the author before this is frozen

1. Primary budget: 200 (recommended, for the reasons in section 7) or another.
2. Whether ER-67 with four held-out episodes is reported at all.
3. Whether variant 2 is wanted.
4. Whether the no-further-training ruling is lifted for this supplement.
