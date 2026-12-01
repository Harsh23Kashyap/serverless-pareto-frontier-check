"""Separately implemented local model of the Odyssey planner (arXiv 2510.24307v2, Algorithms 1 and 2, appendix).

Every constant not printed in the paper is an assumption and is listed in ASSUMED.
A stage's terms depend on its own (w, m, s), the previous stage's (w, s) and its own
partition count p = w of the next stage (heuristic H5).
"""
import itertools
import math

import numpy as np

MB = 1e6
GB = 1e9

PAPER = {
    "t_inv_base_s": 0.040, "t_inv_per_worker_above_1000_s": 0.010,
    "fetch_fast_bytes": 150 * MB, "fetch_fast_Bps": 300 * MB, "fetch_slow_Bps": 70 * MB,
    "throttle_a": 0.65, "throttle_b": 0.66, "throttle_rps": 5500.0, "mb_per_core": 1770,
}
ASSUMED = {
    "process_Bps_per_core": 100 * MB,
    "write_Bps": 70 * MB,
    "req_latency_s": {"std": 0.020, "onezone": 0.008},
    "get_price": {"std": 0.0004 / 1000, "onezone": 0.001 / 1000},
    "put_price": {"std": 0.005 / 1000, "onezone": 0.01 / 1000},
    "lambda_req_price": 0.20 / 1e6, "lambda_gb_s_price": 0.0000166667,
    "max_worker_bytes": 4 * GB, "min_worker_bytes": 64 * MB, "max_workers": 3000,
    "n_worker_choices": 5, "cores": (1, 2, 4), "storages": ("std", "onezone"),
    "threads_per_core": 4, "fixed_write_threads": 8,
}


def worker_choices(card):
    """H1 bounds, then a fixed number of log-spaced counts (a simplification of H2's +2 stepping)."""
    lo = max(1, math.ceil(card / ASSUMED["max_worker_bytes"]))
    hi = min(ASSUMED["max_workers"], max(lo, math.ceil(card / ASSUMED["min_worker_bytes"])))
    vals = np.unique(np.round(np.geomspace(lo, hi, ASSUMED["n_worker_choices"])).astype(int))
    return [int(v) for v in vals]


def gen_stage_space(card):
    """Algorithm 1: map (w, s) -> list of worker sizes m (cores)."""
    return {(w, s): list(ASSUMED["cores"]) for w in worker_choices(card) for s in ASSUMED["storages"]}


def _fetch_time(b):
    p = PAPER
    if b <= p["fetch_fast_bytes"]:
        return b / p["fetch_fast_Bps"]
    return p["fetch_fast_bytes"] / p["fetch_fast_Bps"] + (b - p["fetch_fast_bytes"]) / p["fetch_slow_Bps"]


def _req_latency(s, total_requests):
    p = PAPER
    lat = ASSUMED["req_latency_s"][s]
    if total_requests > p["throttle_rps"]:
        lat += p["throttle_a"] * math.exp(min(50.0, p["throttle_b"] * (total_requests / p["throttle_rps"] - 1)))
    return lat


def stage_core(card, w, m, s_in, n_in):
    """Latency and money of one stage excluding its output writes. n_in = objects each worker reads."""
    b = card / w
    lat_req = _req_latency(s_in, w * n_in)
    t_inv = PAPER["t_inv_base_s"] + max(0, w - 1000) * PAPER["t_inv_per_worker_above_1000_s"]
    t_fetch = _fetch_time(b) + n_in * lat_req / (ASSUMED["threads_per_core"] * m)
    t_proc = b / (ASSUMED["process_Bps_per_core"] * m)
    duration = t_inv + max(t_fetch, t_proc)
    mem_gb = m * PAPER["mb_per_core"] / 1000
    money = w * (ASSUMED["lambda_req_price"] + duration * mem_gb * ASSUMED["lambda_gb_s_price"]
                 + n_in * ASSUMED["get_price"][s_in])
    return duration, money


def stage_output(out_bytes, w, m, s, p, coupled):
    """Output writes of one stage with p partitions. coupled=True: write threads scale with cores and the
    write time is billed as duration x memory (the paper's money equation). coupled=False: fixed thread
    count and the write time is billed at 1-core memory, so the term does not depend on m."""
    threads = ASSUMED["threads_per_core"] * m if coupled else ASSUMED["fixed_write_threads"]
    t_out = p * ASSUMED["req_latency_s"][s] / threads + (out_bytes / w) / ASSUMED["write_Bps"]
    mem_gb = (m if coupled else 1) * PAPER["mb_per_core"] / 1000
    money = w * (t_out * mem_gb * ASSUMED["lambda_gb_s_price"] + p * ASSUMED["put_price"][s])
    return t_out, money


