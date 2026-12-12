"""
Method_01 - Tablut bot (Numba-accelerated, single self-contained file).
JC4004 Computational Intelligence 2026-27.

Strategy 01: strong baseline - iterative-deepening alpha-beta with a
hand-crafted asymmetric evaluation. Rules are replicated from the official
Tablut.py and verified move-by-move against it.

Uses only numpy + numba, both listed in requirements.txt.
"""

import time
import random
import numpy as np
from numba import njit

# ---------------------------------------------------------------- constants
EMPTY, ATT, DEF, KING, CASTLE = 0, 1, 2, 3, 4
DR = np.array([-1, 0, 1, 0], dtype=np.int8)
DC = np.array([0, -1, 0, 1], dtype=np.int8)
INF = 1_000_000
WIN = 100_000

# This bot's strategy id, weights and feature flags (replaced per file).
STRATEGY = 1
MY_WEIGHTS = np.array([6.0, 9.0, 12.0, 10.0, 8.0, 1.5, 0.0, 0.0, 0.0], dtype=np.float64)
MY_FLAGS = np.array([0, 0, 0, 0, 0], dtype=np.int32)  # threat, cut, phase, pruning, multipv


def _build_zobrist():
    rng = random.Random(42)
    t = np.zeros((81, 3, 2), dtype=np.uint64)
    for sq in range(81):
        for piece in range(3):
            for turn in range(2):
                t[sq, piece, turn] = np.uint64(rng.getrandbits(64))
    return t


ZOB = _build_zobrist()

_CHARS = {'.': EMPTY, 'A': ATT, 'D': DEF, 'K': KING, 'X': CASTLE}


def _board_from_py(py_board):
    b = np.zeros(81, dtype=np.int8)
    for r in range(9):
        row = py_board[r]
        base = r * 9
        for c in range(9):
            b[base + c] = _CHARS[row[c]]
    return b


# ---------------------------------------------------------------- rules (numba)
@njit
def _gen_moves(board, turn, out):
    n = 0
    for i in range(81):
        p = board[i]
        if turn == 0:
            if p != ATT:
                continue
        else:
            if p != DEF and p != KING:
                continue
        r = i // 9
        c = i % 9
        for d in range(4):
            dr = DR[d]
            dc = DC[d]
            nr = r + dr
            nc = c + dc
            while 0 <= nr < 9 and 0 <= nc < 9:
                v = board[nr * 9 + nc]
                if v == EMPTY or v == CASTLE:
                    if not (nr == 4 and nc == 4):
                        out[n] = i * 81 + nr * 9 + nc
                        n += 1
                    nr += dr
                    nc += dc
                else:
                    break
    return n


@njit
def _apply_move(board, mv, turn):
    """Return a new board after the move and every resulting capture.
    Mirrors Tablut.py make_move + test_captures exactly."""
    nb = board.copy()
    src = mv // 81
    dst = mv % 81
    sr = src // 9
    sc = src % 9
    piece = nb[src]
    if sr == 4 and sc == 4:
        nb[src] = CASTLE
    else:
        nb[src] = EMPTY
    nb[dst] = piece

    er = dst // 9
    ec = dst % 9
    for i in range(4):
        rr = er + DR[i]
        cc = ec + DC[i]
        r2 = er + 2 * DR[i]
        c2 = ec + 2 * DC[i]
        if not (0 <= r2 < 9 and 0 <= c2 < 9):
            continue
        mid = rr * 9 + cc
        far = r2 * 9 + c2
        mover = nb[dst]
        if mover == DEF or mover == KING:
            if nb[mid] == ATT and (nb[far] == DEF or nb[far] == KING or nb[far] == CASTLE):
                nb[mid] = EMPTY
        if mover == ATT:
            if nb[mid] == DEF:
                if nb[far] == ATT or nb[far] == CASTLE:
                    nb[mid] = EMPTY
                elif nb[far] == KING and r2 == 4 and c2 == 4:
                    cnt = 0
                    for j in range(4):
                        if nb[(4 + DR[j]) * 9 + 4 + DC[j]] == ATT:
                            cnt += 1
                    if cnt == 3:
                        nb[mid] = EMPTY
            elif nb[mid] == KING:
                if not (rr == 4 and 2 < cc < 6) and not (cc == 4 and 2 < rr < 6):
                    if nb[far] == ATT:
                        nb[mid] = EMPTY
                else:
                    cnt = 0
                    for j in range(4):
                        nr = rr + DR[j]
                        nc = cc + DC[j]
                        if 0 <= nr < 9 and 0 <= nc < 9 and (nb[nr * 9 + nc] == ATT or nb[nr * 9 + nc] == CASTLE):
                            cnt += 1
                    if cnt == 4:
                        nb[mid] = EMPTY
    return nb


@njit
def _hash(board, turn, zobrist):
    h = np.uint64(0)
    t = 0 if turn == 0 else 1
    for i in range(81):
        p = board[i]
        if p >= 1 and p <= 3:
            h ^= zobrist[i, p - 1, t]
    return h


