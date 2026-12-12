"""Shared rules and bounded runtime; no referee internals are accessed."""
from math import tanh
from time import perf_counter

from TeamXX import (ATTACKER, CASTLE, CENTER, DEFENDER, EDGE, INITIAL, KING,
                    NEIGHBORS, RAYS, WIN, _Timeout, apply_move, capture_candidate,
                    encode, escape_targets, evaluate, legal_moves, outcome)


def side_sign(attacker):
    return 1 if attacker else -1


def terminal_value(board, attacker, history):
    """Return side-to-move value in [-1,1], or None; wins precede draws."""
    value = outcome(board)
    if value is not None:
        return side_sign(attacker) * value / WIN
    if (board, attacker) in history or not legal_moves(board, attacker):
        return 0.0
    return None


def immediate_wins(board, attacker, check=lambda: None):
    """Exact one-move wins. Filter impossible moves before applying the rules."""
    result = []
    own = WIN * side_sign(attacker)
    for move in legal_moves(board, attacker):
        check()
        if not (capture_candidate(board, move) or
                (board[move[0]] == KING and move[1] in EDGE)):
            continue
        if outcome(apply_move(board, move)) == own:
            result.append(move)
    return result


def root_safe_moves(board, attacker, moves, history, check):
    """Exact root shield shared by B-J; still needs time to finish checking.

    It removes immediate losses only when a non-losing alternative is verified.
    It never invents a move or overrides official adjudication.
    """
    winners = immediate_wins(board, attacker, check)
    if winners:
        return winners
    if not immediate_wins(board, not attacker, check):
        return moves
    safe = []
    for move in moves:
        check()
        child = apply_move(board, move)
        end = outcome(child)
        if end == WIN * side_sign(attacker):
            return [move]
        if end is not None or (child, not attacker) in history:
            if end is None:
                safe.append(move)
            continue
        if not immediate_wins(child, not attacker, check):
            safe.append(move)
    return safe or moves


def route_distance(board, king):
    """Rook-move distance to an edge with other pieces fixed, capped at 6."""
    frontier = {king}
    visited = {king}
    for distance in range(1, 7):
        following = set()
        for start in frontier:
            for ray in RAYS[start]:
                for square in ray:
                    if board[square] not in (0, CASTLE) and square != king:
                        break
                    if square == CENTER:
                        continue
                    if square in EDGE:
                        return distance
                    if square not in visited:
                        following.add(square)
        if not following:
            break
        visited.update(following)
        frontier = following
    return 6


