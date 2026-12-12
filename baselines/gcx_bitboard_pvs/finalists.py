"""Frozen v2 finalists. The v1 modules and official judge stay unchanged."""

from dataclasses import replace
from time import perf_counter

from board import A, EDGE, EMPTY, RAYS, State, X
from evaluate import CAPTURE_PATTERNS
from player import Bot, COMBINATIONS
from search import _Deadline


class SplitBot:
    def __init__(self, attacker_config, defender_config):
        self.attacker = Bot(attacker_config)
        self.defender = Bot(defender_config)
        self.last_depth = self.last_nodes = 0

    def _call(self, bot, attack, board):
        result = bot.play_attacker(board) if attack else bot.play_defender(board)
        self.last_depth, self.last_nodes = bot.last_depth, bot.last_nodes
        return result

    def play_attacker(self, board):
        return self._call(self.attacker, True, board)

    def play_defender(self, board):
        return self._call(self.defender, False, board)


class ProofBot(Bot):
    """C1 remains the fallback. A separate three-second clock bank buys proofs."""

    def __init__(self, config):
        super().__init__(config)
        self.proof_bank = 3.0

    @staticmethod
    def _escape_ray(state, src):
        for ray in RAYS[src]:
            for dst in ray:
                piece = state.cells[dst]
                if piece == X:
                    continue
                if piece != EMPTY:
                    break
                if dst in EDGE:
                    return True
        return False

    def _critical(self, state):
        king, count, _ = state.king_and_counts()
        if king < 0 or king in EDGE or count <= 4:
            return True
        for squares in CAPTURE_PATTERNS[king]:
            occupancy = sum(state.cells[sq] == A for sq in squares)
            if occupancy and occupancy >= len(squares) - 1:
                return True
        # One hypothetical king move can open an actual rook ray to the edge.
        for ray in RAYS[king]:
            for dst in ray:
                self.search._check_time()
                piece = state.cells[dst]
                if piece == X:
                    continue
                if piece != EMPTY:
                    break
                if dst in EDGE:
                    return True
                undo = state.push((king, dst))
                try:
                    if self._escape_ray(state, dst):
                        return True
                finally:
                    state.pop(undo)
        return False

    def _forced(self, state, turn, goal, depth, seen):
        self.search._check_time()
        outcome = state.terminal(turn, seen)
        if outcome is not None:
            return outcome == (-1 if goal else 1)
        if depth <= 0:
            return False
        if turn == goal:
            if self.search._winning_move(state, goal) is not None:
                return True
            if depth == 1:
                return False
        key = state.key(turn)
        seen.add(key)
        try:
            for move in state.moves(turn):
                undo = state.push(move)
                try:
                    solved = self._forced(state, not turn, goal, depth - 1, seen)
                finally:
                    state.pop(undo)
                if solved == (turn == goal):
                    return solved
            return turn != goal
        finally:
            seen.remove(key)

    def _tactical_choice(self, state, attack, selected, history):
        if not self._critical(state):
            return selected
        candidates = state.moves(attack)
        if len(candidates) <= 1:
            return selected
        seen = set(history)
        seen.add(state.key(attack))

        def after(move, goal, depth):
            self.search._check_time()
            undo = state.push(move)
            try:
                return self._forced(state, not attack, goal, depth, seen)
            finally:
                state.pop(undo)

        if after(selected, attack, 2):
            return selected
        if after(selected, not attack, 3):
            # Do not reject a completed fallback on an unfinished proof. An
            # alternative that refutes this short mate is not a proven win.
            for alternative in candidates:
                if alternative != selected and not after(alternative, not attack, 3):
                    return alternative
            return selected
        for alternative in candidates:
            if alternative != selected and after(alternative, attack, 2):
                return alternative
        return selected

    def _play(self, board, attack):
        start = perf_counter()
        c = self.config
        try:
            state = State.from_board(board)
            self._confirm_history(state, attack)
            key = state.key(attack)
            self._history.discard(key)
            remaining = max(0.0, 60.0 - c.reserve - self._spent)
            available = max(0.0, remaining - self.proof_bank)
            base = available / max(c.min_turns, c.estimated_turns - self._turns)
            deadline = start + min(available, 1.5 * base)
            move = self.search.choose(state, attack, self._history, deadline, base, False)
            self.last_depth = self.search.last_depth
            self.last_nodes = self.search.last_nodes
            self.last_score = self.search.last_score
            if move is None:
                raise RuntimeError("The referee called the player without a legal move")
            proof_start = perf_counter()
            probe = min(self.proof_bank, 0.35, start + remaining - proof_start)
            if probe > 0.002 and not (self.last_score is not None and abs(self.last_score) >= 999_999):
                try:
                    self.search._hard_deadline = proof_start + probe
                    move = self._tactical_choice(state, attack, move, self._history)
                except _Deadline:
                    pass
                finally:
                    self.proof_bank = max(0.0, self.proof_bank - (perf_counter() - proof_start))
            self._history.add(key)
            state.push(move)
            self._after_own = state
            return [list(divmod(sq, 9)) for sq in move]
        finally:
            self._spent += perf_counter() - start
            self._turns += 1


def make_player(bot_id, stage="finals"):
    if stage != "finals":
        raise ValueError("These configurations are reserved for the v2 finals")
    def config(a=None, b=None, c=None, d=None, e=None):
        changes = {k: v for k, v in zip("abcde", (a, b, c, d, e)) if v is not None}
        return replace(COMBINATIONS[bot_id], version=f"{bot_id}-v2", **changes)

    if bot_id == "06":
        return Bot(config(a=1, b=1))
    if bot_id == "03":
        return SplitBot(config(), config(c=3))
    if bot_id == "10":
        return SplitBot(config(c=3, d=0, e=0), config())
    if bot_id == "04":
        return ProofBot(config())
    if bot_id == "05":
        return SplitBot(config(c=1), config())
    raise KeyError(bot_id)