@njit
def _game_result(board, next_turn, out):
    """0 ongoing, 1 attacker win, 2 defender win, 3 draw.
    'out' is a scratch move buffer supplied by the caller."""
    king = -1
    natt = 0
    for i in range(81):
        if board[i] == KING:
            king = i
        elif board[i] == ATT:
            natt += 1
    if king < 0:
        return 1
    kr = king // 9
    kc = king % 9
    if kr == 0 or kr == 8 or kc == 0 or kc == 8:
        return 2
    if natt < 2:
        return 2
    if _gen_moves(board, next_turn, out) == 0:
        return 3
    return 0


# ---------------------------------------------------------------- evaluation
@njit
def _evaluate(board, w, flags):
    """Static evaluation from the ATTACKER's point of view."""
    king = -1
    natt = 0
    ndef = 0
    for i in range(81):
        if board[i] == KING:
            king = i
        elif board[i] == ATT:
            natt += 1
        elif board[i] == DEF:
            ndef += 1
    if king < 0:
        return WIN * 2

    kr = king // 9
    kc = king % 9
    edge = min(kr, 8 - kr, kc, 8 - kc)
    s = w[0] * (natt - 1.5 * ndef) + w[1] * edge

    lanes = 0
    mob = 0
    adja = 0
    adjd = 0
    mind = 9
    for d in range(4):
        r = kr + DR[d]
        c = kc + DC[d]
        if 0 <= r < 9 and 0 <= c < 9:
            v = board[r * 9 + c]
            if v == ATT:
                adja += 1
            elif v == DEF:
                adjd += 1
            elif v == EMPTY or v == CASTLE:
                mob += 1
                rr = r + DR[d]
                cc = c + DC[d]
                while 0 <= rr < 9 and 0 <= cc < 9 and (board[rr * 9 + cc] == EMPTY or board[rr * 9 + cc] == CASTLE):
                    rr += DR[d]
                    cc += DC[d]
                if not (0 <= rr < 9 and 0 <= cc < 9):
                    lanes += 1
    s -= w[2] * lanes
    s -= 2.0 * mob
    s += w[3] * adja
    s -= w[4] * adjd
    for i in range(81):
        if board[i] == ATT:
            d = abs(i // 9 - kr) + abs(i % 9 - kc)
            if d < mind:
                mind = d
    if mind < 9:
        s += w[5] * (8 - mind)

    if flags[0] > 0:
        sealed = 0
        for d in range(4):
            r = kr + DR[d]
            c = kc + DC[d]
            if 0 <= r < 9 and 0 <= c < 9 and (board[r * 9 + c] == ATT or board[r * 9 + c] == CASTLE):
                sealed += 1
        s += w[7] * sealed * sealed
    if flags[1] > 0:
        cut = 0
        for d in range(4):
            r = kr + DR[d]
            c = kc + DC[d]
            while 0 <= r < 9 and 0 <= c < 9 and (board[r * 9 + c] == EMPTY or board[r * 9 + c] == CASTLE):
                blockers = 0
                for j in range(4):
                    if DR[j] == -DR[d] and DC[j] == -DC[d]:
                        continue
                    nr = r + DR[j]
                    nc = c + DC[j]
                    if 0 <= nr < 9 and 0 <= nc < 9 and board[nr * 9 + nc] == DEF:
                        blockers += 1
                if blockers == 1:
                    cut += 1
                r += DR[d]
                c += DC[d]
        s += w[6] * cut
    if flags[2] > 0:
        phase = natt / 16.0
        s += (1.0 - phase) * 8.0 * edge + phase * 4.0 * natt
    return s


# ---------------------------------------------------------------- search
@njit
def _minimax(board, turn, depth, alpha, beta, w, flags, zobrist, hist, hist_len, ply, buf):
    """Negamax-style alpha-beta. 'buf' is a large preallocated move buffer;
    each search depth uses its own 256-int slice to avoid allocation in recursion."""
    scratch = buf[ply * 256:(ply + 1) * 256]
    res = _game_result(board, turn, scratch)
    if res == 1:
        return WIN - ply
    if res == 2:
        return -WIN + ply
    if res == 3:
        return 0
    h = _hash(board, turn, zobrist)
    for k in range(hist_len):
        if hist[k] == h:
            return 0
    if depth <= 0:
        return _evaluate(board, w, flags)

    nm = _gen_moves(board, turn, scratch)
    if turn == 0:
        best = -INF
        for k in range(nm):
            nb = _apply_move(board, scratch[k], turn)
            v = _minimax(nb, 1, depth - 1, alpha, beta, w, flags, zobrist, hist, hist_len, ply + 1, buf)
            if v > best:
                best = v
            if best > alpha:
                alpha = best
            if alpha >= beta:
                break
        return best
    else:
        best = INF
        for k in range(nm):
            nb = _apply_move(board, scratch[k], turn)
            v = _minimax(nb, 0, depth - 1, alpha, beta, w, flags, zobrist, hist, hist_len, ply + 1, buf)
            if v < best:
                best = v
            if best < beta:
                beta = best
            if alpha >= beta:
                break
        return best


# ---------------------------------------------------------------- Player
class Player:
    """Drop-in Player for the official Tablut.py framework."""

    NAME = "Method_01"

    def __init__(self, time_budget=58.0, seed=42):
        self.strategy = STRATEGY
        self.time_budget = float(time_budget)
        self.seed = seed
        self._start = None
        self._hist = []
        self._last_board = None
        self._opponent_targets = {}
        self._w = MY_WEIGHTS.copy()
        self._flags = MY_FLAGS.copy()
        self._buf = np.empty(256 * 12, dtype=np.int32)  # shared scratch buffer for search
        # Compile the numba kernels here in __init__ (the course framework does
        # not count constructor time towards the 60s playing budget).
        self._warmup()

    def play_attacker(self, board):
        return self._select(board, 0)

    def play_defender(self, board):
        return self._select(board, 1)

    @staticmethod
    def _warmup():
        b = np.zeros(81, dtype=np.int8)
        b[40] = KING
        b[0] = ATT
        b[1] = ATT
        b[80] = DEF
        b[78] = DEF
        o = np.empty(256, dtype=np.int32)
        h = np.array([], dtype=np.uint64)
        _gen_moves(b, 0, o)
        _game_result(b, 0, o)
        _hash(b, 0, ZOB)
        w = MY_WEIGHTS
        f = MY_FLAGS
        _evaluate(b, w, f)
        buf = np.empty(256 * 12, dtype=np.int32)
        _minimax(b, 0, 1, -INF, INF, w, f, ZOB, h, 0, 1, buf)

    def _infer_opponent(self, new_board):
        if self._last_board is None:
            return
        src = dst = -1
        for i in range(81):
            a = self._last_board[i]
            b = new_board[i]
            if a != b:
                if a == EMPTY and b != EMPTY:
                    dst = i
                elif a != EMPTY and b == EMPTY:
                    if src < 0:
                        src = i
        if src >= 0 and dst >= 0:
            self._opponent_targets[dst] = self._opponent_targets.get(dst, 0) + 1

    def _select(self, py_board, turn):
        if self._start is None:
            self._start = time.time()
        board = _board_from_py(py_board)
        self._infer_opponent(board)
        self._last_board = board.copy()

        moves = np.empty(256, dtype=np.int32)
        nm = _gen_moves(board, turn, moves)
        if nm == 0:
            return [[0, 0], [0, 1]]

        w = self._w.copy()
        if STRATEGY == 5 and self._opponent_targets:
            for cell, cnt in self._opponent_targets.items():
                if board[cell] == KING:
                    w[4] += min(cnt, 4) * 2.0

        hist = np.array(self._hist, dtype=np.uint64)

        # immediate win shortcut (use a separate scratch slice so root moves stay intact)
        scratch0 = self._buf[11 * 256:12 * 256]
        for k in range(nm):
            nb = _apply_move(board, moves[k], turn)
            if _game_result(nb, 1 - turn, scratch0) == (1 if turn == 0 else 2):
                mv = int(moves[k])
                return [[mv // 81 // 9, mv // 81 % 9], [mv % 81 // 9, mv % 81 % 9]]

        elapsed = time.time() - self._start
        remaining = max(0.0, self.time_budget - elapsed - 0.3)
        per_move = remaining / max(4, 30 - (len(self._hist) // 2))
        deadline = time.time() + max(0.05, min(per_move, 2.0))

        max_depth = 4
        if STRATEGY in (8, 10):
            natt = int(np.sum(board == ATT))
            if natt <= 8:
                max_depth = 6

        best = int(moves[0])
        scores = np.empty(nm, dtype=np.float64)
        for depth in range(1, max_depth + 1):
            if depth > 1 and time.time() >= deadline:
                break
            local_best = best
            local_val = -INF * 2 if turn == 0 else INF * 2
            completed = True
            for k in range(nm):
                # check the clock every move; abort this depth if the slice is
                # gone. Only a fully completed depth is allowed to replace best.
                if time.time() >= deadline:
                    completed = False
                    break
                nb = _apply_move(board, moves[k], turn)
                v = _minimax(nb, 1 - turn, depth - 1, -INF, INF, w, self._flags, ZOB, hist, len(hist), 1, self._buf)
                scores[k] = v
                if (turn == 0 and v > local_val) or (turn == 1 and v < local_val):
                    local_val = v
                    local_best = int(moves[k])
            if not completed:
                break
            best = local_best
            if STRATEGY in (9, 10):
                spread = float(np.std(scores[:nm]))
                if spread > 30.0 and time.time() < deadline + 0.5:
                    continue
            if abs(local_val) >= WIN - 1000:
                break

        self._hist.append(int(_hash(board, turn, ZOB)))
        return [[best // 81 // 9, best // 81 % 9], [best % 81 // 9, best % 81 % 9]]


# ==== End of file ====
