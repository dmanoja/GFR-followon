# Thesis supplement: result of the route-level DQN comparison (1 January 2027)

Written 2027-01-01 21:48 IST by an AI assistant from the output files of the one supplementary run. Every number below was read from `sim_check/out_dqn/summary.json`, `means.csv`, `runs.csv` or `settings_choice.json`.

**What it is.** A supplementary comparison made after submission, pre-specified for the supplement in a protocol frozen and pushed to GitHub before any code existed (commit ab50cbd; SHA-256 of the frozen file 539442a5...). It compares the per-route sampler of Experiment 3 with one conventional deep Q-network (DQN) on stored episodes. No network was simulated. It is a DQN comparison only and says nothing about a decision transformer.

**What it does not change.** H1 keeps its recorded status, "Not tested as specified, and so not established", and H4 keeps "Not tested". This result is supplementary evidence dated 1 January 2027.

## 1 The result at the primary endpoint

Small-world network, 30 routes, node pair 5 to 8. Methods measure on simulation seeds 42 to 51 and are scored on seeds 52 to 61. Budget 200. Score: the value when nothing fails. Means of ten algorithm seeds.

| | Sampler (setting 10) | DQN | Gain of the sampler | 95% interval | p | d |
|---|---|---|---|---|---|---|
| Primary split | 0.5194 | 0.5423 | -4.2% | -19.0% to +14.8% | 0.53 | -0.18 |
| Halves swapped (sensitivity) | 0.5219 | 0.5319 | -1.9% | -7.1% to +10.5% | 0.66 | -0.24 |

- **The sampler did not exceed the DQN.** The three conditions of H1 (gain above 40%, p below .05, d above 0.5) are each not reached in this comparison.
- **The 40% threshold is excluded, not merely unproven.** The upper limit of the interval is +14.8% (+10.5% with the halves swapped). Such an interval tends to be too narrow with ten held-out seeds, but the margin to 40% is wide. What the data cannot say is whether the sampler is slightly better or slightly worse than the DQN: the interval spans zero.
- **A classical rule is above both.** The shortest-path rule, which makes no measurement, scores 0.5838 in the same cell. The highest learned method is the DQN at 0.5423.
- **The sampler setting was chosen by training score**, as the protocol requires (setting 10; training scores 0.2263, 0.2654, 0.3635, 0.5848 for settings 0.1, 1, 3, 10).

**Against the best learned baseline by training score** (epsilon-greedy on this network): sampler 0.5194, baseline 0.5189, gain +0.1% (95% interval -6.5% to +18.4%; p = 0.96). Gain above 40% not reached; p below .05 not reached. Cohen's d is 1.01, above 0.5, but only as arithmetic: epsilon-greedy chose the same route in all ten algorithm seeds and the sampler's allocation barely varies, so a difference of 0.0004 is divided by a spread close to zero. It is not an effect of practical size.

## 2 All methods, all five budgets (primary split, held-out value when nothing fails)

| Method | 10 | 25 | 50 | 100 | 200 |
|---|---|---|---|---|---|
| Shortest-path rule (classical) | 0.5838 | 0.5838 | 0.5838 | 0.5838 | 0.5838 |
| Exhaustive greedy (classical) | 0.3855 | 0.5189 | 0.5189 | 0.5189 | 0.5189 |
| Epsilon-greedy | 0.5189 | 0.5189 | 0.5189 | 0.5189 | 0.5189 |
| UCB1 | 0.3855 | 0.5189 | 0.5189 | 0.5189 | 0.5189 |
| Thompson sampling | 0.5189 | 0.5189 | 0.5189 | 0.5189 | 0.5189 |
| Per-route value learner ("Q-learning") | 0.1917 | 0.3124 | 0.4016 | 0.5257 | 0.5257 |
| Sampler, setting 0.1 | 0.2224 | 0.2231 | 0.2233 | 0.2237 | 0.2238 |
| Sampler, setting 1 | 0.2433 | 0.2485 | 0.2544 | 0.2581 | 0.2598 |
| Sampler, setting 3 | 0.3086 | 0.3202 | 0.3406 | 0.3432 | 0.3476 |
| Sampler, setting 10 | 0.4885 | 0.5083 | 0.5209 | 0.5185 | 0.5194 |
| DQN | 0.1419 | 0.2323 | 0.4607 | 0.5002 | 0.5423 |

