"""Small NumPy neural models; trained offline, immutable during competition.

No torch/CUDA dependency. NumPy is on the supplied requirements list.
Feature engineering and small MLPs intentionally differ from full AlphaZero.

Feature schema is explicit: a checkpoint declares the schema it was trained
with, and inference uses that same backend. Old checkpoints default to the
legacy schema, so nothing is reinterpreted silently.
"""
from pathlib import Path
import json

import numpy as np

from candidates import feature_schema as fs
from candidates.common import (BudgetPlayer, WIN, apply_move, evaluate, features,
                               legal_moves, outcome, side_sign)
from candidates.mcts import MCTSPlayer, Node
from candidates.search import SearchPlayer

STATE_DIM = 17
ACTION_DIM = 39
MODEL_DIR = Path(__file__).resolve().parent / "models"


def state_vector(board, attacker, schema=None):
    """Value-network input; schema defaults to legacy for compatibility."""
    return fs.state_vector(board, attacker, schema)


def action_vector(board, attacker, move, schema=None):
    return action_vectors(board, attacker, [move], schema)[0]


def action_vectors(board, attacker, moves, schema=None):
    """Action-network input; board features are shared across the batch."""
    return fs.action_vectors(board, attacker, moves, schema)


def _reference_action_vector(board, attacker, move):
    """Unbatched reference retained for a feature-equivalence regression test."""
    source, target = move
    sr, sc = divmod(source, 9)
    tr, tc = divmod(target, 9)
    return np.asarray(features(board)+[float(side_sign(attacker)), sr/8, sc/8, tr/8, tc/8,
                                       float(board[source] == 1), float(board[source] == 3)]
                      + features(apply_move(board, move)), dtype=np.float64)



class MLP:
    def __init__(self, inputs, hidden=32, seed=0):
        rng = np.random.default_rng(seed)
        self.w1 = rng.normal(0, .15, (inputs, hidden))
        self.b1 = np.zeros(hidden)
        self.w2 = rng.normal(0, .15, hidden)
        self.b2 = np.zeros(1)
        self.updates = 0

    def forward(self, x):
        x = np.atleast_2d(x)
        hidden = np.tanh(x @ self.w1 + self.b1)
        return np.tanh(hidden @ self.w2 + self.b2[0])

    def gradients(self, x, d_output):
        x = np.atleast_2d(x)
        hidden = np.tanh(x @ self.w1+self.b1)
        output = np.tanh(hidden @ self.w2+self.b2[0])
        dz2 = np.asarray(d_output).reshape(-1)*(1-output**2)
        dh = dz2[:, None]*self.w2*(1-hidden**2)
        return [x.T @ dh, dh.sum(0), hidden.T @ dz2, np.asarray([dz2.sum()])]

    def apply(self, grads, rate):
        for weights, grad in zip((self.w1, self.b1, self.w2, self.b2), grads):
            weights -= rate*np.clip(grad, -5, 5)
        self.updates += 1

    def fit(self, x, targets, rate=.01):
        x = np.atleast_2d(x)
        targets = np.asarray(targets).reshape(-1)
        errors = self.forward(x)-targets
        self.apply(self.gradients(x, 2*errors/len(x)), rate)
        return float(np.mean(errors**2))

    def policy_step(self, x, probabilities, rate=.01):
        # logits=2*tanh(MLP); full legal-action softmax cross entropy.
        x = np.atleast_2d(x)
        logits = 2*self.forward(x)
        exp = np.exp(logits-logits.max())
        predicted = exp/exp.sum()
        targets = np.asarray(probabilities)
        self.apply(self.gradients(x, 2*(predicted-targets)), rate)
        return float(-np.sum(targets*np.log(predicted+1e-12)))

    def copy(self):
        result = MLP(self.w1.shape[0], self.w1.shape[1])
        for key in ("w1", "b1", "w2", "b2"):
            setattr(result, key, getattr(self, key).copy())
        result.updates = self.updates
        return result

    def save(self, path, metadata):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        np.savez(path, w1=self.w1, b1=self.b1, w2=self.w2, b2=self.b2,
                 updates=np.asarray(self.updates), metadata=np.asarray(json.dumps(metadata)))

    @classmethod
    def load(cls, path, inputs):
        with np.load(path, allow_pickle=False) as data:
            model = cls(inputs, data["w1"].shape[1])
            for key in ("w1", "b1", "w2", "b2"):
                setattr(model, key, data[key].copy())
            model.updates = int(data["updates"])
            model.metadata = json.loads(str(data["metadata"]))
        expected = ((inputs, model.w1.shape[1]), (model.w1.shape[1],),
                    (model.w1.shape[1],), (1,))
        for array, shape in zip((model.w1, model.b1, model.w2, model.b2), expected):
            if array.shape != shape or not np.isfinite(array).all():
                raise ValueError(f"Invalid model shape or weights in {path}")
        if model.updates <= 0:
            raise ValueError(f"Untrained checkpoint {path}")
        return model


