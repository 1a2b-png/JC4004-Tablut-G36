"""Experimental G/H/I/J V2. Not registered as the default A-J candidates.

Requires an explicit checkpoint directory. Standard Player(board) public
methods are inherited; no trained weights are changed during inference.
"""
import json
from pathlib import Path

import numpy as np

from candidates.features_v2 import (
    ACTION_DIM, STATE_DIM, board_features, state_vector, action_vectors, require_schema)
from candidates.learning import MLP
from candidates.common import BudgetPlayer, side_sign
from candidates.search import SearchPlayer
from candidates.mcts import MCTSPlayer, Node
from TeamXX import apply_move, legal_moves


class GPlayer(SearchPlayer):
    def __init__(self, *args, model_dir, **kwargs):
        super().__init__(*args, **kwargs)
        data = json.loads((Path(model_dir)/"G_weights.json").read_text())
        require_schema(data)
        self.weights = np.asarray(data["weights"], dtype=float)
        if self.weights.shape != (16,) or not np.isfinite(self.weights).all():
            raise ValueError("Invalid V2 G weights")

    def score(self, board):
        return float(np.dot(self.weights, board_features(board)))*1500


class HPlayer(SearchPlayer):
    def __init__(self, *args, model_dir, **kwargs):
        super().__init__(*args, **kwargs)
        self.value = MLP.load(Path(model_dir)/"H_value.npz", STATE_DIM)
        require_schema(self.value.metadata)

    def score(self, board):
        return float(self.value.forward(state_vector(board, self.leaf_attacker))[0])*1500

    def search(self, board, attacker, *args, **kwargs):
        self.leaf_attacker = attacker
        return super().search(board, attacker, *args, **kwargs)


class IPlayer(BudgetPlayer):
    def __init__(self, *args, model_dir, **kwargs):
        super().__init__(*args, **kwargs)
        self.q = MLP.load(Path(model_dir)/"I_q.npz", ACTION_DIM)
        require_schema(self.q.metadata)

    def choose(self, board, attacker, history):
        best, done = -float("inf"), 0
        for start in range(0, len(self._root_moves), 8):
            self.check()
            moves = self._root_moves[start:start+8]
            predictions = self.q.forward(action_vectors(board, attacker, moves))
            for move, value in zip(moves, predictions):
                if value > best:
                    best, self.fallback = float(value), move
                done += 1
        self.nodes = done
        self.last_stats["q_actions"] = done
        return self.fallback


class JPlayer(MCTSPlayer):
    neural = True

    def __init__(self, *args, model_dir=None, models=None, **kwargs):
        super().__init__(*args, **kwargs)
        if models is not None:
            self.policy, self.value = models
        else:
            if model_dir is None:
                raise ValueError("Explicit V2 model directory required")
            self.policy = MLP.load(Path(model_dir)/"J_policy.npz", ACTION_DIM)
            self.value = MLP.load(Path(model_dir)/"J_value.npz", STATE_DIM)
            require_schema(self.policy.metadata)
            require_schema(self.value.metadata)

    def expand(self, node, root_moves=None):
        moves = list(root_moves) if root_moves is not None else legal_moves(node.board, node.attacker)
        if not moves:
            node.pending, node.leaf_value = [], 0.
            return
        logits = []
        for start in range(0, len(moves), 8):
            self.check()
            logits.extend(2*self.policy.forward(action_vectors(
                node.board, node.attacker, moves[start:start+8])))
        p = np.exp(np.asarray(logits)-max(logits))
        p /= p.sum()
        node.children = {}
        for move, prior in zip(moves, p):
            self.check()
            node.children[move] = Node(apply_move(node.board, move),
                                       not node.attacker, float(prior))
        node.pending = []
        node.leaf_value = float(self.value.forward(state_vector(node.board, node.attacker))[0])


PLAYERS = {"G": GPlayer, "H": HPlayer, "I": IPlayer, "J": JPlayer}
