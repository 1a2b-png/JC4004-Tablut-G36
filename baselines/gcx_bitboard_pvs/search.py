"""Deadline-aware alpha-beta/PVS for the course Tablut state.

Internal scores use the side-to-move's perspective. The outward last_score
uses Defender's perspective, including for an Attacker root.
"""

from math import inf
from time import perf_counter

if __package__:
    from .board import A, ADJACENT, CAPTURE_PAIRS, D, EDGE, EMPTY, K, RAYS, SPECIAL_KING_SQUARES, X
else:
    from board import A, ADJACENT, CAPTURE_PAIRS, D, EDGE, EMPTY, K, RAYS, SPECIAL_KING_SQUARES, X


MATE = 1_000_000
WIN_THRESHOLD = MATE - 1_000
EVAL_LIMIT = WIN_THRESHOLD - 1
HINT_CAP = 32_768


class _Deadline(Exception):
    """Abort a whole iteration without publishing a partial principal move."""


class Search:
    """One search policy per player. No scores are reused across histories.

    C0 is full-window alpha-beta with simple root ordering. C1 adds ordering
    hints and cutoff history. C2 adds PVS, C3 adds a two-ply threat extension,
    and C4 combines PVS and the threat extension.
    """

    def __init__(self, c_variant, evaluator):
        if c_variant not in range(5):
            raise ValueError("Unknown C search variant")
        self.variant = c_variant
        self.evaluate = evaluator
        self.ordered = c_variant != 0
        self.pvs = c_variant in (2, 4)
        self.extensions = 2 if c_variant in (3, 4) else 0
        self.hints = {}
        self.history_weights = {}
        self.last_depth = 0
        self.last_nodes = 0
        self.last_score = None
        self.last_budget_factor = 1.0
        self._hard_deadline = inf

    def _check_time(self):
        if self._hard_deadline != inf and perf_counter() >= self._hard_deadline:
            raise _Deadline

    def _terminal_score(self, result, attack, ply):
        return result * (-1 if attack else 1) * (MATE - ply)

    def _winning_move(self, state, attack):
        """Find a verified one-move win, or return None from a legal live state.

        Geometry filters the candidate destinations only. The shared course
        move/capture/terminal implementation adjudicates each candidate.
        """
        king, attackers, _ = state.king_and_counts()
        if king < 0 or king in EDGE or attackers < 2:
            return None
        cells = state.cells
        expected = -1 if attack else 1
        for move in self._winning_candidates(state, cells, attack, king, attackers):
            self._check_time()
            token = state.push(move)
            try:
                if state.terminal(not attack) == expected:
                    return move
            finally:
                state.pop(token)
        return None

    @staticmethod
    def _winning_candidates(state, cells, attack, king, attackers):
        if attack:
            for dest in ADJACENT[king]:
                if cells[dest] != EMPTY:
                    continue
                if not any(victim == king for victim, _ in CAPTURE_PAIRS[dest]):
                    continue
                if king in SPECIAL_KING_SQUARES:
                    if not all(sq == dest or cells[sq] in (A, X) for sq in ADJACENT[king]):
                        continue
                elif not any(victim == king and cells[support] == A
                             for victim, support in CAPTURE_PAIRS[dest]):
                    continue
                for ray in RAYS[dest]:
                    for start in ray:
                        piece = cells[start]
                        if piece == A:
                            yield start, dest
                            break
                        if piece != EMPTY and piece != X:
                            break
            return

        for ray in RAYS[king]:
            for dest in ray:
                piece = cells[dest]
                if piece == X:
                    continue
                if piece != EMPTY:
                    break
                if dest in EDGE:
                    yield king, dest
        if attackers <= 5:
            # One move can remove at most four attackers. Pre-move support
            # can overestimate captures if the support moves, never certify a win.
            required = attackers - 1
            for start, dest in state.moves(False):
                if start == king and dest in EDGE:
                    continue
                if sum(cells[victim] == A and cells[support] in (D, K, X)
                       for victim, support in CAPTURE_PAIRS[dest]) >= required:
                    yield start, dest

    def _record_cutoff(self, attack, key, move, depth):
        if not self.ordered:
            return
        self._put_hint(key, move)
        history_key = (attack, *move)
        previous = self.history_weights.get(history_key, 0)
        self.history_weights[history_key] = min(32_000, previous + depth * depth + 1)

    def _put_hint(self, key, move):
        if len(self.hints) < HINT_CAP or key in self.hints:
            self.hints[key] = move

    def _order(self, state, attack, moves, key, preferred=None, root=False):
        if not root and not self.ordered:
            return moves
        if preferred is None and self.ordered:
            preferred = self.hints.get(key)
        cells = state.cells
        king, _, _ = state.king_and_counts()
        king_neighbours = ADJACENT[king] if king >= 0 else ()
        history = self.history_weights

        def priority(move):
            start, dest = move
            if move == preferred:
                return (3, 0, 0, -start, -dest)
            # Ordering only: these tests cannot suppress or adjudicate a move.
            if not attack and start == king and dest in EDGE:
                return (2, 0, 0, -start, -dest)
            tactical = 0
            if attack:
                if dest in king_neighbours:
                    tactical += 7
                tactical += 3 * sum(cells[victim] == D and cells[support] in (A, X)
                                    for victim, support in CAPTURE_PAIRS[dest])
            else:
                if start == king:
                    tactical += 2
                tactical += 3 * sum(cells[victim] == A and cells[support] in (D, K, X)
                                    for victim, support in CAPTURE_PAIRS[dest])
            learned_order = history.get((attack, start, dest), 0) if self.ordered else 0
            return (1, tactical, learned_order, -start, -dest)

        moves.sort(key=priority, reverse=True)
        return moves

    def _child_score(self, state, move, attack, depth, alpha, beta, ply, seen,
                     extend_left, first):
        self._check_time()
        token = state.push(move)
        try:
            if not self.pvs or first or beta <= alpha + 1:
                return -self._node(state, not attack, depth, -beta, -alpha,
                                   ply, seen, extend_left)
            score = -self._node(state, not attack, depth, -alpha - 1, -alpha,
                                ply, seen, extend_left)
            if alpha < score < beta:
                score = -self._node(state, not attack, depth, -beta, -alpha,
                                    ply, seen, extend_left)
            return score
        finally:
            state.pop(token)

    def _node(self, state, attack, depth, alpha, beta, ply, seen, extend_left):
        self._check_time()
        self.last_nodes += 1
        # Referee orders terminal wins before a history draw. Reuse only the
        # exact course result, not a heuristic score for a terminal board.
        result = state.terminal(attack)
        if result is not None:
            return self._terminal_score(result, attack, ply)
        key = state.key(attack)
        if key in seen:
            return 0

        if depth == 0:
            if extend_left:
                if self._winning_move(state, attack) is not None:
                    return MATE - (ply + 1)
                if self._winning_move(state, not attack) is not None:
                    # Every reply remains legal here. A quiet blockade can be
                    # the only defence, so captures are not a safe filter.
                    depth = 1
                    extend_left -= 1
            if depth == 0:
                estimate = int(self.evaluate(state))
                self._check_time()
                estimate = min(EVAL_LIMIT, max(-EVAL_LIMIT, estimate))
                return -estimate if attack else estimate

        seen.add(key)
        try:
            moves = self._order(state, attack, state.moves(attack), key)
            best = -MATE
            best_move = None
            for index, move in enumerate(moves):
                score = self._child_score(state, move, attack, depth - 1, alpha, beta,
                                          ply + 1, seen, extend_left, index == 0)
                if score > best:
                    best, best_move = score, move
                if score > alpha:
                    alpha = score
                if alpha >= beta:
                    self._record_cutoff(attack, key, move, depth)
                    return best
            if self.ordered and best_move is not None:
                self._put_hint(key, best_move)
            return best
        finally:
            seen.remove(key)

    def _iteration(self, state, attack, depth, root_moves, root_key, preferred, seen):
        moves = self._order(state, attack, root_moves.copy(), root_key, preferred, root=True)
        alpha = -MATE
        best_move = moves[0]
        for index, move in enumerate(moves):
            score = self._child_score(state, move, attack, depth - 1, alpha, MATE,
                                      1, seen, self.extensions, index == 0)
            if score > alpha:
                alpha, best_move = score, move
            # A terminal win in one ply is the greatest possible root score.
            if alpha == MATE - 1:
                break
        self._check_time()
        if self.ordered:
            self._put_hint(root_key, best_move)
        return best_move, alpha

    def choose(self, state, attack, history, hard_deadline, soft_seconds,
               adaptive=False, *, max_depth=None):
        """Choose a course-legal (source, destination) on one real turn.

        history contains real prior (board, side) keys, not the current root.
        The root is inserted once as an ancestor of hypothetical children.
        soft_seconds is the nominal time slice, hard_deadline is absolute
        perf_counter time, and max_depth optionally bounds nominal iterations.
        """
        started = perf_counter()
        self.last_depth = 0
        self.last_nodes = 0
        self.last_score = None
        self.last_budget_factor = 1.0
        self._hard_deadline = hard_deadline
        attack = bool(attack)
        moves = state.moves(attack)
        if not moves:
            return None
        fallback = moves[0]
        if len(moves) == 1 or max_depth == 0:
            return fallback
        preferred = None
        stable = 0
        try:
            self._check_time()
            immediate = self._winning_move(state, attack)
            if immediate is not None:
                self.last_depth = 1
                self.last_score = self._terminal_score(-1 if attack else 1, False, 1)
                return immediate
            threat = bool(adaptive and self._winning_move(state, not attack) is not None)
            root_key = state.key(attack)
            seen = set(history)
            seen.add(root_key)
            depth_limit = max_depth if max_depth is not None else 128
            for depth in range(1, depth_limit + 1):
                self._check_time()
                move, value = self._iteration(state, attack, depth, moves, root_key,
                                              preferred, seen)
                changed = preferred is not None and move != preferred
                stable = stable + 1 if preferred == move else 0
                fallback = preferred = move
                self.last_depth = depth
                self.last_score = -value if attack else value
                if abs(value) >= WIN_THRESHOLD:
                    break
                factor = 1.0
                if adaptive:
                    if threat or changed:
                        factor = 1.4
                    elif stable >= 2:
                        factor = 0.65
                self.last_budget_factor = factor
                if soft_seconds is not None and perf_counter() - started >= soft_seconds * factor:
                    break
        except _Deadline:
            pass
        return fallback
