"""Checks of stoch_model.py before any result is read."""
import numpy as np
import stoch_model as sm

rng = np.random.default_rng(7)
n_checked = 0
for kind in ("ws", "er"):
    for level in ("hard", "medium", "easy"):
        for need in (1, 2):
            for K in (3, 4):
                inst = sm.random_sinst(kind, 6, K, level, "steep", need, 990000 + n_checked)
                opt, pol = inst.solve_opt(keep_policy=True)
                a2, v2 = inst.best_static()
                assert abs(inst.static_value(a2) - v2) < 1e-12
                v3 = inst.evaluate_policy(inst.rolling_policy())
                v1 = inst.static_value(inst.chance_blind()); v0 = inst.fcfs(); v4, beta = inst.random_multipath()
                # 1. the exact optimum is at least every method
                for name, v in (("P0", v0), ("P1", v1), ("P2", v2), ("P3", v3), ("P4", v4)):
                    assert v <= opt + 1e-9, (name, v, opt)
                # 2. evaluating the optimal policy with the policy evaluator returns the optimum
                assert abs(inst.evaluate_policy(pol) - opt) < 1e-9
                # 3. a static plan evaluated as a (constant) policy equals its closed form
                const = {(t, s): a2 for t in range(inst.T) for s in inst.states}
                assert abs(inst.evaluate_policy(const) - v2) < 1e-9, (inst.evaluate_policy(const), v2)
                # 4. with a one-slot window the optimum is the best static plan
                one = sm.random_sinst(kind, 6, K, level, "steep", need, 990000 + n_checked, horizon=1)
                assert abs(one.solve_opt() - one.best_static()[1]) < 1e-9
                # 5. with ample memory every customer takes its best option and nothing is gained by state
                big = sm.random_sinst(kind, 1000, K, level, "steep", need, 990000 + n_checked)
                assert abs(big.solve_opt() - big.best_static()[1]) < 1e-9
                n_checked += 1
print("exact checks passed on", n_checked, "instances")
# 6. Monte Carlo replay of the optimal policy and of the rolling policy
inst = sm.random_sinst("ws", 6, 4, "medium", "steep", 2, 424242)
opt, pol = inst.solve_opt(keep_policy=True)
mc = inst.simulate_policy(pol, 200000, rng)
roll = inst.rolling_policy(); v3 = inst.evaluate_policy(roll); mc3 = inst.simulate_policy(roll, 200000, rng)
print(f"optimal policy: computed {opt:.4f}, Monte Carlo {mc:.4f}; rolling: computed {v3:.4f}, Monte Carlo {mc3:.4f}")
assert abs(mc - opt) < 0.01 and abs(mc3 - v3) < 0.01
print("all checks passed")