Gain of the sampler (setting 10) over the DQN at each budget:

| Budget | Sampler | Comparator | Gain | 95% interval (both sources) | p | d |
|---|---|---|---|---|---|---|
| 10 | 0.4885 | 0.1419 | +244.2% | +72.0% to +1307.8% | < 0.0002 | 1.70 |
| 25 | 0.5083 | 0.2323 | +118.8% | +48.8% to +302.1% | 0.0002 | 1.56 |
| 50 | 0.5209 | 0.4607 | +13.1% | -17.9% to +59.6% | 0.43 | 0.34 |
| 100 | 0.5185 | 0.5002 | +3.6% | -17.0% to +33.0% | 0.79 | 0.14 |
| 200 | 0.5194 | 0.5423 | -4.2% | -19.0% to +14.8% | 0.53 | -0.18 |

- **At budgets 10 and 25 the gain is far above 40%** and its interval excludes zero. At those budgets the DQN has barely trained: at budget 10 it chose ten different routes in ten algorithm seeds. Epsilon-greedy and the shortest-path rule score above the sampler in the same cells (0.5189 and 0.5838 against 0.4885 at budget 10). A gain above 40% there is a gain over a network that has not yet learned, in a cell where simpler methods score higher than both.
- **From budget 50 the gain is not distinguishable from zero**, and at 200 its point value is negative.
- **A result at one budget is not a claim about another.** The protocol fixed 200 as primary before the run.

## 3 What decides the endpoint: two routes

The two shortest routes of this network are 5-6-8 and 5-7-8. On the training seeds 5-6-8 delivered 10 of 10 and 5-7-8 delivered 8 of 10. On the held-out seeds it is the reverse: 8 of 10 and 10 of 10. Over all twenty seeds both delivered 18.

- Epsilon-greedy, UCB1, Thompson sampling and exhaustive greedy chose 5-6-8 in all ten algorithm seeds, and so all score 0.5189.
- The DQN chose 5-6-8 in 5 seeds, 5-7-8 in 4 and a third route in one. Its held-out mean is higher only because it chose the route that looked second-best in training more often. Its training score is lower (0.5553 against 0.6487).
- The shortest-path rule splits evenly between the two routes and scores their average.

So the order of the leading methods at this endpoint rests on which of two equally good routes was picked. Ten held-out episodes cannot separate 8 of 10 from 10 of 10. The DQN's place above the bandit learners here is not evidence that it is the better learner.

## 4 Secondary and exploratory networks at budget 200

| Network | Standing | Sampler (10) | DQN | Gain | Interval or leave-one-out | Classical references |
|---|---|---|---|---|---|---|
| ER-20 (20 routes, a historically selected set) | Secondary | 0.2824 | 0.3330 | -15.2% | -31.9% to +18.9%, p = 0.27 | shortest-path 0.2801, exhaustive greedy 0.3734 |
| ER-67 (67 routes, four held-out seeds) | Exploratory | 0.2130 | 0.2425 | -12.2% | no interval claimed; leaving out one held-out seed: -22.4%, +3.4%, -21.3%, -8.3% | shortest-path 0.2440, exhaustive greedy 0.2567 |

- **ER-20.** The sampler is below the DQN on the point value and the interval spans zero. Against the best learned baseline by training score (epsilon-greedy) the gain is -24.4% (-35.7% to -0.4%, p = 0.048). At budget 200 every method has seen the whole training store of this set.
- **ER-67.** The values move a great deal between budgets (for example +45.3% at budget 25 and -12.2% at 200) and between held-out seeds. With four training episodes a route, the one route that delivered 4 of 4 in training delivered 2 of 4 held-out; methods that measured more settled on it and scored lower than they did at small budgets. This arm shows how little four episodes a route can support and is not evidence for or against any method.

Full tables for these two networks and for the swapped split are in `followon/sim_check/out_dqn/analysis.txt` and `means.csv`.

## 5 The value under the worst single link failure (reported separately, never the endpoint)

A method that puts all traffic on one route scores zero by construction. At the primary cell the sampler at setting 10 scores 0.1491, at setting 3 0.1834, and the shortest-path rule 0.2595. The DQN and the bandit learners score 0. This repeats what the thesis already records: spreading traffic has value under failure, and the classical rule that spreads scores higher here.