class EvolvedPlayer(SearchPlayer):
    """G: frozen evolution-strategy weights, full alpha-beta decisions.

    ``score_mode`` selects how the evolved vector is used:

    * ``linear``   - the round-1 form, ``1500 * w·f``.
    * ``residual`` - ``evaluate(board) + scale * w·f``, so evolution only has to
      learn what the hand-written evaluation misses.
    """
    def __init__(self, *args, model_dir=MODEL_DIR, **kwargs):
        super().__init__(*args, **kwargs)
        path = Path(model_dir)/"G_weights.json"
        data = json.loads(path.read_text())
        self.weights = np.asarray(data["weights"], dtype=np.float64)
        if self.weights.shape != (16,) or not np.isfinite(self.weights).all():
            raise ValueError("Invalid G weights")
        if data.get("generations", 0) < 1:
            raise ValueError("G requires evolved weights")
        self.schema = fs.schema_of(data, default=fs.LEGACY_SCHEMA)
        self.score_mode = data.get("score_mode", "linear")
        if self.score_mode not in ("linear", "residual"):
            raise ValueError(f"Unknown G score_mode {self.score_mode!r}")
        self.residual_scale = float(data.get("residual_scale", 150.))
        if not 0 < self.residual_scale <= 1500:
            raise ValueError("Invalid G residual_scale")

    def score(self, board):
        correction = float(np.dot(self.weights, fs.board_features(board, self.schema)))
        if self.score_mode == "residual":
            return evaluate(board) + self.residual_scale*correction
        return correction*1500


class TDPlayer(SearchPlayer):
    """H: TD(lambda) value, searched with negamax.

    ``score_mode == "residual"`` means the network learns only the correction on
    top of the hand-written evaluation, which keeps the search from losing the
    domain knowledge the evaluator already encodes.
    """
    def __init__(self, *args, model_dir=MODEL_DIR, **kwargs):
        super().__init__(*args, **kwargs)
        self.value = MLP.load(Path(model_dir)/"H_value.npz", STATE_DIM)
        metadata = self.value.metadata
        self.schema = fs.schema_of(metadata, default=fs.LEGACY_SCHEMA)
        self.score_mode = metadata.get("score_mode", "value")
        if self.score_mode not in ("value", "residual"):
            raise ValueError(f"Unknown H score_mode {self.score_mode!r}")
        self.value_scale = float(metadata.get("value_scale", 1500.))
        if not 0 < self.value_scale <= 1500:
            raise ValueError("Invalid H value_scale")
        self.leaf_attacker = True

    def score(self, board):
        # The leaf's actual turn is provided in search() below.
        raw = float(self.value.forward(
            state_vector(board, self.leaf_attacker, self.schema))[0])
        if self.score_mode == "residual":
            return evaluate(board) + self.value_scale*raw
        return raw*self.value_scale

    def search(self, board, attacker, *args, **kwargs):
        self.leaf_attacker = attacker
        return super().search(board, attacker, *args, **kwargs)


