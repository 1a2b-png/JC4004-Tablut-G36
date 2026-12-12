"""Adversarial MCTS. Values are always stored from the attacker's perspective."""
from math import log, sqrt, tanh, exp
import random

from candidates.common import (BudgetPlayer, WIN, _Timeout, apply_move,
                               evaluate, immediate_wins, legal_moves, outcome,
                               side_sign, terminal_value)


class Node:
    def __init__(self, board, attacker, prior=1.):
        self.board = board
        self.attacker = attacker
        self.prior = prior
        self.visits = 0
        self.value_sum = 0.
        self.children = {}
        self.pending = None
        self.leaf_value = 0.

    @property
    def mean(self):
        return self.value_sum/self.visits if self.visits else 0.


class MCTSPlayer(BudgetPlayer):
    """E: progressive-widening UCT, heuristic priors and tactical rollouts."""
    hybrid = False
    neural = False

    def __init__(self, *args, simulations=100000, rollout_depth=6, **kwargs):
        super().__init__(*args, **kwargs)
        self.simulations = simulations
        self.rollout_depth = rollout_depth
        self.rng = random.Random(self.seed)
        self.root = None

    def expand(self, node, root_moves=None):
        moves = list(root_moves) if root_moves is not None else legal_moves(node.board, node.attacker)
        if not moves:
            node.pending = []
            node.leaf_value = 0.
            return
        sign = side_sign(node.attacker)
        ranked = []
        for move in moves:
            self.check()
            child = apply_move(node.board, move)
            ranked.append((move, child, tanh(sign*evaluate(child)/1000)))
        weights = [exp(value*2) for _, _, value in ranked]
        denominator = sum(weights)
        node.pending = [(move, child, weight/denominator)
                        for (move, child, _), weight in zip(ranked, weights)]
        node.pending.sort(key=lambda item: item[2], reverse=True)
        node.leaf_value = tanh(evaluate(node.board)/1000)

    def tactical_leaf(self, board, attacker, path, depth=2, alpha=-1., beta=1.):
        self.check()
        self.nodes += 1
        value = terminal_value(board, attacker, path)
        if value is not None:
            return value*side_sign(attacker)
        if depth == 0:
            return tanh(evaluate(board)/1000)
        sign = side_sign(attacker)
        actions = legal_moves(board, attacker)
        # A genuine full-width short minimax leaf, with alpha-beta pruning.
        ordered = []
        for move in actions:
            self.check()
            child = apply_move(board, move)
            ordered.append((sign*evaluate(child), child))
        ordered.sort(key=lambda item: item[0], reverse=True)
        best = -1. if attacker else 1.
        path = path | {(board, attacker)}
        for _, child in ordered:
            value = self.tactical_leaf(child, not attacker, path, depth-1, alpha, beta)
            if attacker:
                best = max(best, value)
                alpha = max(alpha, best)
            else:
                best = min(best, value)
                beta = min(beta, best)
            if alpha >= beta:
                break
        return best

    def rollout(self, board, attacker, history):
        if self.hybrid:
            return self.tactical_leaf(board, attacker, history)
        path = set(history)
        for _ in range(self.rollout_depth):
            self.check()
            value = terminal_value(board, attacker, path)
            if value is not None:
                return value*side_sign(attacker)
            moves = legal_moves(board, attacker)
            wins = immediate_wins(board, attacker, self.check)
            if wins:
                return float(side_sign(attacker))
            candidates = self.rng.sample(moves, min(6, len(moves)))
            move = max(candidates, key=lambda action: side_sign(attacker)*evaluate(apply_move(board, action)))
            path.add((board, attacker))
            board = apply_move(board, move)
            attacker = not attacker
        return tanh(evaluate(board)/1000)

    def simulate(self, root, history):
        node = root
        path = set(history)
        traversed = []
        while True:
            self.check()
            traversed.append(node)
            value = terminal_value(node.board, node.attacker, path)
            if value is not None:
                value *= side_sign(node.attacker)
                break
            if node.pending is None:
                self.expand(node)
                value = (node.leaf_value if self.neural else
                         self.rollout(node.board, node.attacker, path))
                break
            path.add((node.board, node.attacker))
            width = len(node.children) if self.neural else max(1, int(2*sqrt(node.visits+1)))
            if node.pending and (self.neural or len(node.children) < width):
                move, board, prior = node.pending.pop(0)
                child = Node(board, not node.attacker, prior)
                node.children[move] = child
                node = child
                continue
            if not node.children:
                value = node.leaf_value
                break
            sign = side_sign(node.attacker)
            def ucb(child):
                if self.neural:
                    bonus = 1.5*child.prior*sqrt(node.visits+1)/(1+child.visits)
                else:
                    bonus = 1.2*sqrt(log(node.visits+2)/(child.visits+1))
                    bonus += .25*child.prior/(1+child.visits)
                return sign*child.mean+bonus
            node = max(node.children.values(), key=ucb)
        for item in traversed:
            item.visits += 1
            item.value_sum += value
        self.nodes += 1

    def tree(self, board, attacker, history, moves=None, count=None, root_noise=None):
        self.root = Node(board, attacker)
        self.expand(self.root, moves)
        if root_noise is not None and self.root.children:
            # Training-only exploration. Inference never injects this noise.
            values = root_noise(len(self.root.children))
            for child, noise in zip(self.root.children.values(), values):
                child.prior = .75*child.prior+.25*float(noise)
        for _ in range(self.simulations if count is None else count):
            self.simulate(self.root, history)
            if self.root.children:
                self.fallback = max(self.root.children, key=lambda m: self.root.children[m].visits)
        return self.root

    def choose(self, board, attacker, history):
        try:
            self.tree(board, attacker, history, self._root_moves)
        finally:
            self.last_stats.update(simulations=0 if self.root is None else self.root.visits,
                                   tree_children=0 if self.root is None else len(self.root.children))
        return self.fallback


class HybridPlayer(MCTSPlayer):
    """F: same UCT allocation, full-width two-ply minimax leaf evaluation."""
    hybrid = True
