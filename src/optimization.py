"""Portfolio Optimization Module (brief section 4.4).

Implements two local-search optimisers over the portfolio weight space and a
helper to compare them experimentally:

* ``hill_climbing``      — greedy local search (can get stuck in local optima).
* ``simulated_annealing``— probabilistic search that escapes local optima.

A solution is a weight vector on the simplex (w >= 0, sum w = 1). Neighbour
moves shift weight between two stocks and re-normalise.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .portfolio import PortfolioProblem


# ---------------------------------------------------------------------------
# Simplex helpers
# ---------------------------------------------------------------------------
def _project_simplex(w: np.ndarray) -> np.ndarray:
    w = np.clip(w, 0, None)
    s = w.sum()
    if s < 1e-12:
        return np.ones_like(w) / len(w)
    return w / s


def random_solution(n: int, rng: np.random.Generator,
                    max_active: int | None = None) -> np.ndarray:
    """Random portfolio on the simplex, optionally sparse (<= max_active)."""
    w = rng.random(n)
    if max_active is not None and max_active < n:
        keep = rng.choice(n, size=max_active, replace=False)
        mask = np.zeros(n, dtype=bool)
        mask[keep] = True
        w = w * mask
    return _project_simplex(w)


def _neighbour(w: np.ndarray, rng: np.random.Generator, step: float) -> np.ndarray:
    """Move a random amount of weight from one stock to another."""
    n = len(w)
    i, j = rng.integers(0, n), rng.integers(0, n)
    if i == j:
        return w
    nw = w.copy()
    delta = rng.uniform(0, step)
    move = min(delta, nw[i])
    nw[i] -= move
    nw[j] += move
    return _project_simplex(nw)


# ---------------------------------------------------------------------------
# Result container
# ---------------------------------------------------------------------------
@dataclass
class OptResult:
    method: str
    weights: np.ndarray
    score: float
    history: list[float] = field(default_factory=list)
    iterations: int = 0
    metrics: dict = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Hill Climbing (with optional random restarts)
# ---------------------------------------------------------------------------
def hill_climbing(problem: PortfolioProblem, *, iterations: int = 4000,
                  restarts: int = 8, step: float = 0.15,
                  neighbours_per_iter: int = 12, seed: int = 0) -> OptResult:
    rng = np.random.default_rng(seed)
    n = problem.n
    best_w, best_s = None, -np.inf
    history: list[float] = []

    for r in range(restarts):
        w = random_solution(n, rng, max_active=max(problem.profile.min_holdings, 5))
        s = problem.objective(w)
        for _ in range(iterations // restarts):
            improved = False
            # Examine several neighbours, take the steepest ascent.
            cand_best_w, cand_best_s = w, s
            for _ in range(neighbours_per_iter):
                nw = _neighbour(w, rng, step)
                ns = problem.objective(nw)
                if ns > cand_best_s:
                    cand_best_w, cand_best_s, improved = nw, ns, True
            if improved:
                w, s = cand_best_w, cand_best_s
            history.append(max(best_s, s))
            if not improved:
                break  # local optimum for this restart
        if s > best_s:
            best_w, best_s = w, s

    return OptResult("Hill Climbing", best_w, best_s, history,
                     len(history), problem.metrics(best_w))


# ---------------------------------------------------------------------------
# Simulated Annealing
# ---------------------------------------------------------------------------
def simulated_annealing(problem: PortfolioProblem, *, iterations: int = 12000,
                        t_start: float = 1.0, t_end: float = 1e-3,
                        step: float = 0.20, seed: int = 0) -> OptResult:
    rng = np.random.default_rng(seed)
    n = problem.n

    w = random_solution(n, rng, max_active=max(problem.profile.min_holdings, 5))
    s = problem.objective(w)
    best_w, best_s = w.copy(), s
    history = [best_s]

    # Geometric cooling schedule.
    cooling = (t_end / t_start) ** (1.0 / iterations)
    T = t_start
    for _ in range(iterations):
        nw = _neighbour(w, rng, step)
        ns = problem.objective(nw)
        d = ns - s
        if d > 0 or rng.random() < np.exp(d / max(T, 1e-9)):
            w, s = nw, ns
            if s > best_s:
                best_w, best_s = w.copy(), s
        history.append(best_s)
        T *= cooling

    return OptResult("Simulated Annealing", best_w, best_s, history,
                     len(history), problem.metrics(best_w))


# ---------------------------------------------------------------------------
# Experimental comparison
# ---------------------------------------------------------------------------
def compare(problem: PortfolioProblem, seed: int = 0) -> dict[str, OptResult]:
    """Run both optimisers and return their results keyed by method."""
    hc = hill_climbing(problem, seed=seed)
    sa = simulated_annealing(problem, seed=seed)
    return {hc.method: hc, sa.method: sa}
