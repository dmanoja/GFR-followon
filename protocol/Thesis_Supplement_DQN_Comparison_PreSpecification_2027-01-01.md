# Thesis supplement: a route-level DQN comparison on the stored episodes of Experiment 3. Pre-specification.

**Status: FROZEN on 2027-01-01 21:27 IST on the author's word ("yes, accept the reward and the settings search, freeze the protocol").**
Written by an AI assistant and approved by the author. This file is not to be edited; a change means a new file. Its SHA-256 is
recorded in `GFR_Run_Log.md` and in chair report section 182. At the time of freezing no code had been written and nothing had
been trained. **Freezing does not lift the no-further-training ruling; that needs a separate word from the author.** The two
drafts are kept beside this file; section 12 lists what changed between them, and section 13 what was settled at freezing.

## 1. What this is and what it is not

- A supplementary comparison made after submission. It asks how the per-route sampler of Experiment 3 compares with one
  conventional deep Q-network (DQN; Mnih et al., 2015) when every method gets the same stored measurements and is scored on the
  same held-out episodes.
- It does not change the recorded status of H1 ("Not tested as specified, and so not established") or of H4 ("Not tested").
  Its result is reported in a dated supplementary section, whatever it is.
- It is a DQN comparison. It says nothing about a decision transformer, and it is not a test against every possible
  reinforcement-learning baseline.
- Its endpoint is pre-specified for this supplement. It is not a pre-specification of the original study: H1 names no budget.
- It is not blind. Every stored outcome is known to the analyst, and the full-pool results of the ten existing methods are in
  `data/tournament_er.csv` and `data/tournament_ws.csv`. The protocol fixes the rules before the DQN exists and before any
  method is scored on held-out episodes.
- No new network simulation. No DQN whose weights were trained on made-up networks: generated networks are used only to
  choose three settings (section 5.2). No portfolio-level experiment. The comparison itself uses stored episodes only.

## 2. What the data audit found (chair report sections 179 and 180)

- Small world (WS), node pair 5 to 8: 30 routes, 20 episodes each, simulation seeds 42 to 61.
- Random graph (ER), node pair 9 to 11: 67 routes, all with seeds 42 to 49. Twenty routes also have seeds 50 to 61. Those twenty
  ranked at the top on the first eight seeds and were then taken to 20 seeds (chair report section 40.4). They are a selected
  set, and their rates on seeds 42 to 49 are biased upward by that selection.
- All 1,376 records parse, have status "ok", one set of fields, a true or false outcome, and a hop count that agrees with the
  route. No (route, seed) pair occurs twice.

## 3. Data partitions (fixed by rule, by simulation seed)

| Name | Routes | Training seeds | Held-out seeds | Standing |
|---|---|---|---|---|
| WS-30 | all 30 | 42 to 51 | 52 to 61 | **Primary** |
| ER-20 | the 20 routes with 20 seeds | 42 to 51 | 52 to 61 | Secondary. Conditional on a historically selected set; not the random graph as a whole |
| ER-67 | all 67 | 42 to 45 | 46 to 49 | Exploratory. Seeds 50 to 61 are left out so that no route has more episodes than another |

One sensitivity run swaps the two halves on WS-30 only.

## 4. Measurement, budget and scoring (the same for every method)

- **A measurement** reveals one training episode of the chosen route, without replacement, in an order fixed by the stream seed.
- **A route with no training episodes left cannot be chosen.** No outcome is drawn from a fitted distribution.
- **Budget** is the number of distinct training episodes revealed: 10, 25, 50, 100, 200. Re-use of revealed episodes inside a
  method (a replay buffer) is model fitting; 200 observations remain 200 observations however often they are replayed.
- On ER-20 the training store holds 200 episodes, so at 200 every method has seen all of it. That cell is reported, but it
  compares only how the methods turn the same information into an allocation.
- **Score (the H1 measure):** the value when nothing fails, which is the sum over routes of share times held-out delivery rate
  times the key bits of the route.
- The value under the worst single link failure (the H6 measure) is computed on the same held-out rates and reported in a
  separate table. It is never the endpoint of this supplement.
