from typing import Dict, List, Tuple, Optional
import itertools
import logging

logger = logging.getLogger(__name__)

ROUND_STEP = 0.1
CO2_TON_PER_MWH = 0.3


class LoadCouldNotBeMatchedError(Exception):
    pass

def _round01(x: float) -> float:
    return round(round(x / ROUND_STEP) * ROUND_STEP, 1)

def _marginal_cost(p, fuels: dict) -> float:
    t = p.type
    eff = p.efficiency

    if t == "windturbine":
        return 0.0

    if eff <= 0:
        return float("inf")

    if t == "gasfired":
        gas = fuels["gas"]
        co2 = fuels["co2"]
        return gas / eff + (CO2_TON_PER_MWH * co2)

    if t == "turbojet":
        ker = fuels["kerosine"]
        return ker / eff

    return float("inf")

def _allocation_cost(alloc: Dict[str, float], plants: Dict[str, object], fuels: dict) -> float:
    cost = 0.0
    for name, pwr in alloc.items():
        if pwr <= 0:
            continue
        plant = plants[name]
        cost += pwr * _marginal_cost(plant, fuels)
    return cost

def _allocate_dispatch_subset(
    subset: List,
    required: float,
    fuels: dict
) -> Optional[Dict[str, float]]:

    sum_pmin = _round01(sum(_round01(p.pmin) for p in subset))
    sum_pmax = _round01(sum(_round01(p.pmax) for p in subset))

    if required < sum_pmin or required > sum_pmax:
        return None

    alloc = {p.name: _round01(p.pmin) for p in subset}
    remaining = _round01(required - sum_pmin)

    ordered = sorted(subset, key=lambda p: _marginal_cost(p, fuels))

    for p in ordered:
        if remaining == 0:
            break

        current = alloc[p.name]
        headroom = _round01(p.pmax - current)
        give = min(headroom, remaining)
        give = _round01(give)

        if give > 0:
            alloc[p.name] = _round01(current + give)
            remaining = _round01(required - _round01(sum(alloc.values())))

    total = _round01(sum(alloc.values()))
    if total == required:
        return alloc

    diff = _round01(required - total)

    if diff > 0:
        for p in ordered:
            headroom = _round01(p.pmax - alloc[p.name])
            if headroom > 0:
                add = min(headroom, diff)
                add = _round01(add)
                if add > 0:
                    alloc[p.name] += add
                    diff = _round01(required - _round01(sum(alloc.values())))
                    if diff == 0:
                        return alloc

    if diff < 0:
        need = -diff
        for p in reversed(ordered):
            reducible = _round01(alloc[p.name] - p.pmin)
            if reducible > 0:
                rem = min(reducible, need)
                rem = _round01(rem)
                if rem > 0:
                    alloc[p.name] -= rem
                    need = _round01(required - _round01(sum(alloc.values())))
                    if need == 0:
                        return alloc

    if _round01(sum(alloc.values())) != required:
        return None

    return alloc


def find_production_plan(load: float, fuels, plants: List) -> Tuple[Dict[str, float], List]:
    if hasattr(fuels, "model_dump"):
        fuels = fuels.model_dump()

    load = _round01(load)
    wind_pct = fuels["wind"] / 100.0

    wind_plants = [p for p in plants if p.type == "windturbine"]
    dispatchables = [p for p in plants if p.type != "windturbine"]

    wind_outputs = [_round01(p.pmax * wind_pct) for p in wind_plants]
    n_wind = len(wind_plants)

    best_plan = None
    best_cost = float("inf")
    best_selection = None

    for mask in range(1 << n_wind):

        subset_idx = [i for i in range(n_wind) if (mask >> i) & 1]
        wsum = _round01(sum(wind_outputs[i] for i in subset_idx))

        if wsum > load:
            continue

        required = _round01(load - wsum)

        if required == 0:
            plan = {p.name: 0.0 for p in plants}
            selection = []
            for i in subset_idx:
                wp = wind_plants[i]
                plan[wp.name] = wind_outputs[i]
                selection.append(wp)

            cost = _allocation_cost(plan, {p.name: p for p in plants}, fuels)

            if cost < best_cost:
                best_plan = plan
                best_cost = cost
                best_selection = selection

            continue

        m = len(dispatchables)
        for r in range(1, m + 1):
            for comb in itertools.combinations(dispatchables, r):

                alloc = _allocate_dispatch_subset(list(comb), required, fuels)
                if alloc is None:
                    continue

                plan = {p.name: 0.0 for p in plants}
                selection = []

                for i in subset_idx:
                    wp = wind_plants[i]
                    plan[wp.name] = wind_outputs[i]
                    selection.append(wp)

                for p in comb:
                    plan[p.name] = alloc[p.name]
                    selection.append(p)

                total = _round01(sum(plan.values()))
                if total != load:
                    continue

                plant_map = {p.name: p for p in plants}
                cost = _allocation_cost(plan, plant_map, fuels)

                if cost < best_cost:
                    best_cost = cost
                    best_plan = plan
                    best_selection = selection

    if best_plan is None:
        raise LoadCouldNotBeMatchedError("Could not match load with given plants and fuels")

    return best_plan, best_selection
