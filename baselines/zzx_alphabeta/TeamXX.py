"""JC4004 Tablut search player (Python 3.12, standard library only).

Rename to Team<your number>.py for submission. No I/O, threads, training,
external files or third-party dependencies are needed. AI-assisted source:
review, understand and acknowledge this assistance in the project report.
"""

from time import perf_counter

EMPTY, ATTACKER, DEFENDER, KING, CASTLE = 0, 1, 2, 3, 4
CENTER = 40
WIN = 1_000_000
SYMBOLS = {'.': EMPTY, 'A': ATTACKER, 'D': DEFENDER, 'K': KING, 'X': CASTLE}
EDGE = frozenset(i for i in range(81) if i // 9 in (0, 8) or i % 9 in (0, 8))
INITIAL = bytes(SYMBOLS[c] for c in (
    '...AAA...' '....A....' '....D....' 'A...D...A' 'AADDKDDAA'
    'A...D...A' '....D....' '....A....' '...AAA...'))


def _rays(square):
    row, col = divmod(square, 9)
    return (tuple(range(square - 9, -1, -9)),
            tuple(range(square + 9, 81, 9)),
            tuple(row * 9 + c for c in range(col - 1, -1, -1)),
            tuple(row * 9 + c for c in range(col + 1, 9)))


RAYS = tuple(_rays(i) for i in range(81))
NEIGHBORS = tuple(tuple(ray[0] for ray in rays if ray) for rays in RAYS)
CAPTURE_PAIRS = tuple(tuple((ray[0], ray[1]) for ray in rays if len(ray) >= 2)
                      for rays in RAYS)


def encode(board):
    """Make an immutable private copy; never mutate the framework's input."""
    return bytes(SYMBOLS[cell] for row in board for cell in row)


def legal_moves(board, attacker):
    own = (ATTACKER,) if attacker else (DEFENDER, KING)
    moves = []
    for source, piece in enumerate(board):
        if piece not in own:
            continue
        for ray in RAYS[source]:
            for target in ray:
                if board[target] not in (EMPTY, CASTLE):
                    break
                if target != CENTER:
                    moves.append((source, target))
    return moves


def apply_move(board, move):
    """Apply a legal move; decide all captures from the post-move snapshot."""
    source, target = move
    result = bytearray(board)
    piece = result[source]
    result[source] = CASTLE if source == CENTER else EMPTY
    result[target] = piece
    captured = []
    for victim, partner in CAPTURE_PAIRS[target]:
        enemy, beyond = result[victim], result[partner]
        if piece in (DEFENDER, KING):
            if enemy == ATTACKER and beyond in (DEFENDER, KING, CASTLE):
                captured.append(victim)
        elif enemy == DEFENDER:
            normal = beyond in (ATTACKER, CASTLE)
            special = (partner == CENTER and beyond == KING and
                       sum(result[n] == ATTACKER for n in NEIGHBORS[CENTER]) == 3)
            if normal or special:
                captured.append(victim)
        elif enemy == KING:
            if victim == CENTER or victim in NEIGHBORS[CENTER]:
                caught = all(result[n] in (ATTACKER, CASTLE)
                             for n in NEIGHBORS[victim])
            else:
                caught = beyond == ATTACKER
            if caught:
                captured.append(victim)
    for square in captured:
        result[square] = EMPTY
    return bytes(result)


def capture_candidate(board, move):
    """Cheap conservative capture filter; exact resolution stays in apply_move.

    False means no piece can be captured. True may overestimate (especially
    castle/king captures); this is ordering/filtering, never rule adjudication.
    The source square cannot serve as the supporting piece after it is vacated.
    """
    source, target = move
    piece = board[source]
    for victim, partner in CAPTURE_PAIRS[target]:
        if partner == source:
            continue
        enemy, beyond = board[victim], board[partner]
        if piece == ATTACKER:
            if enemy == KING:
                return True
            if enemy == DEFENDER and (beyond in (ATTACKER, CASTLE) or
                                      (partner == CENTER and beyond == KING)):
                return True
        elif enemy == ATTACKER and beyond in (DEFENDER, KING, CASTLE):
            return True
    return False


def outcome(board):
    """Attacker-relative terminal score, or None. Draws require turn/history."""
    king = board.find(bytes((KING,)))
    if king < 0:
        return WIN
    if king in EDGE or board.count(ATTACKER) < 2:
        return -WIN
    return None


def escape_targets(board):
    king = board.find(bytes((KING,)))
    if king < 0:
        return ()
    targets = []
    for ray in RAYS[king]:
        for square in ray:
            if board[square] not in (EMPTY, CASTLE):
                break
            if square in EDGE:
                targets.append(square)
    return tuple(targets)


def evaluate(board):
    """Attacker-relative material, king safety, mobility and escape geometry."""
    terminal = outcome(board)
    if terminal is not None:
        return terminal
    king = board.index(KING)
    row, col = divmod(king, 9)
    attackers = board.count(ATTACKER)
    defenders = board.count(DEFENDER)
    lanes = len(escape_targets(board))
    mobility = 0
    for ray in RAYS[king]:
        for square in ray:
            if board[square] not in (EMPTY, CASTLE):
                break
            mobility += square != CENTER
    adjacent_a = sum(board[n] == ATTACKER for n in NEIGHBORS[king])
    adjacent_d = sum(board[n] == DEFENDER for n in NEIGHBORS[king])
    # Blocked edge access matters more than the king's geometric distance alone.
    edge_distance = min(row, col, 8 - row, 8 - col)
    score = (85 * attackers - 135 * defenders + 32 * adjacent_a
             - 18 * adjacent_d + 22 * edge_distance - 7 * mobility
             - 650 * lanes - (600 if lanes > 1 else 0))
    for square, piece in enumerate(board):
        if piece == ATTACKER:
            r, c = divmod(square, 9)
            score += max(0, 12 - 2 * (abs(r - row) + abs(c - col)))
    return score


class _Timeout(Exception):
    pass


class Player:
    """Iterative-deepening alpha-beta with repetition-safe caching.

    Public no-argument construction uses a conservative 58-second lifetime
    allowance, leaving 2 seconds for framework/clock overhead. A fresh Player
    per game is recommended. Reusing an instance never resets its allowance.
    Optional arguments exist only for reproducible local experiments.
    """

    def __init__(self, time_budget=58.0, move_time=1.0, max_depth=64,
                 use_tt=True, use_ordering=True, quiescence_depth=2):
        self.time_budget = min(58.0, max(0.0, float(time_budget)))
        self.move_time = max(0.0, float(move_time))
        self.max_depth = max_depth
        self.use_tt = use_tt
        self.use_ordering = use_ordering
        self.quiescence_depth = quiescence_depth
        self.spent = 0.0
        self.history = set()
        self.last_stats = {}
        self.nodes = 0
        self.deadline = 0.0
        self.tt = {}
        self.preferred = {}
        self.eval_cache = {}
        self.tt_hits = self.eval_hits = self.cutoffs = 0
        self.order_history = {}
        self.generated_children = 0

    def play_attacker(self, board):
        started = perf_counter()
        return self._play(board, True, started)

    def play_defender(self, board):
        started = perf_counter()
        return self._play(board, False, started)

    def _check_time(self):
        if perf_counter() >= self.deadline:
            raise _Timeout

    def _evaluate(self, board):
        # Static evaluation depends only on the board, unlike search values.
        if self.use_tt and board in self.eval_cache:
            self.eval_hits += 1
            return self.eval_cache[board]
        value = evaluate(board)
        if self.use_tt and len(self.eval_cache) < 50000:
            self.eval_cache[board] = value
        return value

    def _ordered(self, board, attacker, moves, preferred=None, tactical_only=False):
        # Rank moves without evaluating or constructing every child. Construct
        # children only as the caller consumes them, so cutoffs really save work.
        ranked = []
        king = board.index(KING)
        kr, kc = divmod(king, 9)
        for move in moves:
            self._check_time()
            source, target = move
            candidate = capture_candidate(board, move)
            escape = board[source] == KING and target in EDGE
            if tactical_only and not candidate and not escape:
                continue
            tr, tc = divmod(target, 9)
            positional = (12 - abs(tr - kr) - abs(tc - kc) if attacker else
                          (18 - min(tr, tc, 8 - tr, 8 - tc) * 3
                           if board[source] == KING else 0))
            rank = (1_000_000 * escape + 10_000 * candidate +
                    self.order_history.get((attacker, move), 0) + positional)
            ranked.append((move, rank))
        if self.use_ordering:
            ranked.sort(key=lambda item: (item[0] == preferred, item[1]), reverse=True)
        empty_count = board.count(EMPTY)
        for move, rank in ranked:
            self._check_time()
            child = apply_move(board, move)
            self.generated_children += 1
            if tactical_only:
                captured = child.count(EMPTY) > empty_count - (move[0] == CENTER)
                if not captured and outcome(child) is None:
                    continue
            yield move, child, rank

    def _search(self, board, attacker, depth, alpha, beta, path, qleft):
        self._check_time()
        self.nodes += 1
        terminal = outcome(board)
        if terminal is not None:
            return terminal, None
        position = (board, attacker)
        if position in path:
            return 0, None
        moves = legal_moves(board, attacker)
        if not moves:
            return 0, None
        if depth <= 0 and qleft <= 0:
            return self._evaluate(board), None
        # Full history is essential: a board-only TT can incorrectly reuse a
        # score from a line with different repetition/draw possibilities.
        key = (position, frozenset(path), depth, qleft)
        original_alpha, original_beta = alpha, beta
        entry = self.tt.get(key) if self.use_tt else None
        if entry:
            self.tt_hits += 1
            value, bound, move = entry
            if bound == 'exact':
                return value, move
            if bound == 'lower':
                alpha = max(alpha, value)
            else:
                beta = min(beta, value)
            if alpha >= beta:
                return value, move
        in_danger = depth <= 0 and bool(escape_targets(board))
        children = self._ordered(board, attacker, moves, self.preferred.get(position),
                                 tactical_only=depth <= 0 and not in_danger)
        if depth <= 0:
            # At the horizon, search all evasions if the king has an open exit;
            # otherwise extend captures and terminal moves only. Stand-pat is
            # a heuristic, not an exact minimax value in this no-pass game.
            if not in_danger:
                best = self._evaluate(board)
                # Stand-pat is a bound only within our explicitly approximate
                # quiescence model, not a claim that passing is legal in Tablut.
                if (attacker and best >= beta) or (not attacker and best <= alpha):
                    return best, None
                if attacker:
                    alpha = max(alpha, best)
                else:
                    beta = min(beta, best)
            else:
                best = -WIN * 2 if attacker else WIN * 2
        else:
            best = -WIN * 2 if attacker else WIN * 2
        best_move = None
        path.add(position)
        try:
            for move, child, _ in children:
                value, _ = self._search(child, not attacker, depth - 1, alpha, beta,
                                        path, qleft - 1 if depth <= 0 else qleft)
                if (attacker and value > best) or (not attacker and value < best):
                    best, best_move = value, move
                if attacker:
                    alpha = max(alpha, best)
                else:
                    beta = min(beta, best)
                if alpha >= beta:
                    self.cutoffs += 1
                    history_key = (attacker, move)
                    self.order_history[history_key] = min(
                        5000, self.order_history.get(history_key, 0) + max(1, depth) ** 2)
                    break
        finally:
            path.remove(position)
        if best_move is not None:
            self.preferred[position] = best_move
        if self.use_tt and len(self.tt) < 30000:
            bound = ('upper' if best <= original_alpha else
                     'lower' if best >= original_beta else 'exact')
            self.tt[key] = (best, bound, best_move)
        return best, best_move

    def _play(self, input_board, attacker, started):
        depth_done, value, best = 0, None, None
        self.nodes = 0
        self.tt.clear()
        self.preferred.clear()
        self.eval_cache.clear()
        self.tt_hits = self.eval_hits = self.cutoffs = 0
        self.generated_children = 0
        self.order_history.clear()
        try:
            board = encode(input_board)
            moves = legal_moves(board, attacker)
            if not moves:
                # Official framework adjudicates no-move draws before calling
                # the next player. This sentinel is for direct callers only.
                return []
            best = moves[0]
            remaining = max(0.0, self.time_budget - self.spent)
            allowance = min(self.move_time, remaining / 30.0)
            self.deadline = started + max(0.0, allowance - 0.003)
            # A defender never receives the untouched opening board. Recover
            # that first public state only when its input is a legal successor.
            if not self.history and not attacker and remaining > .05:
                for opening_move in legal_moves(INITIAL, True):
                    if apply_move(INITIAL, opening_move) == board:
                        self.history.add((INITIAL, True))
                        break
            path = set(self.history)
            path.discard((board, attacker))
            try:
                # Incremental legal fallback: even an incomplete first search
                # keeps the best examined move rather than a fixed first move.
                fallback_value = -WIN * 2 if attacker else WIN * 2
                for candidate in moves:
                    self._check_time()
                    child = apply_move(board, candidate)
                    score = outcome(child)
                    if score is None:
                        score = 0 if (child, not attacker) in path else self._evaluate(child)
                    if ((attacker and score > fallback_value) or
                            (not attacker and score < fallback_value)):
                        best, fallback_value = candidate, score
                    if score == (WIN if attacker else -WIN):
                        value = score
                        break
                if value == (WIN if attacker else -WIN):
                    self.history.add((board, attacker))
                    self.history.add((apply_move(board, best), not attacker))
                    return [list(divmod(best[0], 9)), list(divmod(best[1], 9))]
                for depth in range(1, self.max_depth + 1):
                    candidate_value, candidate = self._search(
                        board, attacker, depth, -WIN * 2, WIN * 2,
                        path, self.quiescence_depth)
                    if candidate is not None:
                        best, value, depth_done = candidate, candidate_value, depth
                    if value == (WIN if attacker else -WIN):
                        break
            except _Timeout:
                pass
            # Board+turn history includes our inputs and our resulting boards.
            self.history.add((board, attacker))
            self.history.add((apply_move(board, best), not attacker))
            return [list(divmod(best[0], 9)), list(divmod(best[1], 9))]
        finally:
            elapsed = perf_counter() - started
            self.spent += elapsed
            self.last_stats = {'completed_depth': depth_done, 'nodes': self.nodes,
                               'score': value, 'elapsed': elapsed,
                               'total_elapsed': self.spent,
                               'tt_hits': self.tt_hits, 'evaluation_cache_hits': self.eval_hits,
                               'alpha_beta_cutoffs': self.cutoffs,
                               'generated_children': self.generated_children}