- `src/tournament.py` and the stored result files are not changed. The new runner is a new file.

## 5. Methods

The ten methods of Experiment 3, each with its rule unchanged except that it chooses among routes that still have episodes:
shortest-path rule, exhaustive greedy, epsilon-greedy, UCB1, Thompson sampling, the per-route value learner that the thesis
calls Q-learning, and the sampler at settings 0.1, 1, 3 and 10. Added: one DQN.

### 5.1 The learning problem of the DQN

| Part | Definition |
|---|---|
| Episode | One run of the measurement budget on one partition. The DQN starts untrained in every run and learns only from that run |
| State | For each route: measurements taken, deliveries seen, the rate estimate from those (as the other learners compute it), and the known key bits. Plus the share of the budget left. Nothing about true rates, unrevealed episodes, or held-out episodes |
| Action | The next route to measure. Routes with no episodes left are masked in the choice and in the target |
| Observation | Delivered or not, for the episode revealed |
| Reward | Delivered (1 or 0) times the key bits of the route, for the measurement just made |
| End | The budget is spent |
| Final allocation | All traffic on the route with the highest Q-value, asked at the final state with one measurement notionally left, over all routes of the partition (an allocation is not a measurement, so no route is masked) |

**Why this reward.** The score at the end is the value when nothing fails of the chosen route, which is its delivery rate times
its key bits. The reward of one measurement is a single unbiased sample of exactly that quantity for the route measured. With
one measurement left there is no later step, so the Q-value of a route in that state is the network's estimate of the scored
quantity, and the final allocation reads it there.

**The limit of this choice, stated plainly, and accepted by the author with it on 1 January 2027.** Within one budget there is one final decision, so a reward given only at the end
would give the network one learning signal in a run; a DQN cannot be trained on that. A reward at each measurement is therefore
needed. Before the last step the Q-value also carries the discounted reward of later measurements, so during the run the DQN is
learning to collect key value while measuring, which is related to the scored objective but is not the same thing. This gap
between collecting reward while learning and making the best final choice is known for bandit learners (Bubeck, Munos, and
Stoltz, 2011). It applies equally to the epsilon-greedy, UCB1, Thompson and
per-route learners of Experiment 3, whose final allocations are read from their estimates in the same way. The DQN is not
rewarded for measuring more: every method makes exactly the same number of measurements.

### 5.2 Network and training

Two hidden layers of 64 units. Replay buffer holding every transition of the run. A separate target network, copied every 20
measurements. Gradient steps on batches of 32 after each measurement. Adam, Huber loss. Exploration: epsilon from 1.0 to 0.05,
linearly over the first half of the budget, drawn independently at each step.

Three settings are not fixed by convention and are chosen once, before any stored episode is used, on 200 generated test
networks (the 30 routes and key bits of WS-30, delivery rates drawn uniformly between 0 and 1, ten episodes a route): learning
rate 0.001 or 0.0003; one or four gradient steps per measurement; discount 0.9 or 0.99. The setting with the highest mean true
value of the final allocation at budget 200 is used everywhere. The generated networks are used to choose these three settings
only. No weights are carried over: the DQN starts untrained in every run on stored episodes.

The author chose this search on 1 January 2027. Fixed settings with no search were offered and not taken.

**The search, fixed now.** Eight settings, in this order: learning rate (0.001, 0.0003) by gradient steps (4, 1) by discount
(0.99, 0.9), the first named value of each first. Each setting is run once on each of the 200 generated networks at budget 200,
under the measurement rule of section 4. Network k is generated from the SHA-256 label "generated|k", and the run on it uses
the label "generated|k|setting". The score of a run is the true delivery rate of the chosen route times its key bits. The
setting with the highest mean score is used; a tie goes to the setting earlier in the order. The eight means are reported.

### 5.3 Details fixed now so that they are not chosen later

- Rate estimate in the state: (deliveries + 0.5) / (measurements + 1), and 0.5 for a route not yet measured, as in
  `Estimates.rate` of `src/tournament.py`.
