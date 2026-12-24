# Step 2 of the follow-on: audit the simulator and measure the network with no router

Written 22 December 2026. All figures are read from `sim_check/out/` and `sim_check/out_step2/` (one JSON file per
episode). The work and the reading of the installed SeQUeNCe 1.0.0 source are the AI assistant's and have not been
checked by anyone else.

## The question

Before any router is compared with another: **what does the simulated network itself deliver when the requests
are fixed by hand?** And does the simulator do what our scripts assume?

## Set-up

Eight routers. Customer 1 goes 0 to 4, customer 2 goes 1 to 5. Both must cross the shared relays 2 and 3; customer
1 also has a route that avoids them. One simulated second, attenuation 3.0 (links that almost always succeed),
memory coherence time 0.1 s, raw fidelity 0.99, fidelity floor 0.85, seeds 42 and 43. Script:
`sim_check/route_capacity.py`. 34 episodes in step 2, 4.68 CPU-hours.

## Finding 1 (the important one): our scripts held back the delivery count

**What was seen.** A one-hop route delivered 50 pairs. A three-hop route delivered 71. Shorter should be faster.

**Cause, read from the installed source.** In SeQUeNCe, the application at the *starting* node counts a pair and
frees its memory. The application at the *destination* frees the destination's memory. Our scripts, and the
thesis script `src/gfr_env_test.py` (line 208), put an application on the starting node only. So after each pair
the destination's memory stayed occupied until it timed out (0.1 s), and the count was set by

> memories × window ÷ coherence time = 5 × 1 ÷ 0.1 = **50**

and not by how fast pairs can be made.

**Check, with the prediction written first.** Put an application on the destination too.

| Route, 5 memories | Destination application off | Destination application on |
|---|---|---|
| 1 hop (2 to 3) | 50, 49 | **553, 566** |
| 2 hops (0-2-3) | 59, 63 | **474, 487** |
| 3 hops (0-2-3-4) | 71, 71 | **423, 446** |

With it on, delivery is about eleven times higher on one hop, and shorter routes are faster, as they should be.
Fidelity is unchanged.

**It is a fault in how the scripts set the simulator up, not a fault in SeQUeNCe.**

**What it touches.**

- Every *count of pairs* in the earlier follow-on checks was the capped figure. Those checks were repeated with
  the cap removed (findings 3 and 4).
- Who is approved and who is rejected does not depend on it.
- **The thesis.** A bounded look at four stored result files today found at most 7 pairs in any one-second
  episode (averages 0.6 to 2.7). With the script's default of 10 memories and a coherence time of 0.1 s, the cap
  would sit near 100 pairs, far above 7. On that reading the thesis episodes at 0.1 s were limited by how rarely
  pairs are made on those hard links, and not by this cap. At a coherence time of 1.0 s the cap would be near the
  number of memories, and the largest count in that file is 7, so an effect there is **not ruled out**. Whether a
  pair arrives at all (the delivery percentages) is not affected, because the first pair is never held back.
  **I re-ran nothing from the thesis and did not confirm the memory count those runs used. This is a check owed,
  not a finding about the thesis.**

## Finding 2: the fidelity formula is exact, and the floor is enforced

| Hops | Formula 0.99^hops × 0.95^(hops−1) | Simulator |
|---|---|---|
| 1 | 0.9900 | 0.9900 |
| 2 | 0.9311 | 0.9311 |
| 3 | 0.8757 | 0.8757 |
| 4 | 0.8236 (below the 0.85 floor) | request approved, **0 pairs counted**, both seeds |

A four-hop route is booked and then delivers nothing that counts. The simulator does not refuse it.

## Finding 3: delivery grows with memories, but not in exact proportion

Route 0-2-3-4, destination application on.

| Memories | Pairs (seeds 42 / 43) | Pairs per memory |
|---|---|---|
| 2 | 144 / 143 | 71.8 |
| 5 | 423 / 446 | 86.9 |
| 8 | 715 / 728 | 90.2 |

A small request gets less per memory than a large one (17% less at 2 memories than at 5).

## Finding 4: two customers on shared relays

| Case | Customer 1 | Customer 2 | Note |
|---|---|---|---|
| Each alone, 5 memories | 423, 446 | — | mean 434.5 |
| Together, relays hold exactly enough (20) | 407, 418 | 414, 423 | each 3% to 6% below alone |
| Together, relays hold 15 | approved | **rejected, 0 pairs** | first come, first served; all or nothing (measured without the destination application) |
| Together, 7 and 3 memories | 604, 616 | 236, 230 | ratio 2.6 to 2.7 |
| Two identical requests for the same pair (from check 1) | served | **0 pairs** | the simulator cannot tell them apart; ending one 1,000 ps earlier fixes it |

Even split or 7-and-3 split: totals of 831 and 843 on average. With two seeds this difference is **not
distinguishable**.

## Finding 5: how well the planning formula of step 3 matches the simulator

The planning model assumes 86.9 pairs per memory on a three-hop route, whatever the request size and whoever
shares the relays.

| Quantity | Model | Simulator | Difference |
|---|---|---|---|
| Fidelity by hops | as above | as above | none |
| Total, two customers, even split | 869 | 821, 841 | 3% to 6% lower |
| Total, 7 and 3 split | 869 | 840, 846 | 3% lower |
| The 3-memory customer | 260.7 | 236, 230 | 9% to 12% lower |
| A 2-memory request alone | 173.8 | 144, 143 | 17% lower |

So the model is exact on fidelity, good to about 5% on totals, and too generous to small requests.

## Predictions and how they fared

| | Prediction | Outcome |
|---|---|---|
| S1 | Pairs per memory within 20% at 1, 2, 3, 8 memories (capped runs) | Held at 2, 3, 8. **Failed** at 1 memory (23% above) |
| S2 | Fidelity 0.9900 and 0.9311; 4 hops counts nothing | **Held** |
| S2 | More pairs on shorter routes | **Contradicted** in the capped runs; this is what exposed finding 1 |
| S3, S4, S5 | Exact fit serves both; 15 memories rejects the second; 7-and-3 split in proportion | **Held** |
| A1 to A4 | With the destination application: one hop above 100, three hops above 85, one hop above three, fidelity unchanged | **Held** |
| B1 to B4 | The same measurements without the cap | **Held** |

## What step 2 does not show

- Two seeds per setting. No intervals are given because two values do not support one.
- One network, two customers, one attenuation (3.0), one coherence time, no storage decay.
- The rejected-customer and four-hop cases were not repeated with the destination application.
- Nothing about the thesis results was re-run.

## What it means for the follow-on

1. Any future simulator run needs an application on **both** ends.
2. The simulator can show two customers competing, and its behaviour at booking is simple and exact: first come,
   first served, all or nothing.
3. The planning formula is close enough to the simulator (about 5% on totals) that a "wrong formula" gives a
   learner little to gain here. Small requests are the one place it is off.
