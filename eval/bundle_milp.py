"""Independent mixed integer formulation for selected pairing audits. SciPy only at generation."""

from itertools import combinations

from backend.bundle import compatibility


def audit(plan, pools):
    import numpy as np
    from scipy.optimize import Bounds, LinearConstraint, milp
    from scipy.sparse import coo_matrix

    if any(not pool for pool in pools):
        return None
    # One binary x per item. Nonnegative y variables transport one unit between
    # the selected items of each slot pair. Integer x forces every y to zero or one.
    items = [o for pool in pools for o in pool]
    offset = {o.pid: i for i, o in enumerate(items)}
    value = [-o.score for o in items]
    upper = [1] * len(items)
    lo, hi, rows, cols, weights = [], [], [], [], []

    def constraint(entries, lower, cap):
        for idx, amount in entries:
            rows.append(len(lo))
            cols.append(idx)
            weights.append(amount)
        lo.append(lower)
        hi.append(cap)

    constraint(((i, o.price) for i, o in enumerate(items)), 0, plan.limit)
    for pool in pools:
        constraint(((offset[o.pid], 1) for o in pool), 1, 1)
    for group, other in combinations(pools, 2):
        pair = {}
        for left in group:
            for right in other:
                a, b = left.product, right.product
                pair[left.pid, right.pid] = len(value)
                value.append(-compatibility(a, b, plan))
                blocked = (
                    (plan.same_color and a["color"] != b["color"])
                    or (plan.different_colors and a["color"] == b["color"])
                    or (plan.same_brand and a["brand"] != b["brand"])
                    or (plan.different_brands and a["brand"] == b["brand"])
                )
                upper.append(int(not blocked))
        for left in group:
            constraint([(offset[left.pid], -1)] + [(pair[left.pid, right.pid], 1) for right in other], 0, 0)
        for right in other:
            constraint([(offset[right.pid], -1)] + [(pair[left.pid, right.pid], 1) for left in group], 0, 0)
    matrix = coo_matrix((weights, (rows, cols)), shape=(len(lo), len(value))).tocsc()
    result = milp(
        value,
        integrality=[1] * len(items) + [0] * (len(value) - len(items)),
        bounds=Bounds(np.zeros(len(value)), upper),
        constraints=LinearConstraint(matrix, lo, hi),
        options={"mip_rel_gap": 0.0},
    )
    if result.status == 2:
        return None
    if not result.success:
        raise ValueError(f"Incomplete MILP solve: {result.message}")
    chosen = [p.product for p, x in zip(items, result.x[: len(items)], strict=True) if x > 0.5]
    if not plan.valid(chosen):
        raise ValueError("Invalid MILP solution")
    return round(-result.fun)