def features(board):
    """16 attacker-oriented, bounded-ish handcrafted state features.

    Shared learning input is explicitly engineered, not raw-board AlphaZero.
    No source of hidden state, labels or opponent information is used.
    """
    king = board.find(bytes((KING,)))
    a, d = board.count(ATTACKER), board.count(DEFENDER)
    if king < 0:
        return [1., a / 16, d / 8] + [0.] * 13
    kr, kc = divmod(king, 9)
    near_a = sum(board[n] == ATTACKER for n in NEIGHBORS[king])
    near_d = sum(board[n] == DEFENDER for n in NEIGHBORS[king])
    mobility = 0
    ray_blocks = []
    for ray in RAYS[king]:
        blocker = 0
        for square in ray:
            if board[square] not in (0, CASTLE):
                blocker = board[square]
                break
            mobility += square != CENTER
        ray_blocks.append(blocker)
    attackers = [i for i, p in enumerate(board) if p == ATTACKER]
    proximity = sum(1 / (1 + abs(i//9-kr) + abs(i%9-kc)) for i in attackers) / 8
    edge_a = sum(i in EDGE for i in attackers) / 16
    quadrants = len({(i//9 >= kr, i%9 >= kc) for i in attackers}) / 4
    return [
        1., a/16, d/8, min(kr, kc, 8-kr, 8-kc)/4,
        len(escape_targets(board))/4, mobility/16, near_a/4, near_d/4,
        route_distance(board, king)/6, proximity, edge_a, quadrants,
        sum(p == ATTACKER for p in ray_blocks)/4,
        sum(p == DEFENDER for p in ray_blocks)/4,
        float(king == CENTER), float(king in NEIGHBORS[CENTER]),
    ]


def spatial_score(board, board_features=None):
    """Spatial weighting of features 8/11/12/13 (C).

    ``board_features`` lets the caller choose a feature backend; the default is
    the legacy one, so round-1 behaviour stays reproducible.
    """
    end = outcome(board)
    if end is not None:
        return end
    f = (board_features or features)(board)
    return evaluate(board) + 210*f[8] + 180*f[12] + 60*f[11] - 110*f[13]


class BudgetPlayer:
    """Competition runtime: no training, disk writes, threads or background jobs.

    Construct a fresh object per game. Reuse is conservative: budget never resets.
    Optional configuration is for validation/training harnesses only.
    """
    def __init__(self, time_budget=58., move_time=1., max_depth=64, seed=20261206):
        self.time_budget = min(58., max(0., float(time_budget)))
        self.move_time = max(0., float(move_time))
        self.max_depth = max_depth
        self.seed = seed
        self.spent = 0.
        self.history = set()
        self.deadline = 0.
        self.nodes = 0
        self.last_stats = {}
        self._root_moves = []

    def check(self):
        if perf_counter() >= self.deadline:
            raise _Timeout

    def play_attacker(self, board):
        return self._play(board, True, perf_counter())

    def play_defender(self, board):
        return self._play(board, False, perf_counter())

    def _play(self, input_board, attacker, started):
        self.nodes = 0
        self.last_stats = {}
        best = None
        try:
            board = encode(input_board)
            moves = legal_moves(board, attacker)
            if not moves:
                return []
            best = moves[0]
            self.fallback = best
            self.deadline = started + max(
                0., min(self.move_time, max(0., self.time_budget-self.spent)/30) - .003)
            if not self.history and not attacker:
                for move in legal_moves(INITIAL, True):
                    self.check()
                    if apply_move(INITIAL, move) == board:
                        self.history.add((INITIAL, True))
                        break
            history = self.history - {(board, attacker)}
            try:
                # Save a complete shallow fallback before the algorithm starts.
                score = -float("inf")
                for move in moves:
                    self.check()
                    child = apply_move(board, move)
                    end = outcome(child)
                    value = side_sign(attacker) * (end if end is not None else evaluate(child))
                    if end is None and (child, not attacker) in history:
                        value = 0
                    if value > score:
                        score, best = value, move
                        self.fallback = best
                    if end == side_sign(attacker) * WIN:
                        break
                if outcome(apply_move(board, best)) != side_sign(attacker)*WIN:
                    safe = root_safe_moves(board, attacker, moves, history, self.check)
                    if best not in safe:
                        best = safe[0]
                    self._root_moves = safe
                    self.fallback = best
                    chosen = self.choose(board, attacker, history)
                    if chosen in safe:
                        best = chosen
            except _Timeout:
                # Algorithms update fallback only after verified/finished work.
                candidate = getattr(self, "fallback", None)
                if candidate in moves:
                    best = candidate
            self.history.add((board, attacker))
            self.history.add((apply_move(board, best), not attacker))
            return [list(divmod(i, 9)) for i in best]
        except _Timeout:
            # Deadline can also expire during opening-history recovery.
            if best is None:
                return []
            self.history.add((board, attacker))
            self.history.add((apply_move(board, best), not attacker))
            return [list(divmod(i, 9)) for i in best]
        finally:
            elapsed = perf_counter()-started
            self.spent += elapsed
            self.last_stats.update(elapsed=elapsed, total_elapsed=self.spent,
                                   nodes=self.nodes)

    def choose(self, board, attacker, history):
        raise NotImplementedError
