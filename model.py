"""Network model: how an unchecked proof claim spreads among mathematicians."""
import numpy as np
import networkx as nx

INDEX = 17279
UNAWARE, SPREADING, STOPPED = 0, 1, 2


def draw_values(index=INDEX):
    """Draw N, S0, p, k (in that order) from Table 1, seeded by the index number."""
    rng = np.random.default_rng(index)
    N = int(rng.integers(150, 401))
    S0 = int(rng.integers(1, 6))
    p = int(rng.integers(25, 51)) / 100
    k = int(rng.integers(3, 9))
    return N, S0, p, k


def simulate(N, S0, p, k, degree, seed, keep_states=False):
    """One run. Each person has about `degree` links and makes k contacts a day."""
    net_seed, run_seed = np.random.SeedSequence([INDEX, seed]).spawn(2)
    G = nx.gnp_random_graph(N, degree / (N - 1), seed=int(net_seed.generate_state(1)[0]))
    rng = np.random.default_rng(run_seed)
    links = [list(G[i]) for i in range(N)]
    state = np.zeros(N, dtype=int)
    state[rng.choice(N, S0, replace=False)] = SPREADING
    heard = [S0]
    states = [state.copy()]
    while (state == SPREADING).any():
        for i in rng.permutation(np.flatnonzero(state == SPREADING)):
            new_today = []
            for j in rng.choice(links[i], min(k, len(links[i])), replace=False):
                j = int(j)
                if state[j] == UNAWARE:
                    if rng.random() < p:
                        state[j] = -1          # knows, starts spreading tomorrow
                else:                          # already knows: stop passing it on
                    state[i] = STOPPED
                    break
            if not links[i]:
                state[i] = STOPPED
        state[state == -1] = SPREADING
        heard.append(int((state != UNAWARE).sum()))
        if keep_states:
            states.append(state.copy())
    return np.array(heard), G, states


def summarise(N, S0, p, k, degree, runs=2000):
    """Repeat the simulation and collect the answers to Q3(a) and Q3(b)."""
    days, never, curves = [], [], []
    target = int(np.ceil(0.75 * N))
    for seed in range(runs):
        heard = simulate(N, S0, p, k, degree, seed)[0]
        never.append(N - heard[-1])
        if heard[-1] >= target:
            days.append(int(np.argmax(heard >= target)))
        curves.append(heard)
    length = max(map(len, curves))
    mean_curve = np.mean([np.pad(c, (0, length - len(c)), mode="edge") for c in curves], axis=0)
    return {
        "reach75": len(days) / runs,
        "day75": float(np.median(days)) if days else None,
        "never_mean": float(np.mean(never)),
        "never_median": float(np.median(never)),
        "curve": mean_curve,
    }


def scenarios(p, k):
    return {"Base": (p, k), "p + 0.05": (round(p + 0.05, 2), k), "k + 1": (p, k + 1)}


if __name__ == "__main__":
    N, S0, p, k = draw_values()
    print(f"N={N} S0={S0} p={p} k={k} links={2*k}")
    for name, (pp, kk) in scenarios(p, k).items():
        r = summarise(N, S0, pp, kk, 2 * k)
        print(f"{name:9s} reach75={r['reach75']:.1%} day75={r['day75']} "
              f"never_mean={r['never_mean']:.1f} never_median={r['never_median']}")