class DQNPlayer(BudgetPlayer):
    """I: Double-DQN Q(s,a) as a move evaluator inside a two-ply search.

    The round-1 version returned the greedy argmax directly, which made a single
    bias decide every move and let the agent walk into immediate repetition
    draws. Here Q scores the leaf of a one-move lookahead: every legal move is
    scored against the opponent's best reply, and positions already seen in the
    game are treated as draws instead of being played again.
    """
    lookahead = 6      # candidate moves that get a full two-ply check
    batch = 8
    q_scale = 1000.    # Q values live in [-1, 1]; search values live in +-WIN

    def __init__(self, *args, model_dir=MODEL_DIR, **kwargs):
        super().__init__(*args, **kwargs)
        self.q = MLP.load(Path(model_dir)/"I_q.npz", ACTION_DIM)
        self.schema = fs.schema_of(self.q.metadata, default=fs.LEGACY_SCHEMA)
        self.lookahead = int(self.q.metadata.get("lookahead", self.lookahead))

    def q_values(self, board, attacker, moves):
        """Batched Q for ``moves``; keeps the deadline check between batches."""
        values = []
        for start in range(0, len(moves), self.batch):
            self.check()
            chunk = moves[start:start+self.batch]
            values.extend(float(v) for v in
                          self.q.forward(action_vectors(board, attacker, chunk, self.schema)))
        return values

    def position_value(self, board, attacker, history):
        """Best achievable value for ``attacker`` at ``board``, in search units."""
        end = outcome(board)
        if end is not None:
            return side_sign(attacker)*end
        if (board, attacker) in history:
            return 0.
        moves = legal_moves(board, attacker)
        if not moves:
            return 0.
        return max(self.q_values(board, attacker, moves))*self.q_scale

    def choose(self, board, attacker, history):
        moves = self._root_moves
        if not moves:
            return self.fallback
        values = self.q_values(board, attacker, moves)
        order = sorted(range(len(moves)), key=lambda i: -values[i])
        self.fallback = moves[order[0]]

        # Full two-ply check on the most promising moves only: the verified
        # fallback above already guarantees a legal, non-losing answer.
        best = -float("inf")
        for index in order[:self.lookahead]:
            self.check()
            move = moves[index]
            child = apply_move(board, move)
            # Our value is the negation of the opponent's best value at the child.
            value = -self.position_value(child, not attacker, history)
            if value > best:
                best, self.fallback = value, move
        self.nodes = len(moves)
        self.last_stats["q_actions"] = len(moves)
        return self.fallback



class PolicyValuePlayer(MCTSPlayer):
    """J: compact policy-value PUCT, not a reproduction of full AlphaZero."""
    neural = True

    def __init__(self, *args, model_dir=MODEL_DIR, models=None, **kwargs):
        super().__init__(*args, **kwargs)
        if models is None:
            self.policy = MLP.load(Path(model_dir)/"J_policy.npz", ACTION_DIM)
            self.value = MLP.load(Path(model_dir)/"J_value.npz", STATE_DIM)
        else:
            self.policy, self.value = models

    def expand(self, node, root_moves=None):
        moves = list(root_moves) if root_moves is not None else legal_moves(node.board, node.attacker)
        if not moves:
            node.pending, node.leaf_value = [], 0.
            return
        logits = []
        for move in moves:
            self.check()
            logits.append(2*float(self.policy.forward(action_vector(node.board, node.attacker, move))[0]))
        exp = np.exp(np.asarray(logits)-max(logits))
        priors = exp/exp.sum()
        # PUCT needs all priors available immediately, then allocates simulations
        # with its exploration score. Forcing each action to be visited first
        # would prevent deeper search at this game's large branching factor.
        node.children = {move: Node(apply_move(node.board, move), not node.attacker, float(prior))
                         for move, prior in zip(moves, priors)}
        node.pending = []
        node.leaf_value = float(self.value.forward(state_vector(node.board, node.attacker))[0])