- Counts in the state are divided by the number of training episodes a route has in the partition (10, or 4 on ER-67).
- The Q-value of the final allocation is asked with the budget share set to one measurement left (1 divided by the budget).
- Target for a transition: reward plus discount times the largest target-network Q-value over routes that still have episodes
  in the next state; reward alone for the last measurement. No double-DQN correction, no prioritized replay, no gradient clipping.
- Batches of 32 drawn from the buffer with replacement, from the first measurement on.
- PyTorch default initialization, seeded from the SHA-256 label of the run. CPU only.
- The new runner and its tests go in `followon/sim_check/`; outputs in `followon/sim_check/out_dqn/`. The thesis repository is
  read and not written.

## 6. Which comparator, and which sampler setting, without looking at held-out results

- **Primary comparator: the DQN.** It is fixed in advance because H1 names it and this supplement is about it. No selection is made.
- **Secondary comparator: the best learned baseline by training score.** For each of the DQN, the per-route value learner,
  epsilon-greedy, UCB1 and Thompson sampling, the final allocation of every run is scored against the delivery rates of the
  training seeds (all ten a route, four on ER-67). The method with the highest mean training score over the ten algorithm seeds
  at budget 200 is the best learned baseline of that partition, and its held-out score is the secondary comparison. Held-out
  scores take no part in the choice.
- **The sampler setting** is chosen by the same rule among 0.1, 1, 3 and 10.
- The shortest-path rule and exhaustive greedy are classical references. They are printed beside every result and are never
  the H1 comparator.

## 7. Seeds

- Algorithm seeds 0 to 9. Simulation seeds as in section 3. The two are recorded separately in every output row.
- Every random stream is derived from SHA-256 of a text label (partition, method, algorithm seed, budget). Python's `hash()`
  is not used. The order in which a route's training episodes are revealed depends on partition, algorithm seed and budget
  only, so every method meets the same episodes in the same order for a given route.

## 8. Endpoint and analysis

**Primary endpoint.** WS-30, budget 200, value when nothing fails on the held-out seeds:

gain = (mean score of the sampler − mean score of the DQN) / mean score of the DQN, over the ten algorithm seeds.

Budget 200 is primary because it is the largest declared budget and gives a learner that learns inside the budget the most
distinct observations. It is not chosen from results already seen. All five budgets are reported as a learning curve, and a
result at 200 is not a claim about any other budget.

**The unit of analysis.** Ten algorithm seeds scored on one held-out set are not ten independent replications of the simulator.
They measure the variability of the algorithm and of the measurement order. The uncertainty of the held-out outcomes is a
separate source and is resampled separately:

1. Resample the ten held-out simulation seeds with replacement. A seed is taken or left for all routes together, because the
   episodes of one seed are one simulator replication. Recompute every route's held-out rate and every run's score.
2. Resample the ten algorithm seeds with replacement. The same resampled seeds are used for every method, because methods
   share the measurement stream of an algorithm seed and the outcomes of a held-out seed.
3. Compute the gain. Repeat 10,000 times. Report the 2.5th and 97.5th percentiles as the 95% interval, and a two-sided p-value
   for a gain of zero as twice the smaller tail share.

Also reported: the interval from step 2 alone (algorithm variability only), so that the two sources can be seen apart; Cohen's d
of the seed-by-seed differences over algorithm seeds, labeled as a measure of algorithm variability.

**The three conditions of H1** (gain above 40%; p below .05; d above 0.5) are each stated as reached or not at the primary
endpoint, against the DQN. The same three are stated against the secondary comparator of section 6.

**Limits to be printed with the result.**
- With ten held-out seeds a resampling interval is approximate and tends to be too narrow.
- The training seeds are one sample of ten and are not resampled; the swapped split on WS-30 is the only check on that.
- On ER-67 there are four held-out seeds. No confidence interval is claimed there. The point value is given with the four
  values obtained by leaving out one held-out seed at a time.
- A gain above 40% over a learned baseline, in a cell where a classical reference scores above both, is reported as exactly that.

