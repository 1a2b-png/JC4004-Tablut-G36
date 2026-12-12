"""Ten reproducible, training-free variants; all use the course Player interface."""

from dataclasses import dataclass
from functools import partial
from time import perf_counter

from board import A, D, K, INITIAL_BOARD, State
from evaluate import evaluate
from search import Search


@dataclass(frozen=True)
class Config:
    bot_id: str
    version: str
    a: int
    b: int
    c: int
    d: int
    e: int
    weights: tuple = (6, 3, 2, 4, 8, 6)
    pressure_scale: int = 100
    estimated_turns: int = 28
    min_turns: int = 8
    reserve: float = 1.0


_MODULES = {
    "01": (0, 0, 0, 0, 0), "02": (1, 0, 0, 0, 0),
    "03": (0, 1, 0, 0, 0), "04": (0, 0, 1, 0, 0),
    "05": (0, 0, 2, 0, 0), "06": (0, 0, 3, 0, 0),
    "07": (0, 0, 0, 1, 0), "08": (0, 0, 0, 2, 0),
    "09": (0, 0, 0, 0, 1), "10": (1, 1, 4, 3, 1),
}
COMBINATIONS = {bid: Config(bid, "v1", *modules) for bid, modules in _MODULES.items()}
INITIAL_KEY = State.from_board(INITIAL_BOARD).key(True)


class Bot:
    def __init__(self, config=None):
        self.config = config or COMBINATIONS["10"]
        self.bot_id = self.config.bot_id
        self.version = self.config.version
        self.search = Search(self.config.c, partial(evaluate, variant=self.config.d,
                             weights=self.config.weights, pressure_scale=self.config.pressure_scale))
        self._spent = 0.0
        self._turns = 0
        self._history = set()
        self._after_own = None
        self.last_depth = 0
        self.last_nodes = 0
        self.last_score = None

    @property
    def spent(self):
        return self._spent

    def play_attacker(self, board):
        return self._play(board, True)

    def play_defender(self, board):
        return self._play(board, False)

    def _confirm_history(self, state, attack):
        # A normal next callback proves the last predicted board was followed by one real reply.
        if self._after_own is None:
            if not attack:
                initial = State.from_board(INITIAL_BOARD)
                if self._is_one_reply(initial, state, True):
                    self._history.add(INITIAL_KEY)
            return
        if self._is_one_reply(self._after_own, state, not attack):
            self._history.add(self._after_own.key(not attack))
        else:
            self._history.clear()

    @staticmethod
    def _is_one_reply(before, after, attack):
        pieces = (A,) if attack else (D, K)
        source = destination = None
        for sq, (old, new) in enumerate(zip(before.cells, after.cells)):
            if old == new:
                continue
            if old in pieces:
                if source is not None:
                    return False
                source = sq
            if new in pieces:
                if destination is not None:
                    return False
                destination = sq
        if source is None or destination is None:
            return False
        if not (source // 9 == destination // 9 or source % 9 == destination % 9):
            return False
        if before.cells[source] != after.cells[destination]:
            return False
        token = before.push((source, destination))
        try:
            return before.cells == after.cells
        finally:
            before.pop(token)

    def _play(self, board, attack):
        start = perf_counter()
        c = self.config
        try:
            state = State.from_board(board, fast_state=bool(c.a), fast_rules=bool(c.b))
            self._confirm_history(state, attack)
            current_key = state.key(attack)
            self._history.discard(current_key)
            available = max(0.0, 60.0 - c.reserve - self._spent)
            base = available / max(c.min_turns, c.estimated_turns - self._turns)
            hard_deadline = start + min(available, 1.5 * base)
            result = self.search.choose(state, attack, self._history, hard_deadline,
                                        base, bool(c.e))
            self.last_depth = self.search.last_depth
            self.last_nodes = self.search.last_nodes
            self.last_score = self.search.last_score
            if result is None:
                raise RuntimeError("The referee called the player without a legal move")
            self._history.add(current_key)
            state.push(result)
            self._after_own = state
            src, dst = result
            return [list(divmod(src, 9)), list(divmod(dst, 9))]
        finally:
            self._spent += perf_counter() - start
            self._turns += 1


class Player(Bot):
    """Official-style entry point: defaults to combination 10 when imported directly."""


def make_player(bot_id, stage="preliminary"):
    if stage != "preliminary":
        raise ValueError("Use an explicit separately versioned final-round factory")
    return Bot(COMBINATIONS[bot_id])
