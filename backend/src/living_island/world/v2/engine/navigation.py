"""Plan movement using stamina spent over the whole known trip."""

from functools import cache
from heapq import heappop, heappush

from ..protocol import Coord, FailureCode
from .kernel import neighbors, path
from .state import Route, StaticMap


def economical_path(
    smap: StaticMap,
    explored: set[int],
    start: Coord,
    target: Coord,
    tick_cost: int,
) -> Route | FailureCode:
    """Keep the ordinary route unless another costs strictly less stamina."""
    ordinary = path(smap, explored, start, target)
    if isinstance(ordinary, str):
        return ordinary

    # A tile may be expanded with several different remaining budgets.
    @cache
    def edges(point: Coord) -> dict[Coord, tuple[int, int]]:
        result = {}
        for step in neighbors(point):
            if not smap.contains(step):
                continue
            if smap.index(step) not in explored:
                if step == target:
                    result[step] = (smap.step_costs["grass"], 0)
                continue
            entry = smap.cost(step)
            if entry is not None:
                climb = smap.climb_cost(point, step) if smap.index(point) in explored else 0
                result[step] = (entry, climb)
        return result

    def advance(remaining: int, entry: int, climb: int) -> tuple[int, int]:
        # Starting with zero budget charges the first moving tick. A step
        # that doesn't fit discards the remainder, just as in progress_movement.
        if entry > remaining:
            return smap.walk_budget - entry, tick_cost + climb
        return remaining - entry, climb

    point = start
    limit = units = remaining = 0
    for step in ordinary.steps:
        entry, climb = edges(point)[step]
        remaining, spent = advance(remaining, entry, climb)
        limit += spent
        units += entry
        point = step

    # Even perfect packing must pay for the shortest route's terrain units.
    min_ticks = (units + smap.walk_budget - 1) // smap.walk_budget
    if limit == min_ticks * tick_cost:
        return ordinary

    # Dijkstra on (tile, remaining budget). Among cheaper routes of equal
    # stamina, prefer less walking, then preserve the kernel's y/x pop order.
    # Positive entry costs also exclude gratuitous loops on zero-cost steps.
    initial = (start, 0)
    costs = {initial: (0, 0)}
    previous: dict[tuple[Coord, int], tuple[Coord, int]] = {}
    heap = [(0, 0, start.y, start.x, 0)]
    while heap:
        stamina, units, y, x, remaining = heappop(heap)
        point = Coord.model_construct(x=x, y=y)
        state = (point, remaining)
        if costs[state] != (stamina, units):
            continue
        if point == target:
            steps = []
            while state != initial:
                steps.append(state[0])
                state = previous[state]
            return Route(tuple(reversed(steps)))
        for step, (entry, climb) in edges(point).items():
            left, spent = advance(remaining, entry, climb)
            cost = (stamina + spent, units + entry)
            if cost[0] >= limit:
                continue
            successor = (step, left)
            if successor not in costs or cost < costs[successor]:
                costs[successor] = cost
                previous[successor] = state
                heappush(heap, (*cost, step.y, step.x, left))
    return ordinary