## 9. What the stored results already show (read on 1 January 2027; full-pool scoring, not held-out)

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

## 10. Predictions, recorded before any code is written

1. **Primary endpoint:** the gain over the DQN is below 40%. Confidence is moderate, not high: a network trained from at most
   200 observations may score well below the per-route learner, and the gain would then be large.
2. **Budgets 10 to 50 on WS-30:** the gain over the DQN is above 40%, and the shortest-path rule is above both.
3. The DQN scores at or below the per-route value learner on mean at budget 200 on WS-30.
4. The best learned baseline by training score on WS-30 is a bandit learner and not the DQN, and the sampler's gain over it is
   negative.
5. The sampler setting chosen by training score is 10.
6. No learned method scores above the better classical reference at the primary endpoint.

## 11. Stopping rules and scope of any approval

- If the unit tests of the DQN fail (replay buffer, target network, masking, per-step exploration, stable seeds), nothing is run
  on stored episodes.
- If the existing methods under the new runner do not behave as their rules say on a toy pool with known answers, nothing is run.
- On a pool in which no route can run out within the budget, each re-stated method must return the same allocation as its
  original function in `src/tournament.py` given the same random stream. If one does not, nothing is run.
- One run of the full grid. No re-run after seeing results, except to correct a defect, which is then logged with both outputs kept.
- An approval of this protocol covers only: the DQN code, its unit tests, the choice of three settings in section 5.2, and the
  one supplementary run. It does not cover training on made-up networks beyond section 5.2, new network simulation, a
  portfolio-level experiment, or further exploratory runs.

## 12. What changed from the first draft to the second

| Point | First draft | This draft | Source of the change |
|---|---|---|---|
| Reason for budget 200 | Also the budget of Table 5 and of the recorded thresholds | The largest declared budget only; not chosen from results seen | Reviewer, decision 1 |
| ER-67 | Listed as exploratory | Kept as exploratory; seeds 50 to 61 left out and the reason stated; no interval claimed | Reviewer, decision 2 |
| DQN variant 2 (trained beforehand on made-up networks) | Secondary variant | Removed | Reviewer, decision 3 |
| Training ruling | A decision for the author | Stands; scope of any later approval written down (section 11) | Reviewer, decision 4 |
| Learning problem of the DQN | State, action, reward listed; final allocation from "the final state" | Table of seven parts; final allocation read where the Q-value equals the scored quantity; the limit of a per-measurement reward stated | Reviewer, requirement 1 |
| Comparator | The DQN only; sampler setting 10 fixed from stored results | DQN primary and fixed; best learned baseline and sampler setting chosen by training score | Reviewer, requirement 2 |
| Statistical unit | Resampling of algorithm seeds only, with the limit noted | Held-out simulation seeds and algorithm seeds both resampled; the two sources also shown apart | Reviewer, requirement 3 |
| Tuning | Small search on made-up networks for two settings | Same search, now with the discount as a third setting; an alternative with no search offered | Assistant; see section 5.2 |

## 13. What was settled at freezing (1 January 2027)

| Point | Settled as | By |
|---|---|---|
| The per-measurement reward of section 5.1, with its stated limit | Accepted as the learning problem | The author |
| The three settings of section 5.2 | Chosen by the small search on generated networks | The author |
| The order of the search, the tie rule, and the details of section 5.3 | Written down at freezing | The assistant, so that nothing is left to choose after results are seen |
| A further stopping rule (section 11, agreement with the original functions) | Added at freezing | The assistant |
| The two references | Checked against Crossref records on 1 January 2027 | The assistant |
| The no-further-training ruling | Stands | The author |

## References

Mnih, V., Kavukcuoglu, K., Silver, D., et al. (2015). Human-level control through deep reinforcement learning. *Nature, 518*(7540), 529–533. https://doi.org/10.1038/nature14236

Bubeck, S., Munos, R., & Stoltz, G. (2011). Pure exploration in finitely-armed and continuous-armed bandits. *Theoretical Computer Science, 412*(19), 1832–1852. https://doi.org/10.1016/j.tcs.2010.12.059
