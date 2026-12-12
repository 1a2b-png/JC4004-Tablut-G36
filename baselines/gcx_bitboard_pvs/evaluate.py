"""The four fixed, training-free Tablut evaluators, from Defender's view."""

from board import A, EDGE, EMPTY, RAYS, THRONE, X


DISTANCE = tuple(min(i // 9, 8 - i // 9, i % 9, 8 - i % 9) for i in range(81))


def _capture_patterns(king):
    adjacent = tuple(ray[0] if ray else -1 for ray in RAYS[king])
    if king == THRONE:
        return (adjacent,)
    if THRONE in adjacent:
        return (tuple(sq for sq in adjacent if sq != THRONE),)
    return tuple((adjacent[i], adjacent[i + 2]) for i in (0, 1)
                 if adjacent[i] >= 0 and adjacent[i + 2] >= 0)


CAPTURE_PATTERNS = tuple(_capture_patterns(i) for i in range(81))


def _can_slide_from_attacker(cells, dest, exclude):
    for ray in RAYS[dest]:
        for sq in ray:
            occupant = cells[sq]
            if occupant == EMPTY or occupant == X:
                continue
            if occupant == A and sq not in exclude:
                return True
            break
    return False


def pressure(cells, king):
    best = 0
    for required in CAPTURE_PATTERNS[king]:
        occupied = {sq for sq in required if cells[sq] == A}
        fillable = sum(cells[sq] == EMPTY and _can_slide_from_attacker(cells, sq, occupied)
                       for sq in required)
        best = max(best, 6 * len(occupied) + 10 * fillable)
    return best


def _king_reaches_edge(cells, king, initial_landing):
    """BFS capped at four hypothetical legal slides with all other pieces held still."""
    visited = {king, *initial_landing}
    layer = initial_landing
    for distance in (2, 3, 4):
        next_layer = []
        for src in layer:
            for ray in RAYS[src]:
                for sq in ray:
                    if sq == king:  # Now vacant, and already visited; may be crossed.
                        continue
                    occupant = cells[sq]
                    if occupant == X:
                        continue
                    if occupant != EMPTY:
                        break
                    if sq in EDGE:
                        return distance
                    if sq not in visited:
                        visited.add(sq)
                        next_layer.append(sq)
        if not next_layer:
            break
        layer = next_layer
    return 4  # The corresponding distance bonus is zero at four or beyond.


def evaluate(state, variant, *, weights=(6, 3, 2, 4, 8, 6), pressure_scale=100):
    king, attackers, defenders = state.king_and_counts()
    if king < 0:
        raise ValueError("Terminal positions must be scored by the referee rules")
    cells = state.cells
    options = []
    exits = 0
    for ray in RAYS[king]:
        for sq in ray:
            occupant = cells[sq]
            if occupant == X:
                continue
            if occupant != EMPTY:
                break
            options.append(sq)
            if sq in EDGE:
                exits += 1
    defend_w, attack_w, mobility_w, distance_w, open_w, slides_w = weights
    score = defend_w * (defenders - 8) + attack_w * (16 - attackers)
    score += mobility_w * min(len(options), 12)
    if variant in (1, 3):
        slides = 1 if exits else _king_reaches_edge(cells, king, options)
        score += open_w * exits + slides_w * (4 - slides)
    else:
        score += distance_w * (4 - DISTANCE[king])
    if variant in (2, 3):
        score -= pressure(cells, king) * pressure_scale // 100
    return score