def stage_inputs(cards, i, prev):
    """Objects read per worker and the storage read at stage i, given the previous stage (w, m, s)."""
    if i == 0:
        return "std", max(1, math.ceil(cards[0] / ASSUMED["max_workers"] / (128 * MB)))
    return prev[2], prev[0]


def plan_cost(cards, plan, coupled):
    """Full latency and money of a plan: list of (w, m, s) per stage. Stages run in sequence."""
    lat = money = 0.0
    n = len(plan)
    for i, (w, m, s) in enumerate(plan):
        s_in, n_in = stage_inputs(cards, i, plan[i - 1] if i else None)
        d, c = stage_core(cards[i], w, m, s_in, n_in)
        p = plan[i + 1][0] if i + 1 < n else 1
        out_bytes = cards[i + 1] if i + 1 < n else cards[i] * 0.01
        t, c2 = stage_output(out_bytes, w, m, s, p, coupled)
        lat += d + t
        money += c + c2
    return lat, money


def _q(x):
    return float(f"{x:.12g}")


def pareto(points):
    """Indices of the non-dominated points (minimise both coordinates). Values are compared at 12
    significant digits so that summation-order noise does not create or hide frontier points."""
    order = sorted(range(len(points)), key=lambda k: (_q(points[k][0]), _q(points[k][1])))
    keep, best = [], math.inf
    for k in order:
        if _q(points[k][1]) < best:
            keep.append(k)
            best = _q(points[k][1])
    return keep


def exhaustive(cards, coupled):
    spaces = [[(w, m, s) for (w, s), ms in gen_stage_space(c).items() for m in ms] for c in cards]
    plans = list(itertools.product(*spaces))
    pts = [plan_cost(cards, list(p), coupled) for p in plans]
    front = [pts[k] for k in pareto(pts)]
    return {"enumerated": len(plans), "frontier": front}


def incremental(cards, coupled, key_with_m=False):
    """Algorithm 2. A kept plan stores (configs, latency, money) of its finished stages; the last
    stage is scored without its output term because its partition count is still unset. With
    key_with_m=True the local Pareto sets are keyed by (w, s, m) instead of (w, s)."""
    n = len(cards)
    pruned = [((), 0.0, 0.0)]
    kept_per_stage = []
    for i in range(n):
        local = {}
        for (w, s), ms in gen_stage_space(cards[i]).items():
            for m in ms:
                key = (w, s, m) if key_with_m else (w, s)
                for cfg, lat, money in pruned:
                    lat2, money2 = lat, money
                    if i > 0:
                        pw, pm, ps = cfg[-1]
                        t, c = stage_output(cards[i], pw, pm, ps, w, coupled)
                        lat2 += t
                        money2 += c
                    s_in, n_in = stage_inputs(cards, i, cfg[-1] if i else None)
                    d, c = stage_core(cards[i], w, m, s_in, n_in)
                    local.setdefault(key, []).append((cfg + ((w, m, s),), lat2 + d, money2 + c))
        pruned = []
        for group in local.values():
            pruned += [group[k] for k in pareto([(g[1], g[2]) for g in group])]
        kept_per_stage.append(len(pruned))
    final = []
    for cfg, lat, money in pruned:
        w, m, s = cfg[-1]
        t, c = stage_output(cards[-1] * 0.01, w, m, s, 1, coupled)
        final.append((lat + t, money + c))
    front = [final[k] for k in pareto(final)]
    return {"kept_per_stage": kept_per_stage, "kept_max": max(kept_per_stage), "frontier": front}


def frontier_recall(reference, candidate, rel=1e-9):
    """Share of reference frontier points that the candidate frontier contains (both coordinates within rel)."""
    hit = 0
    for a in reference:
        if any(abs(a[0] - b[0]) <= rel * max(1.0, abs(a[0])) and abs(a[1] - b[1]) <= rel * max(1e-12, abs(a[1]))
               for b in candidate):
            hit += 1
    return hit / len(reference)


def make_query(seed, n_stages):
    """Synthetic stage chain: first-stage input log-uniform 10 GB to 1 TB, each later stage keeps a
    log-uniform 1% to 50% of the previous stage's bytes. An assumption, not TPC-H cardinalities."""
    rng = np.random.default_rng(seed)
    cards = [float(10 ** rng.uniform(10, 12))]
    for _ in range(n_stages - 1):
        cards.append(cards[-1] * float(10 ** rng.uniform(-2, math.log10(0.5))))
    return cards
