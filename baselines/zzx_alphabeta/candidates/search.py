"""Distinct search policies B/C/D, and learned evaluators G/H."""
from candidates.common import (BudgetPlayer, WIN, _Timeout, apply_move,
                               capture_candidate, evaluate, immediate_wins,
                               legal_moves, outcome, side_sign, spatial_score)
from candidates.features_v2 import board_features as symmetric_features


class SearchPlayer(BudgetPlayer):
    mode = "balanced"
    extension_budget = 2

    def score(self, board):
        return evaluate(board)

    def choose(self, board, attacker, history):
        self.table = {}
        self.order = {}
        self.history_order = {}
        self.completed_depth = 0
        self.researches = self.reductions = self.extensions = 0
        try:
            for depth in range(1, self.max_depth+1):
                value, move = self.search(board, attacker, depth, -2*WIN, 2*WIN,
                                          set(history), self.extension_budget, root=True)
                if move is not None:
                    self.fallback = move
                    self.completed_depth = depth
                if value >= WIN:
                    break
        finally:
            self.last_stats.update(completed_depth=self.completed_depth,
                                   researches=self.researches, reductions=self.reductions,
                                   threat_extensions=self.extensions)
        return self.fallback

    def search(self, board, attacker, depth, alpha, beta, path, extensions, root=False):
        self.check()
        self.nodes += 1
        sign = side_sign(attacker)
        end = outcome(board)
        if end is not None:
            return sign*end, None
        position = (board, attacker)
        if position in path:
            return 0, None
        moves = self._root_moves if root else legal_moves(board, attacker)
        if not moves:
            return 0, None
        if self.mode == "tactical" and not root:
            wins = immediate_wins(board, attacker, self.check)
            if wins:
                return WIN, wins[0]
            if depth <= 0 and extensions > 0 and immediate_wins(board, not attacker, self.check):
                depth = 1
                extensions -= 1
                self.extensions += 1
        if depth <= 0:
            return max(-WIN+1, min(WIN-1, sign*self.score(board))), None
        original_alpha = alpha
        original_beta = beta
        key = (position, depth, extensions, frozenset(path))
        entry = self.table.get(key)
        if entry:
            value, bound, move = entry
            if bound == "exact":
                return value, move
            if bound == "lower":
                alpha = max(alpha, value)
            else:
                beta = min(beta, value)
            if alpha >= beta:
                return value, move
        preferred = self.order.get(position)
        ordered = sorted(moves, key=lambda move: (
            move == preferred, capture_candidate(board, move),
            self.history_order.get((attacker, move), 0)), reverse=True)
        best = -2*WIN
        best_move = None
        path.add(position)
        try:
            for index, move in enumerate(ordered):
                self.check()
                child = apply_move(board, move)
                tactical = capture_candidate(board, move) or board[move[0]] == 3
                if self.mode == "selective" and index:
                    reduction = int(depth >= 3 and index >= 5 and not tactical and not root)
                    if reduction:
                        self.reductions += 1
                    value = -self.search(child, not attacker, depth-1-reduction,
                                         -alpha-1, -alpha, path, extensions)[0]
                    if reduction and value > alpha:
                        self.researches += 1
                        value = -self.search(child, not attacker, depth-1,
                                             -alpha-1, -alpha, path, extensions)[0]
                    if alpha < value < beta:
                        self.researches += 1
                        value = -self.search(child, not attacker, depth-1,
                                             -beta, -alpha, path, extensions)[0]
                else:
                    value = -self.search(child, not attacker, depth-1,
                                         -beta, -alpha, path, extensions)[0]
                if value > best:
                    best, best_move = value, move
                alpha = max(alpha, best)
                if alpha >= beta:
                    hkey = (attacker, move)
                    self.history_order[hkey] = min(10000, self.history_order.get(hkey, 0)+depth*depth)
                    break
        finally:
            path.remove(position)
        self.order[position] = best_move
        if len(self.table) < 20000:
            bound = "upper" if best <= original_alpha else "lower" if best >= original_beta else "exact"
            self.table[key] = best, bound, best_move
        return best, best_move


class TacticalPlayer(SearchPlayer):
    mode = "tactical"


class SpatialPlayer(SearchPlayer):
    mode = "spatial"

    def score(self, board):
        # Symmetric feature backend: quadrant occupancy no longer depends on the
        # orientation of the board, so equivalent positions score identically.
        return spatial_score(board, symmetric_features)


class SelectivePlayer(SearchPlayer):
    mode = "selective"