## 6 The DQN settings, chosen on generated networks only

Eight settings were each run once on 200 generated networks (30 routes, delivery rates drawn at random, ten episodes a route). Mean true value of the chosen route:

| Learning rate | Gradient steps | Discount 0.99 | Discount 0.9 |
|---|---|---|---|
| 0.001 | 4 | 0.3642 | 0.3594 |
| 0.001 | 1 | **0.4368** | 0.4284 |
| 0.0003 | 4 | 0.3819 | 0.3744 |
| 0.0003 | 1 | 0.4042 | 0.4170 |

Chosen: learning rate 0.001, 1 gradient step, discount 0.99. The mean best possible value on these networks was 0.4856. No weights were carried over; the DQN started untrained in every run on stored episodes. There is one DQN configuration; no other was run on stored episodes.

## 7 Predictions recorded before the code, and what happened

| # | Prediction | Outcome |
|---|---|---|
| 1 | Primary gain over the DQN below 40% | **Held** (-4.2%) |
| 2 | At budgets 10 to 50 on WS-30 the gain is above 40%, and the shortest-path rule is above both | **Did not hold in full.** Above 40% at 10 and 25 (+244.2%, +118.8%) but +13.1% at 50. The shortest-path part held at all three |
| 3 | The DQN scores at or below the per-route value learner at 200 | **Did not hold** (0.5423 against 0.5257; see 3 for why this gap carries little weight) |
| 4 | The best learned baseline by training score is a bandit learner and not the DQN, and the sampler's gain over it is negative | **Did not hold in full.** It was epsilon-greedy, as predicted; the gain was +0.1%, not negative |
| 5 | The sampler setting chosen by training score is 10 | **Held** |
| 6 | No learned method above the better classical reference at the primary endpoint | **Held** (highest learned 0.5423; shortest-path 0.5838) |
| Search | Four gradient steps and learning rate 0.001 score highest; the discount matters little (low confidence) | **First part did not hold:** one gradient step scored higher than four at both learning rates. Second part held |

I had expected the DQN to be the weakest learner at 200 observations. It was not weaker than the per-route learner on the held-out mean, though 3 shows that the ordering among the leading methods is decided by two routes.

## 8 Checks made before the run

- 30 of 30 tests passed before anything was scored: the replay buffer, the separate target network, masking of routes with no episodes left, exploration drawn at every step, seeds that do not depend on Python's `hash()`, known answers on toy pools, and held-out episodes playing no part in any run.
- Each of the ten re-stated methods returned the same allocation and the same measurements as its original function in `src/tournament.py` wherever no route could run out (550 comparisons).
- Six defects planted one at a time in a copy of the code were each caught by the tests.
- Every held-out score in the output was recomputed from its stored allocation and the stored episodes; the largest difference was at rounding level.
- The code, the tests and the analysis script were written and their checksums logged before the settings search and the run. One run of the full grid was made. Nothing was re-run.
- `src/tournament.py` and the stored result files were not changed.

## 9 Limits

- One node pair on one 20-node network for the primary result; 30 routes; ten held-out simulation seeds.
- With ten held-out seeds a resampling interval is approximate and tends to be too narrow. The training seeds are one sample and are not resampled; the swapped split is the only check on that.
- Ten algorithm seeds are not ten replications of the simulator. Cohen's d here describes algorithm variability only.
- The comparison is not blind: every stored outcome was known beforehand. The rules were fixed before the DQN existed.
- One DQN, with three settings chosen on generated networks, learning from at most 200 measurements with a reward at each measurement. Another DQN design could score differently. This is not a test against reinforcement learning in general.
- Route level only. Nothing here concerns allocation across several customers, service levels, capacity or revenue, which H4 names.
- Cost: the search took 30 seconds on six processes and the run 6 seconds. My estimate beforehand ("a few minutes" each) was too high.

## 10 A sentence that could be used, if the author wants one

"In a supplementary comparison made after submission and pre-specified for that purpose, the per-route sampler did not exceed a conventional deep Q-network on held-out episodes at the primary endpoint (gain -4.2%; 95% interval -19.0% to +14.8%), and a shortest-path rule scored above both. H1 keeps its recorded status."

Nothing in the working draft of Chapters 1 to 5 has been changed.
