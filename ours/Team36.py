"""
JC4004 Tablut AI — Team36 (M10X).
Standalone Numba-accelerated PVS engine with symmetric dual-trigger quiescence,
O(9) unblockable-ray guards, and role-asymmetric evaluation.
"""

import random
import time
import numpy as np
from numba import njit, objmode

# =====================================================================
# Constants & Precomputed Lookup Tables
# =====================================================================
ATTACKER = np.int8(1)
DEFENDER = np.int8(2)
KING = np.int8(3)
CASTLE = np.int8(4)

INF_SCORE = np.int32(2000000)
MATE_SCORE = np.int32(1000000)
MATE_THRESH = np.int32(900000)
FORCED_2PLY = np.int32(500000)
FORCED_THRESH = np.int32(400000)

# 1,048,576-entry Transposition Table (~26 MB pre-allocated in __init__)
TT_BITS = 20
TT_SIZE = 1 << TT_BITS
TT_MASK = np.uint64(TT_SIZE - 1)
TT_EXACT = np.int8(1)
TT_LOWER = np.int8(2)
TT_UPPER = np.int8(3)
MAX_PLY = 64
MAX_MOVES = 256

# Directions: up, left, down, right (matching Tablut.py)
DR = np.array([-1, 0, 1, 0], dtype=np.int8)
DC = np.array([0, -1, 0, 1], dtype=np.int8)


def _build_zobrist_table():
    rng = random.Random(42)
    table = np.zeros((81, 3, 2), dtype=np.uint64)
    for sq in range(81):
        for piece in range(3):
            for turn in range(2):
                table[sq, piece, turn] = np.uint64(rng.getrandbits(64))
    return table


ZOBRIST_TABLE = _build_zobrist_table()

CASTLE_CROSS = np.zeros(81, dtype=np.int8)
for _sq in (31, 39, 40, 41, 49):
    CASTLE_CROSS[_sq] = 1

EDGE_MASK = np.zeros(81, dtype=np.int8)
for _r in range(9):
    for _c in range(9):
        if _r == 0 or _r == 8 or _c == 0 or _c == 8:
            EDGE_MASK[_r * 9 + _c] = 1

EDGE_DIST = np.zeros(81, dtype=np.int8)
for _r in range(9):
    for _c in range(9):
        EDGE_DIST[_r * 9 + _c] = min(_r, 8 - _r, _c, 8 - _c)

BLOCKADE_BONUS = np.zeros(81, dtype=np.int8)
for _r in range(9):
    for _c in range(9):
        if (_r in (1, 7) and _c in (2, 3, 5, 6)) or (_c in (1, 7) and _r in (2, 3, 5, 6)):
            BLOCKADE_BONUS[_r * 9 + _c] = 3
        elif (_r in (2, 6) and _c in (2, 6)):
            BLOCKADE_BONUS[_r * 9 + _c] = 4
        elif (_r in (0, 8) and _c in (1, 2, 6, 7)) or (_c in (0, 8) and _r in (1, 2, 6, 7)):
            BLOCKADE_BONUS[_r * 9 + _c] = 1


def _build_d4_tables():
    sym = np.zeros((8, 81), dtype=np.int8)
    for r in range(9):
        for c in range(9):
            sq = r * 9 + c
            coords = (
                (r, c),
                (c, 8 - r),
                (8 - r, 8 - c),
                (8 - c, r),
                (r, 8 - c),
                (8 - r, c),
                (c, r),
                (8 - c, 8 - r),
            )
            for k in range(8):
                nr, nc = coords[k]
                sym[k, sq] = nr * 9 + nc
    return sym


D4_SQ = _build_d4_tables()

INIT_PY_BOARD = [
    ['.', '.', '.', 'A', 'A', 'A', '.', '.', '.'],
    ['.', '.', '.', '.', 'A', '.', '.', '.', '.'],
    ['.', '.', '.', '.', 'D', '.', '.', '.', '.'],
    ['A', '.', '.', '.', 'D', '.', '.', '.', 'A'],
    ['A', 'A', 'D', 'D', 'K', 'D', 'D', 'A', 'A'],
    ['A', '.', '.', '.', 'D', '.', '.', '.', 'A'],
    ['.', '.', '.', '.', 'D', '.', '.', '.', '.'],
    ['.', '.', '.', '.', 'A', '.', '.', '.', '.'],
    ['.', '.', '.', 'A', 'A', 'A', '.', '.', '.'],
]


def board_from_py(py_board):
    arr = np.zeros(81, dtype=np.int8)
    king_pos = -1
    n_att = 0
    n_def = 0
    for r in range(9):
        row = py_board[r]
        base = r * 9
        for c in range(9):
            ch = row[c]
            sq = base + c
            if ch == 'A':
                arr[sq] = ATTACKER
                n_att += 1
            elif ch == 'D':
                arr[sq] = DEFENDER
                n_def += 1
            elif ch == 'K':
                arr[sq] = KING
                king_pos = sq
            elif ch == 'X':
                arr[sq] = CASTLE
    return arr, king_pos, n_att, n_def


INIT_BOARD_ARR, _, _, _ = board_from_py(INIT_PY_BOARD)


# =====================================================================
# Verified Core Rule Engine (@njit) — 100% Equivalent to Tablut.py
# =====================================================================
@njit
def compute_hash(board, turn, zobrist):
    h = np.uint64(0)
    for sq in range(81):
        p = board[sq]
        if p == 1 or p == 2 or p == 3:
            h ^= zobrist[sq, p - 1, turn]
    return h


@njit
def compute_dual_hash(board, zobrist):
    h0 = np.uint64(0)
    h1 = np.uint64(0)
    for sq in range(81):
        p = board[sq]
        if p == 1 or p == 2 or p == 3:
            pm = p - 1
            h0 ^= zobrist[sq, pm, 0]
            h1 ^= zobrist[sq, pm, 1]
    return h0, h1


@njit
def hash_in_array(h, hist, hist_len):
    for i in range(hist_len):
        if hist[i] == h:
            return True
    return False


@njit
def generate_moves(board, turn, moves_out):
    count = 0
    for sq in range(81):
        p = board[sq]
        if turn == 0:
            if p != 1:
                continue
        else:
            if p != 2 and p != 3:
                continue
        r = sq // 9
        c = sq % 9
        # Up
        nr = r - 1
        nsq = sq - 9
        while nr >= 0:
            cell = board[nsq]
            if cell == 0:
                moves_out[count] = (sq << 7) | nsq
                count += 1
            elif cell != 4:
                break
            nr -= 1
            nsq -= 9
        # Down
        nr = r + 1
        nsq = sq + 9
        while nr < 9:
            cell = board[nsq]
            if cell == 0:
                moves_out[count] = (sq << 7) | nsq
                count += 1
            elif cell != 4:
                break
            nr += 1
            nsq += 9
        # Left
        nc = c - 1
        nsq = sq - 1
        while nc >= 0:
            cell = board[nsq]
            if cell == 0:
                moves_out[count] = (sq << 7) | nsq
                count += 1
            elif cell != 4:
                break
            nc -= 1
            nsq -= 1
        # Right
        nc = c + 1
        nsq = sq + 1
        while nc < 9:
            cell = board[nsq]
            if cell == 0:
                moves_out[count] = (sq << 7) | nsq
                count += 1
            elif cell != 4:
                break
            nc += 1
            nsq += 1
    return count


@njit
def apply_move_inplace(board, move, king_pos, n_att, n_def, cap_sq, cap_pc):
    src = move >> 7
    dst = move & 127
    piece = board[src]

    if src == 40:
        board[40] = 4
    else:
        board[src] = 0
    board[dst] = piece

    if piece == 3:
        king_pos = dst

    er = dst // 9
    ec = dst % 9
    n_caps = 0

    for d in range(4):
        dr = DR[d]
        dc = DC[d]
        r2 = er + 2 * dr
        c2 = ec + 2 * dc
        if r2 < 0 or r2 >= 9 or c2 < 0 or c2 >= 9:
            continue

        sq1 = (er + dr) * 9 + (ec + dc)
        sq2 = r2 * 9 + c2
        p1 = board[sq1]
        p2 = board[sq2]

        if piece == 2 or piece == 3:
            if p1 == 1 and (p2 == 2 or p2 == 3 or p2 == 4):
                board[sq1] = 0
                cap_sq[n_caps] = sq1
                cap_pc[n_caps] = 1
                n_caps += 1
                n_att -= 1
        else:
            if p1 == 2:
                if p2 == 1 or p2 == 4:
                    board[sq1] = 0
                    cap_sq[n_caps] = sq1
                    cap_pc[n_caps] = 2
                    n_caps += 1
                    n_def -= 1
                elif p2 == 3 and sq2 == 40:
                    surr = 0
                    if board[31] == 1:
                        surr += 1
                    if board[39] == 1:
                        surr += 1
                    if board[49] == 1:
                        surr += 1
                    if board[41] == 1:
                        surr += 1
                    if surr == 3:
                        board[sq1] = 0
                        cap_sq[n_caps] = sq1
                        cap_pc[n_caps] = 2
                        n_caps += 1
                        n_def -= 1
            elif p1 == 3:
                if CASTLE_CROSS[sq1] == 0:
                    if p2 == 1:
                        board[sq1] = 0
                        cap_sq[n_caps] = sq1
                        cap_pc[n_caps] = 3
                        n_caps += 1
                        king_pos = -1
                else:
                    surr = 0
                    n0 = board[sq1 - 9]
                    if n0 == 1 or n0 == 4:
                        surr += 1
                    n1 = board[sq1 - 1]
                    if n1 == 1 or n1 == 4:
                        surr += 1
                    n2 = board[sq1 + 9]
                    if n2 == 1 or n2 == 4:
                        surr += 1
                    n3 = board[sq1 + 1]
                    if n3 == 1 or n3 == 4:
                        surr += 1
                    if surr == 4:
                        board[sq1] = 0
                        cap_sq[n_caps] = sq1
                        cap_pc[n_caps] = 3
                        n_caps += 1
                        king_pos = -1

    return king_pos, n_att, n_def, n_caps, piece


@njit
def update_dual_hash_after_move(h0, h1, move, moved_piece, cap_sq, cap_pc, n_caps, zobrist):
    src = move >> 7
    dst = move & 127
    pm = moved_piece - 1
    h0 ^= zobrist[src, pm, 0] ^ zobrist[dst, pm, 0]
    h1 ^= zobrist[src, pm, 1] ^ zobrist[dst, pm, 1]
    for i in range(n_caps):
        csq = cap_sq[i]
        cpm = cap_pc[i] - 1
        h0 ^= zobrist[csq, cpm, 0]
        h1 ^= zobrist[csq, cpm, 1]
    return h0, h1


@njit
def undo_move_inplace(board, move, moved_piece, cap_sq, cap_pc, n_caps):
    for i in range(n_caps):
        board[cap_sq[i]] = cap_pc[i]
    src = move >> 7
    dst = move & 127
    board[dst] = 0
    board[src] = moved_piece


# =====================================================================
# Geometric Tactical Primitives (Unblockable 1-Ray Escape & Captures)
# =====================================================================
@njit
def find_king_open_rays(board, king_pos):
    if king_pos < 0:
        return 0, 0
    r = king_pos // 9
    c = king_pos % 9
    cnt = 0
    mask = 0

    ok = True
    nr = r - 1
    nsq = king_pos - 9
    while nr >= 0:
        cell = board[nsq]
        if cell != 0 and cell != 4:
            ok = False
            break
        nr -= 1
        nsq -= 9
    if ok:
        cnt += 1
        mask |= 1

    ok = True
    nc = c - 1
    nsq = king_pos - 1
    while nc >= 0:
        cell = board[nsq]
        if cell != 0 and cell != 4:
            ok = False
            break
        nc -= 1
        nsq -= 1
    if ok:
        cnt += 1
        mask |= 2

    ok = True
    nr = r + 1
    nsq = king_pos + 9
    while nr < 9:
        cell = board[nsq]
        if cell != 0 and cell != 4:
            ok = False
            break
        nr += 1
        nsq += 9
    if ok:
        cnt += 1
        mask |= 4

    ok = True
    nc = c + 1
    nsq = king_pos + 1
    while nc < 9:
        cell = board[nsq]
        if cell != 0 and cell != 4:
            ok = False
            break
        nc += 1
        nsq += 1
    if ok:
        cnt += 1
        mask |= 8

    return cnt, mask


@njit
def is_ray_blockable_by_attacker(board, king_pos, dir_idx):
    kr = king_pos // 9
    kc = king_pos % 9
    dr = DR[dir_idx]
    dc = DC[dir_idx]
    nr = kr + dr
    nc = kc + dc

    if dr != 0:
        while 0 <= nr < 9:
            sq = nr * 9 + nc
            if board[sq] == 0:
                tc = nc - 1
                tsq = sq - 1
                while tc >= 0:
                    cell = board[tsq]
                    if cell == 1:
                        return True
                    elif cell != 0 and cell != 4:
                        break
                    tc -= 1
                    tsq -= 1
                tc = nc + 1
                tsq = sq + 1
                while tc < 9:
                    cell = board[tsq]
                    if cell == 1:
                        return True
                    elif cell != 0 and cell != 4:
                        break
                    tc += 1
                    tsq += 1
            nr += dr
    else:
        while 0 <= nc < 9:
            sq = nr * 9 + nc
            if board[sq] == 0:
                tr = nr - 1
                tsq = sq - 9
                while tr >= 0:
                    cell = board[tsq]
                    if cell == 1:
                        return True
                    elif cell != 0 and cell != 4:
                        break
                    tr -= 1
                    tsq -= 9
                tr = nr + 1
                tsq = sq + 9
                while tr < 9:
                    cell = board[tsq]
                    if cell == 1:
                        return True
                    elif cell != 0 and cell != 4:
                        break
                    tr += 1
                    tsq += 9
            nc += dc
    return False


@njit
def has_immediate_win(board, turn, king_pos, n_att, n_def):
    if king_pos < 0:
        return -1

    if turn == 1:
        kr = king_pos // 9
        kc = king_pos % 9
        nr = kr - 1
        nsq = king_pos - 9
        while nr >= 0:
            cell = board[nsq]
            if cell != 0 and cell != 4:
                break
            if nr == 0 and cell == 0:
                return (king_pos << 7) | nsq
            nr -= 1
            nsq -= 9
        nr = kr + 1
        nsq = king_pos + 9
        while nr < 9:
            cell = board[nsq]
            if cell != 0 and cell != 4:
                break
            if nr == 8 and cell == 0:
                return (king_pos << 7) | nsq
            nr += 1
            nsq += 9
        nc = kc - 1
        nsq = king_pos - 1
        while nc >= 0:
            cell = board[nsq]
            if cell != 0 and cell != 4:
                break
            if nc == 0 and cell == 0:
                return (king_pos << 7) | nsq
            nc -= 1
            nsq -= 1
        nc = kc + 1
        nsq = king_pos + 1
        while nc < 9:
            cell = board[nsq]
            if cell != 0 and cell != 4:
                break
            if nc == 8 and cell == 0:
                return (king_pos << 7) | nsq
            nc += 1
            nsq += 1

        if n_att <= 4:
            moves = np.empty(256, dtype=np.int32)
            cnt = generate_moves(board, 1, moves)
            cap_sq = np.empty(4, dtype=np.int8)
            cap_pc = np.empty(4, dtype=np.int8)
            for i in range(cnt):
                m = moves[i]
                nk, na, nd, nc_cap, mp = apply_move_inplace(board, m, king_pos, n_att, n_def, cap_sq, cap_pc)
                undo_move_inplace(board, m, mp, cap_sq, cap_pc, nc_cap)
                if na < 2:
                    return m
        return -1
    else:
        kr = king_pos // 9
        kc = king_pos % 9
        if CASTLE_CROSS[king_pos] == 1:
            hostile = 0
            empty_target = -1
            for d in range(4):
                nsq = (kr + DR[d]) * 9 + (kc + DC[d])
                cell = board[nsq]
                if cell == 1 or cell == 4:
                    hostile += 1
                elif cell == 0:
                    empty_target = nsq
            if hostile != 3 or empty_target == -1:
                return -1
            tr = empty_target // 9
            tc = empty_target % 9
            for d in range(4):
                dr = DR[d]
                dc = DC[d]
                nr = tr + dr
                nc = tc + dc
                while 0 <= nr < 9 and 0 <= nc < 9:
                    sq = nr * 9 + nc
                    cell = board[sq]
                    if cell == 1:
                        return (sq << 7) | empty_target
                    elif cell != 0 and cell != 4:
                        break
                    nr += dr
                    nc += dc
            return -1
        else:
            for d in range(4):
                dr = DR[d]
                dc = DC[d]
                r_opp = kr - dr
                c_opp = kc - dc
                r_tgt = kr + dr
                c_tgt = kc + dc
                if 0 <= r_opp < 9 and 0 <= c_opp < 9 and 0 <= r_tgt < 9 and 0 <= c_tgt < 9:
                    sq_opp = r_opp * 9 + c_opp
                    sq_tgt = r_tgt * 9 + c_tgt
                    if board[sq_opp] == 1 and board[sq_tgt] == 0:
                        for d2 in range(4):
                            dr2 = DR[d2]
                            dc2 = DC[d2]
                            nr = r_tgt + dr2
                            nc = c_tgt + dc2
                            while 0 <= nr < 9 and 0 <= nc < 9:
                                sq = nr * 9 + nc
                                cell = board[sq]
                                if cell == 1:
                                    return (sq << 7) | sq_tgt
                                elif cell != 0 and cell != 4:
                                    break
                                nr += dr2
                                nc += dc2
            return -1


@njit
def is_unblockable_defender_threat(board, king_pos, n_att, n_def):
    if king_pos < 0:
        return False
    open_cnt, open_mask = find_king_open_rays(board, king_pos)
    if open_cnt == 0:
        return False
    if open_cnt >= 2:
        return has_immediate_win(board, 0, king_pos, n_att, n_def) < 0
    d0 = 0
    if (open_mask & 1) != 0:
        d0 = 0
    elif (open_mask & 2) != 0:
        d0 = 1
    elif (open_mask & 4) != 0:
        d0 = 2
    else:
        d0 = 3
    if not is_ray_blockable_by_attacker(board, king_pos, d0):
        return has_immediate_win(board, 0, king_pos, n_att, n_def) < 0
    return False


@njit
def has_defender_forced_escape(board, king_pos, n_att, n_def):
    if king_pos < 0:
        return False
    moves = np.empty(256, dtype=np.int32)
    cnt = generate_moves(board, 1, moves)
    cap_sq = np.empty(4, dtype=np.int8)
    cap_pc = np.empty(4, dtype=np.int8)
    kr = king_pos // 9
    kc = king_pos % 9

    for i in range(cnt):
        m = moves[i]
        src = m >> 7
        dst = m & 127
        sr = src // 9
        sc = src % 9
        dr = dst // 9
        dc = dst % 9
        if src != king_pos and sr != kr and sc != kc and abs(dr - kr) > 1 and abs(dc - kc) > 1:
            continue
        nk, na, nd, nc, mp = apply_move_inplace(board, m, king_pos, n_att, n_def, cap_sq, cap_pc)
        found = False
        if nk >= 0:
            if EDGE_MASK[nk] == 1 or na < 2:
                found = True
            elif is_unblockable_defender_threat(board, nk, na, nd):
                found = True
        undo_move_inplace(board, m, mp, cap_sq, cap_pc, nc)
        if found:
            return True
    return False


@njit
def is_capture_candidate(board, move, turn):
    src = move >> 7
    dst = move & 127
    er = dst // 9
    ec = dst % 9
    for d in range(4):
        dr = DR[d]
        dc = DC[d]
        r2 = er + 2 * dr
        c2 = ec + 2 * dc
        if r2 < 0 or r2 >= 9 or c2 < 0 or c2 >= 9:
            continue
        sq2 = r2 * 9 + c2
        if sq2 == src:
            continue
        sq1 = (er + dr) * 9 + (ec + dc)
        p1 = board[sq1]
        p2 = board[sq2]
        if turn == 1:
            if p1 == 1 and (p2 == 2 or p2 == 3 or p2 == 4):
                return True
        else:
            if p1 == 2 and (p2 == 1 or p2 == 4 or (sq2 == 40 and p2 == 3)):
                return True
            if p1 == 3:
                if CASTLE_CROSS[sq1] == 0:
                    if p2 == 1:
                        return True
                else:
                    return True
    return False


# =====================================================================
# Evaluation, Quiescence, and Numba PVS + TT + LMR Engine
# =====================================================================
@njit
def is_time_up(deadline):
    with objmode(now="float64"):
        now = time.perf_counter()
    return now >= deadline


# =====================================================================
# Role-Asymmetric Evaluation Weights & Helpers (@njit)
# =====================================================================
# Material weights (Attacker role refuses 2-for-1 attrition; Defender role guards bodyguards)
W_ATT_SOLDIER_A = np.int32(110)
W_DEF_SOLDIER_A = np.int32(140)
W_ATT_SCARCITY9_A = np.int32(45)
W_ATT_SCARCITY6_A = np.int32(65)
W_DEF_SCARCITY4_A = np.int32(60)

W_ATT_SOLDIER_D = np.int32(95)
W_DEF_SOLDIER_D = np.int32(185)
W_ATT_SCARCITY6_D = np.int32(80)
W_DEF_SCARCITY4_D = np.int32(70)

# King escape, mobility, fork & latent ray-battery weights
W_OPEN_RAY_1 = np.int32(360)
W_KING_MOB = np.int32(9)
W_KING_FORK_DEF = np.int32(340)
W_KING_FORK_ATT = np.int32(215)
W_KING_SINGLE_DEF = np.int32(65)
W_KING_SINGLE_ATT = np.int32(38)
W_KING_IMMOBILE = np.int32(210)
W_RAY_ATT_SEAL = np.int32(30)
W_RAY_DEF_ONLY = np.int32(45)

# Role-asymmetric King surround weights
W_CROSS3_OPEN_A_ATT = np.int32(210)
W_CROSS3_OPEN_A_DEF = np.int32(150)
W_CROSS3_BLOCKED_A = np.int32(75)
W_CROSS2_A = np.int32(55)
W_CROSS1_A = np.int32(20)
W_OUT2_A_ATT = np.int32(220)
W_OUT2_A_DEF = np.int32(150)
W_OUT1_A_ATT = np.int32(80)
W_OUT1_A_DEF = np.int32(45)

W_CROSS3_D_ATT = np.int32(560)
W_CROSS3_D_DEF = np.int32(320)
W_CROSS2_D = np.int32(125)
W_CROSS1_D = np.int32(32)
W_OUT2_D_ATT = np.int32(320)
W_OUT2_D_DEF = np.int32(240)
W_OUT1_D_ATT = np.int32(130)
W_OUT1_D_DEF = np.int32(65)

W_THRONE_BONUS = np.int32(40)
W_EDGE_DIST = np.int32(32)
W_SURR_DEF_GUARD = np.int32(32)
W_BLOCKADE_MULT = np.int32(5)
W_QUADRANT_RING = np.int32(22)


@njit(inline="always")
def count_perp_open(board, nr, nc, dr):
    """Count open edge rays perpendicular to a King slide axis at square (nr, nc)."""
    perp_open = 0
    if dr != 0:
        ok = True
        tc = nc - 1
        while tc >= 0:
            bc = board[nr * 9 + tc]
            if bc != 0 and bc != 4:
                ok = False
                break
            tc -= 1
        if ok:
            perp_open += 1
        ok = True
        tc = nc + 1
        while tc < 9:
            bc = board[nr * 9 + tc]
            if bc != 0 and bc != 4:
                ok = False
                break
            tc += 1
        if ok:
            perp_open += 1
    else:
        ok = True
        tr = nr - 1
        while tr >= 0:
            bc = board[tr * 9 + nc]
            if bc != 0 and bc != 4:
                ok = False
                break
            tr -= 1
        if ok:
            perp_open += 1
        ok = True
        tr = nr + 1
        while tr < 9:
            bc = board[tr * 9 + nc]
            if bc != 0 and bc != 4:
                ok = False
                break
            tr += 1
        if ok:
            perp_open += 1
    return perp_open


@njit
def eval_apex_attacker(board, turn, king_pos, n_att, n_def, root_role):
    """Role-asymmetric linear integer evaluation from Attacker's perspective."""
    if king_pos < 0:
        return MATE_SCORE
    if EDGE_MASK[king_pos] == 1 or n_att < 2:
        return -MATE_SCORE

    open_cnt, open_mask = find_king_open_rays(board, king_pos)
    if turn == 1:
        if open_cnt >= 1:
            return np.int32(-920000)
    else:
        if open_cnt >= 2:
            if has_immediate_win(board, 0, king_pos, n_att, n_def) >= 0:
                return np.int32(920000)
            return -FORCED_2PLY
        elif open_cnt == 1:
            d0 = 0
            if (open_mask & 1) != 0:
                d0 = 0
            elif (open_mask & 2) != 0:
                d0 = 1
            elif (open_mask & 4) != 0:
                d0 = 2
            else:
                d0 = 3
            if not is_ray_blockable_by_attacker(board, king_pos, d0):
                if has_immediate_win(board, 0, king_pos, n_att, n_def) >= 0:
                    return np.int32(920000)
                return -FORCED_2PLY

    kr = king_pos // 9
    kc = king_pos % 9

    # 1. Role-asymmetric disciplined material + non-linear endgame scarcity
    if root_role == 0:
        score = W_ATT_SOLDIER_A * n_att - W_DEF_SOLDIER_A * n_def
        if n_att <= 9:
            score -= (10 - n_att) * W_ATT_SCARCITY9_A
        if n_att <= 6:
            score -= (7 - n_att) * W_ATT_SCARCITY6_A
        if n_def <= 4:
            score += (5 - n_def) * W_DEF_SCARCITY4_A
    else:
        score = W_ATT_SOLDIER_D * n_att - W_DEF_SOLDIER_D * n_def
        if n_att <= 6:
            score -= (7 - n_att) * W_ATT_SCARCITY6_D
        if n_def <= 4:
            score += (5 - n_def) * W_DEF_SCARCITY4_D

    # 2. Active single open ray (blockable, costs Attacker a tempo)
    if open_cnt == 1:
        score -= W_OPEN_RAY_1

    # 3. King mobility, 1-move fork squares, and latent ray-battery control
    king_mob = 0
    king_fork_sq = 0
    king_single_sq = 0
    ray_has_att = 0
    ray_only_def = 0

    for d in range(4):
        dr = DR[d]
        dc = DC[d]
        nr = kr + dr
        nc = kc + dc
        blocked = False
        saw_att = False
        saw_def = False
        while 0 <= nr < 9 and 0 <= nc < 9:
            sq = nr * 9 + nc
            cell = board[sq]
            if not blocked:
                if cell == 0:
                    king_mob += 1
                    perp_open = count_perp_open(board, nr, nc, dr)
                    if perp_open >= 2:
                        king_fork_sq += 1
                    elif perp_open == 1:
                        king_single_sq += 1
                elif cell != 4:
                    blocked = True
                    if cell == 1:
                        saw_att = True
                    elif cell == 2:
                        saw_def = True
            else:
                if cell == 1:
                    saw_att = True
                elif cell == 2:
                    saw_def = True
            nr += dr
            nc += dc
        if saw_att:
            ray_has_att += 1
        elif saw_def:
            ray_only_def += 1

    score -= king_mob * W_KING_MOB
    if king_fork_sq > 3:
        king_fork_sq = 3
    if king_single_sq > 4:
        king_single_sq = 4
    score -= king_fork_sq * (W_KING_FORK_DEF if turn == 1 else W_KING_FORK_ATT)
    score -= king_single_sq * (W_KING_SINGLE_DEF if turn == 1 else W_KING_SINGLE_ATT)
    if king_mob == 0:
        score += W_KING_IMMOBILE
    score += ray_has_att * W_RAY_ATT_SEAL - ray_only_def * W_RAY_DEF_ONLY

    # 4. Role-asymmetric King surround & fortress bodyguards
    surr_hostile = 0
    surr_def = 0
    for d in range(4):
        nr = kr + DR[d]
        nc = kc + DC[d]
        if 0 <= nr < 9 and 0 <= nc < 9:
            c_adj = board[nr * 9 + nc]
            if c_adj == 1 or c_adj == 4:
                surr_hostile += 1
            elif c_adj == 2:
                surr_def += 1

    if CASTLE_CROSS[king_pos] == 1:
        if root_role == 0:
            if surr_hostile >= 3:
                if surr_def == 0:
                    score += W_CROSS3_OPEN_A_ATT if turn == 0 else W_CROSS3_OPEN_A_DEF
                else:
                    score += W_CROSS3_BLOCKED_A
            elif surr_hostile == 2:
                score += W_CROSS2_A
            elif surr_hostile == 1:
                score += W_CROSS1_A
        else:
            if surr_hostile >= 3:
                score += W_CROSS3_D_ATT if turn == 0 else W_CROSS3_D_DEF
            elif surr_hostile == 2:
                score += W_CROSS2_D
            elif surr_hostile == 1:
                score += W_CROSS1_D
        if king_pos == 40:
            score += W_THRONE_BONUS
    else:
        if root_role == 0:
            if surr_hostile >= 2:
                score += W_OUT2_A_ATT if turn == 0 else W_OUT2_A_DEF
            elif surr_hostile == 1:
                score += W_OUT1_A_ATT if turn == 0 else W_OUT1_A_DEF
        else:
            if surr_hostile >= 2:
                score += W_OUT2_D_ATT if turn == 0 else W_OUT2_D_DEF
            elif surr_hostile == 1:
                score += W_OUT1_D_ATT if turn == 0 else W_OUT1_D_DEF
        score += (int(EDGE_DIST[king_pos]) - 2) * W_EDGE_DIST

    score -= surr_def * W_SURR_DEF_GUARD

    # 5. Attacker proximity, blockade ring, and D4-symmetric quadrant containment
    q0 = 0
    q1 = 0
    q2 = 0
    q3 = 0
    for sq in range(81):
        if board[sq] == 1:
            r = sq // 9
            c = sq % 9
            dist = abs(r - kr) + abs(c - kc)
            if dist <= 5:
                score += 12 - 2 * dist
            score += int(BLOCKADE_BONUS[sq]) * W_BLOCKADE_MULT
            if r <= kr and c <= kc:
                q0 = 1
            if r <= kr and c >= kc:
                q1 = 1
            if r >= kr and c <= kc:
                q2 = 1
            if r >= kr and c >= kc:
                q3 = 1
    score += (q0 + q1 + q2 + q3) * W_QUADRANT_RING

    return np.int32(score)


@njit
def compute_draw_score(turn, n_att, n_def):
    if turn == 0:
        if n_att >= 8:
            return np.int32(-190)
        elif n_att >= 5:
            return np.int32(-70)
        return np.int32(70)
    else:
        if n_def >= 4 or n_att <= 8:
            return np.int32(-130)
        elif n_def == 3:
            return np.int32(0)
        return np.int32(140)


@njit
def score_ab_moves(
    board, turn, king_pos, moves, cnt, tt_move, killer1, killer2,
    history_tbl, open_cnt, scores_out
):
    kr = king_pos // 9
    kc = king_pos % 9
    for i in range(cnt):
        m = moves[i]
        if m == tt_move:
            scores_out[i] = 10000000
            continue
        src = m >> 7
        dst = m & 127
        er = dst // 9
        ec = dst % 9
        sc = 0

        if turn == 1 and src == king_pos and EDGE_MASK[dst] == 1:
            scores_out[i] = 5000000
            continue

        if is_capture_candidate(board, m, turn):
            sc += 1000000
            if turn == 0 and abs(er - kr) + abs(ec - kc) == 1:
                sc += 250000

        if m == killer1:
            sc += 500000
        elif m == killer2:
            sc += 450000

        if turn == 0:
            if open_cnt > 0 and (er == kr or ec == kc):
                sc += 350000
            dk = abs(er - kr) + abs(ec - kc)
            if dk == 1:
                sc += 4500
            elif dk == 2:
                sc += 1100
            sc += int(BLOCKADE_BONUS[dst]) * 200
        else:
            if src == king_pos:
                sc += 12000 + (int(EDGE_DIST[src]) - int(EDGE_DIST[dst])) * 3000
            elif (src // 9 == kr or src % 9 == kc) and not (er == kr or ec == kc):
                sc += 6500

        sc += int(history_tbl[turn, src, dst])
        scores_out[i] = sc


@njit
def pick_next_move(moves, scores, start_idx, cnt):
    best_i = start_idx
    best_s = scores[start_idx]
    for j in range(start_idx + 1, cnt):
        s = scores[j]
        if s > best_s:
            best_s = s
            best_i = j
    if best_i != start_idx:
        tm = moves[start_idx]
        ts = scores[start_idx]
        moves[start_idx] = moves[best_i]
        scores[start_idx] = scores[best_i]
        moves[best_i] = tm
        scores[best_i] = ts
    return moves[start_idx]


@njit
def qsearch_apex(
    board, turn, king_pos, n_att, n_def, h0, h1,
    alpha, beta, ply, qleft, root_role,
    hist_hashes, hist_len, path_hashes, zobrist,
    moves_buf, tac_moves_buf, tac_scores_buf, cap_sq_buf, cap_pc_buf,
    deadline, ctrl
):
    """
    Zero-Allocation Symmetric Dual-Trigger Quiescence Search:
      - Attacker danger: King has open escape corridor -> search all blocks/king-captures.
      - Defender danger: King is in immediate 1-ply check -> search King escapes, blocks, & captures.
      - Quiet horizon: stand-pat + exact capture quiescence up to 4 plies.
    """
    ctrl[0] += 1
    if (ctrl[0] & 4095) == 0:
        if is_time_up(deadline):
            ctrl[1] = 1
            return np.int32(0)

    if king_pos < 0:
        return np.int32(MATE_SCORE - ply) if turn == 0 else np.int32(-MATE_SCORE + ply)
    if EDGE_MASK[king_pos] == 1 or n_att < 2:
        return np.int32(-MATE_SCORE + ply) if turn == 0 else np.int32(MATE_SCORE - ply)

    h_cur = h0 if turn == 0 else h1
    if hash_in_array(h_cur, hist_hashes, hist_len):
        return compute_draw_score(turn, n_att, n_def)
    for pi in range(ply):
        if path_hashes[pi] == h_cur:
            return compute_draw_score(turn, n_att, n_def)

    open_cnt, _ = find_king_open_rays(board, king_pos)
    if turn == 1 and open_cnt >= 1:
        return np.int32(MATE_SCORE - (ply + 1))

    ev_att = eval_apex_attacker(board, turn, king_pos, n_att, n_def, root_role)
    stand_pat = ev_att if turn == 0 else np.int32(-ev_att)

    if qleft <= 0 or ply >= 60 or abs(stand_pat) >= FORCED_THRESH:
        return stand_pat

    att_danger = (turn == 0 and open_cnt == 1)
    # Symmetric Defender danger: Attacker has an immediate 1-ply King capture threat!
    def_danger = False
    if turn == 1 and qleft >= 2:
        if has_immediate_win(board, 0, king_pos, n_att, n_def) >= 0:
            def_danger = True

    in_danger = att_danger or def_danger

    if not in_danger:
        if stand_pat >= beta:
            return beta
        if stand_pat > alpha:
            alpha = stand_pat

    moves = moves_buf[ply]
    cnt = generate_moves(board, turn, moves)
    if cnt == 0:
        return compute_draw_score(turn, n_att, n_def)

    tac_moves = tac_moves_buf[ply]
    tac_scores = tac_scores_buf[ply]
    tcnt = 0
    kr = king_pos // 9
    kc = king_pos % 9

    for i in range(cnt):
        m = moves[i]
        src = m >> 7
        dst = m & 127
        er = dst // 9
        ec = dst % 9
        if att_danger:
            is_cap = is_capture_candidate(board, m, turn)
            if er == kr or ec == kc or is_cap:
                tac_moves[tcnt] = m
                tac_scores[tcnt] = 200000 if is_cap else 100000
                tcnt += 1
        elif def_danger:
            is_cap = is_capture_candidate(board, m, turn)
            dk = abs(er - kr) + abs(ec - kc)
            if src == king_pos or is_cap or dk <= 2:
                tac_moves[tcnt] = m
                tac_scores[tcnt] = 300000 if src == king_pos else (200000 if is_cap else 100000)
                tcnt += 1
        else:
            if turn == 1 and src == king_pos and EDGE_MASK[dst] == 1:
                return np.int32(MATE_SCORE - (ply + 1))
            if is_capture_candidate(board, m, turn):
                tac_moves[tcnt] = m
                tac_scores[tcnt] = 100000 - (abs(er - kr) + abs(ec - kc)) * 100
                tcnt += 1

    if tcnt == 0:
        return stand_pat if not in_danger else np.int32(-MATE_SCORE + ply + 2)

    path_hashes[ply] = h_cur
    cap_sq = cap_sq_buf[ply]
    cap_pc = cap_pc_buf[ply]
    best = stand_pat if not in_danger else np.int32(-INF_SCORE)
    opp = np.int8(1 - turn)

    for i in range(tcnt):
        m = pick_next_move(tac_moves, tac_scores, i, tcnt)
        nk, na, nd, n_caps, mp = apply_move_inplace(board, m, king_pos, n_att, n_def, cap_sq, cap_pc)

        if (not in_danger) and n_caps == 0 and nk >= 0 and EDGE_MASK[nk] == 0:
            undo_move_inplace(board, m, mp, cap_sq, cap_pc, n_caps)
            continue

        nh0, nh1 = update_dual_hash_after_move(h0, h1, m, mp, cap_sq, cap_pc, n_caps, zobrist)
        val = -qsearch_apex(
            board, opp, nk, na, nd, nh0, nh1,
            np.int32(-beta), np.int32(-alpha), ply + 1, qleft - 1, root_role,
            hist_hashes, hist_len, path_hashes, zobrist,
            moves_buf, tac_moves_buf, tac_scores_buf, cap_sq_buf, cap_pc_buf,
            deadline, ctrl
        )
        undo_move_inplace(board, m, mp, cap_sq, cap_pc, n_caps)

        if ctrl[1] != 0:
            return np.int32(0)

        if val > best:
            best = val
        if best > alpha:
            alpha = best
        if alpha >= beta:
            return beta

    return best


@njit
def ab_search(
    board, turn, king_pos, n_att, n_def, h0, h1,
    depth, alpha, beta, ply, root_role,
    hist_hashes, hist_len, path_hashes, zobrist,
    tt_key, tt_val, tt_move, tt_depth, tt_flag, tt_gen, tt_game, cur_gen, cur_game,
    killers, history_tbl,
    moves_buf, scores_buf, tac_moves_buf, tac_scores_buf, cap_sq_buf, cap_pc_buf,
    deadline, ctrl
):
    ctrl[0] += 1
    if (ctrl[0] & 4095) == 0:
        if is_time_up(deadline):
            ctrl[1] = 1
            return np.int32(0), np.int32(-1)

    if king_pos < 0:
        return (np.int32(MATE_SCORE - ply) if turn == 0 else np.int32(-MATE_SCORE + ply)), np.int32(-1)
    if EDGE_MASK[king_pos] == 1 or n_att < 2:
        return (np.int32(-MATE_SCORE + ply) if turn == 0 else np.int32(MATE_SCORE - ply)), np.int32(-1)

    h_cur = h0 if turn == 0 else h1

    if ply > 0:
        if hash_in_array(h_cur, hist_hashes, hist_len):
            return compute_draw_score(turn, n_att, n_def), np.int32(-1)
        for pi in range(ply):
            if path_hashes[pi] == h_cur:
                return compute_draw_score(turn, n_att, n_def), np.int32(-1)

    if ply > 0:
        win_m = has_immediate_win(board, turn, king_pos, n_att, n_def)
        if win_m >= 0:
            return np.int32(MATE_SCORE - (ply + 1)), np.int32(win_m)

    if depth <= 0 or ply >= 58:
        qval = qsearch_apex(
            board, turn, king_pos, n_att, n_def, h0, h1,
            alpha, beta, ply, 4, root_role,
            hist_hashes, hist_len, path_hashes, zobrist,
            moves_buf, tac_moves_buf, tac_scores_buf, cap_sq_buf, cap_pc_buf,
            deadline, ctrl
        )
        return qval, np.int32(-1)

    orig_alpha = alpha
    tt_idx = np.int64(h_cur & TT_MASK)
    best_hint = np.int32(-1)
    if tt_key[tt_idx] == h_cur and tt_game[tt_idx] == cur_game:
        best_hint = tt_move[tt_idx]
        if ply > 0 and tt_gen[tt_idx] == cur_gen and tt_depth[tt_idx] >= depth:
            tval = tt_val[tt_idx]
            if tval > MATE_THRESH:
                tval = np.int32(tval - ply)
            elif tval < -MATE_THRESH:
                tval = np.int32(tval + ply)
            flag = tt_flag[tt_idx]
            if flag == TT_EXACT:
                return tval, best_hint
            elif flag == TT_LOWER:
                if tval > alpha:
                    alpha = tval
            elif flag == TT_UPPER:
                if tval < beta:
                    beta = tval
            if alpha >= beta:
                return tval, best_hint

    moves = moves_buf[ply]
    cnt = generate_moves(board, turn, moves)
    if cnt == 0:
        return compute_draw_score(turn, n_att, n_def), np.int32(-1)

    open_cnt, _ = find_king_open_rays(board, king_pos)
    in_danger = (turn == 0 and open_cnt >= 1)

    scores = scores_buf[ply]
    k1 = killers[ply, 0] if ply < MAX_PLY else np.int32(-1)
    k2 = killers[ply, 1] if ply < MAX_PLY else np.int32(-1)
    score_ab_moves(board, turn, king_pos, moves, cnt, best_hint, k1, k2, history_tbl, open_cnt, scores)

    path_hashes[ply] = h_cur
    cap_sq = cap_sq_buf[ply]
    cap_pc = cap_pc_buf[ply]
    opp = np.int8(1 - turn)

    best_val = np.int32(-INF_SCORE)
    best_move = moves[0]
    saw_draw_exact = False
    draw_ref = compute_draw_score(turn, n_att, n_def)
    opp_draw_ref = np.int32(-compute_draw_score(opp, n_att, n_def))

    for i in range(cnt):
        m = pick_next_move(moves, scores, i, cnt)
        src = m >> 7
        is_king_m = (src == king_pos)

        nk, na, nd, n_caps, mp = apply_move_inplace(board, m, king_pos, n_att, n_def, cap_sq, cap_pc)
        nh0, nh1 = update_dual_hash_after_move(h0, h1, m, mp, cap_sq, cap_pc, n_caps, zobrist)

        ext = 0
        if ply < 18 and n_caps >= 2:
            ext = 1
        new_depth = depth - 1 + ext

        if i == 0:
            val, _ = ab_search(
                board, opp, nk, na, nd, nh0, nh1,
                new_depth, np.int32(-beta), np.int32(-alpha), ply + 1, root_role,
                hist_hashes, hist_len, path_hashes, zobrist,
                tt_key, tt_val, tt_move, tt_depth, tt_flag, tt_gen, tt_game, cur_gen, cur_game,
                killers, history_tbl,
                moves_buf, scores_buf, tac_moves_buf, tac_scores_buf, cap_sq_buf, cap_pc_buf,
                deadline, ctrl
            )
            val = np.int32(-val)
        else:
            red = 0
            if (
                depth >= 3
                and i >= 6
                and n_caps == 0
                and (not is_king_m)
                and (not in_danger)
                and m != k1
                and m != k2
            ):
                red = 1
                if i >= 18 and depth >= 5:
                    red = 2
            search_d = new_depth - red
            if search_d < 0:
                search_d = 0

            val, _ = ab_search(
                board, opp, nk, na, nd, nh0, nh1,
                search_d, np.int32(-alpha - 1), np.int32(-alpha), ply + 1, root_role,
                hist_hashes, hist_len, path_hashes, zobrist,
                tt_key, tt_val, tt_move, tt_depth, tt_flag, tt_gen, tt_game, cur_gen, cur_game,
                killers, history_tbl,
                moves_buf, scores_buf, tac_moves_buf, tac_scores_buf, cap_sq_buf, cap_pc_buf,
                deadline, ctrl
            )
            val = np.int32(-val)

            if ctrl[1] == 0 and red > 0 and val > alpha:
                val, _ = ab_search(
                    board, opp, nk, na, nd, nh0, nh1,
                    new_depth, np.int32(-alpha - 1), np.int32(-alpha), ply + 1, root_role,
                    hist_hashes, hist_len, path_hashes, zobrist,
                    tt_key, tt_val, tt_move, tt_depth, tt_flag, tt_gen, tt_game, cur_gen, cur_game,
                    killers, history_tbl,
                    moves_buf, scores_buf, tac_moves_buf, tac_scores_buf, cap_sq_buf, cap_pc_buf,
                    deadline, ctrl
                )
                val = np.int32(-val)

            if ctrl[1] == 0 and val > alpha and val < beta:
                val, _ = ab_search(
                    board, opp, nk, na, nd, nh0, nh1,
                    new_depth, np.int32(-beta), np.int32(-alpha), ply + 1, root_role,
                    hist_hashes, hist_len, path_hashes, zobrist,
                    tt_key, tt_val, tt_move, tt_depth, tt_flag, tt_gen, tt_game, cur_gen, cur_game,
                    killers, history_tbl,
                    moves_buf, scores_buf, tac_moves_buf, tac_scores_buf, cap_sq_buf, cap_pc_buf,
                    deadline, ctrl
                )
                val = np.int32(-val)

        undo_move_inplace(board, m, mp, cap_sq, cap_pc, n_caps)

        if ctrl[1] != 0:
            return np.int32(0), best_move

        if val == draw_ref or val == opp_draw_ref:
            saw_draw_exact = True

        if val > best_val:
            best_val = val
            best_move = m
        if best_val > alpha:
            alpha = best_val
        if alpha >= beta:
            if n_caps == 0 and ply < MAX_PLY:
                if killers[ply, 0] != m:
                    killers[ply, 1] = killers[ply, 0]
                    killers[ply, 0] = m
                dst = m & 127
                bonus = depth * depth * 16
                nv = int(history_tbl[turn, src, dst]) + bonus
                if nv > 200000:
                    nv = 200000
                history_tbl[turn, src, dst] = np.int32(nv)
            break

    if ctrl[1] == 0 and (not (saw_draw_exact and (best_val == draw_ref or best_val == opp_draw_ref))):
        if tt_game[tt_idx] != cur_game or tt_gen[tt_idx] != cur_gen or tt_depth[tt_idx] <= depth:
            store_val = best_val
            if store_val > MATE_THRESH:
                store_val = np.int32(store_val + ply)
            elif store_val < -MATE_THRESH:
                store_val = np.int32(store_val - ply)
            flag = TT_EXACT
            if best_val <= orig_alpha:
                flag = TT_UPPER
            elif best_val >= beta:
                flag = TT_LOWER
            tt_key[tt_idx] = h_cur
            tt_val[tt_idx] = store_val
            tt_move[tt_idx] = best_move
            tt_depth[tt_idx] = np.int8(depth)
            tt_flag[tt_idx] = flag
            tt_gen[tt_idx] = cur_gen
            tt_game[tt_idx] = cur_game

    return best_val, best_move


@njit
def ab_search_root_candidates(
    board, turn, king_pos, n_att, n_def,
    cand_moves, n_cands, depth, alpha, beta,
    hist_hashes, hist_len, path_hashes, zobrist,
    tt_key, tt_val, tt_move, tt_depth, tt_flag, tt_gen, tt_game, cur_gen, cur_game,
    killers, history_tbl,
    moves_buf, scores_buf, tac_moves_buf, tac_scores_buf, cap_sq_buf, cap_pc_buf,
    deadline, ctrl, root_scores_out
):
    h0, h1 = compute_dual_hash(board, zobrist)
    h_cur = h0 if turn == 0 else h1
    path_hashes[0] = h_cur
    cap_sq = cap_sq_buf[0]
    cap_pc = cap_pc_buf[0]
    opp = np.int8(1 - turn)
    root_role = turn

    best_val = np.int32(-INF_SCORE)
    best_move = cand_moves[0]

    for i in range(n_cands):
        m = cand_moves[i]
        nk, na, nd, n_caps, mp = apply_move_inplace(board, m, king_pos, n_att, n_def, cap_sq, cap_pc)
        nh0, nh1 = update_dual_hash_after_move(h0, h1, m, mp, cap_sq, cap_pc, n_caps, zobrist)

        if i == 0:
            val, _ = ab_search(
                board, opp, nk, na, nd, nh0, nh1,
                depth - 1, np.int32(-beta), np.int32(-alpha), 1, root_role,
                hist_hashes, hist_len, path_hashes, zobrist,
                tt_key, tt_val, tt_move, tt_depth, tt_flag, tt_gen, tt_game, cur_gen, cur_game,
                killers, history_tbl,
                moves_buf, scores_buf, tac_moves_buf, tac_scores_buf, cap_sq_buf, cap_pc_buf,
                deadline, ctrl
            )
            val = np.int32(-val)
        else:
            val, _ = ab_search(
                board, opp, nk, na, nd, nh0, nh1,
                depth - 1, np.int32(-alpha - 1), np.int32(-alpha), 1, root_role,
                hist_hashes, hist_len, path_hashes, zobrist,
                tt_key, tt_val, tt_move, tt_depth, tt_flag, tt_gen, tt_game, cur_gen, cur_game,
                killers, history_tbl,
                moves_buf, scores_buf, tac_moves_buf, tac_scores_buf, cap_sq_buf, cap_pc_buf,
                deadline, ctrl
            )
            val = np.int32(-val)
            if ctrl[1] == 0 and val > alpha and val < beta:
                val, _ = ab_search(
                    board, opp, nk, na, nd, nh0, nh1,
                    depth - 1, np.int32(-beta), np.int32(-alpha), 1, root_role,
                    hist_hashes, hist_len, path_hashes, zobrist,
                    tt_key, tt_val, tt_move, tt_depth, tt_flag, tt_gen, tt_game, cur_gen, cur_game,
                    killers, history_tbl,
                    moves_buf, scores_buf, tac_moves_buf, tac_scores_buf, cap_sq_buf, cap_pc_buf,
                    deadline, ctrl
                )
                val = np.int32(-val)

        undo_move_inplace(board, m, mp, cap_sq, cap_pc, n_caps)

        if ctrl[1] != 0:
            return best_val, best_move, False

        root_scores_out[i] = val
        if val > best_val:
            best_val = val
            best_move = m
        if best_val > alpha:
            alpha = best_val
        if alpha >= beta:
            break

    return best_val, best_move, True


@njit
def root_tactical_filter(
    board, turn, king_pos, n_att, n_def, hist, hist_len, zobrist,
    avoid_root_rep, dedup_opening, moves_out, scores_out
):
    raw_moves = np.empty(256, dtype=np.int32)
    cnt = generate_moves(board, turn, raw_moves)
    if cnt == 0:
        return -1, 0

    if dedup_opening and cnt > 1:
        uniq = np.empty(256, dtype=np.int32)
        ucnt = 0
        for i in range(cnt):
            m = raw_moves[i]
            src = m >> 7
            dst = m & 127
            canon = (int(D4_SQ[0, src]) << 7) | int(D4_SQ[0, dst])
            for k in range(1, 8):
                cm = (int(D4_SQ[k, src]) << 7) | int(D4_SQ[k, dst])
                if cm < canon:
                    canon = cm
            seen = False
            for j in range(ucnt):
                if uniq[j] == canon:
                    seen = True
                    break
            if not seen:
                uniq[ucnt] = canon
                raw_moves[ucnt] = m
                ucnt += 1
        cnt = ucnt

    cap_sq = np.empty(4, dtype=np.int8)
    cap_pc = np.empty(4, dtype=np.int8)
    opp = np.int8(1 - turn)

    # 1. Immediate 1-ply win
    for i in range(cnt):
        m = raw_moves[i]
        nk, na, nd, nc, mp = apply_move_inplace(board, m, king_pos, n_att, n_def, cap_sq, cap_pc)
        won = (nk < 0) if turn == 0 else (nk >= 0 and (EDGE_MASK[nk] == 1 or na < 2))
        undo_move_inplace(board, m, mp, cap_sq, cap_pc, nc)
        if won:
            return m, 1

    safe_moves = np.empty(256, dtype=np.int32)
    safe_cnt = 0
    super_safe_moves = np.empty(256, dtype=np.int32)
    super_safe_cnt = 0

    for i in range(cnt):
        m = raw_moves[i]
        nk, na, nd, nc, mp = apply_move_inplace(board, m, king_pos, n_att, n_def, cap_sq, cap_pc)
        opp_win = has_immediate_win(board, opp, nk, na, nd)
        is_rep = hash_in_array(compute_hash(board, opp, zobrist), hist, hist_len)

        forced_2ply = False
        if opp_win < 0 and (not is_rep) and turn == 1 and nk >= 0:
            if is_unblockable_defender_threat(board, nk, na, nd):
                forced_2ply = True

        allows_escape = False
        if opp_win < 0 and turn == 0 and nk >= 0:
            allows_escape = has_defender_forced_escape(board, nk, na, nd)

        undo_move_inplace(board, m, mp, cap_sq, cap_pc, nc)

        if forced_2ply:
            return m, 1
        if opp_win < 0:
            safe_moves[safe_cnt] = m
            safe_cnt += 1
            if (not allows_escape) and (not (avoid_root_rep and is_rep)):
                super_safe_moves[super_safe_cnt] = m
                super_safe_cnt += 1

    if super_safe_cnt > 0:
        for i in range(super_safe_cnt):
            moves_out[i] = super_safe_moves[i]
        final_cnt = super_safe_cnt
    elif safe_cnt > 0:
        if avoid_root_rep:
            nr_cnt = 0
            for i in range(safe_cnt):
                m = safe_moves[i]
                nk, na, nd, nc, mp = apply_move_inplace(board, m, king_pos, n_att, n_def, cap_sq, cap_pc)
                is_rep = hash_in_array(compute_hash(board, opp, zobrist), hist, hist_len)
                undo_move_inplace(board, m, mp, cap_sq, cap_pc, nc)
                if not is_rep:
                    moves_out[nr_cnt] = m
                    nr_cnt += 1
            if nr_cnt > 0:
                final_cnt = nr_cnt
            else:
                for i in range(safe_cnt):
                    moves_out[i] = safe_moves[i]
                final_cnt = safe_cnt
        else:
            for i in range(safe_cnt):
                moves_out[i] = safe_moves[i]
            final_cnt = safe_cnt
    else:
        for i in range(cnt):
            moves_out[i] = raw_moves[i]
        final_cnt = cnt

    # Order root candidates by 1-ply eval so depth-1 & emergency fallback are immediately strong
    for i in range(final_cnt):
        m = moves_out[i]
        nk, na, nd, nc, mp = apply_move_inplace(board, m, king_pos, n_att, n_def, cap_sq, cap_pc)
        ev = eval_apex_attacker(board, opp, nk, na, nd, turn)
        undo_move_inplace(board, m, mp, cap_sq, cap_pc, nc)
        scores_out[i] = int(ev) if turn == 0 else int(-ev)

    # Insertion sort descending
    for i in range(1, final_cnt):
        km = moves_out[i]
        ks = scores_out[i]
        j = i - 1
        while j >= 0 and scores_out[j] < ks:
            moves_out[j + 1] = moves_out[j]
            scores_out[j + 1] = scores_out[j]
            j -= 1
        moves_out[j + 1] = km
        scores_out[j + 1] = ks

    return -1, final_cnt


# =====================================================================
# Official Tablut.py Player Class (Team36 / M10X)
# =====================================================================
class Player:
    """Drop-in Player class for JC4004 Tablut.py framework (Team36 / M10X)."""
    _WARMED_UP = False

    def __init__(self, seed=42):
        self.name = "Team36"
        self.seed = int(seed)

        # Pre-allocate TT and ply-indexed stack buffers outside 60s game clock (zero in-search malloc)
        self.tt_key = np.zeros(TT_SIZE, dtype=np.uint64)
        self.tt_val = np.zeros(TT_SIZE, dtype=np.int32)
        self.tt_move = np.full(TT_SIZE, -1, dtype=np.int32)
        self.tt_depth = np.zeros(TT_SIZE, dtype=np.int8)
        self.tt_flag = np.zeros(TT_SIZE, dtype=np.int8)
        self.tt_gen = np.zeros(TT_SIZE, dtype=np.uint16)
        self.tt_game = np.zeros(TT_SIZE, dtype=np.uint16)
        self.killers = np.full((MAX_PLY, 2), -1, dtype=np.int32)
        self.history_tbl = np.zeros((2, 81, 81), dtype=np.int32)
        self.path_hashes = np.zeros(MAX_PLY, dtype=np.uint64)
        self.moves_buf = np.empty((MAX_PLY, MAX_MOVES), dtype=np.int32)
        self.scores_buf = np.empty((MAX_PLY, MAX_MOVES), dtype=np.int32)
        self.tac_moves_buf = np.empty((MAX_PLY, MAX_MOVES), dtype=np.int32)
        self.tac_scores_buf = np.empty((MAX_PLY, MAX_MOVES), dtype=np.int32)
        self.cap_sq_buf = np.empty((MAX_PLY, 4), dtype=np.int8)
        self.cap_pc_buf = np.empty((MAX_PLY, 4), dtype=np.int8)
        self.ctrl = np.zeros(2, dtype=np.int64)

        self.time_budget_safe = 57.2
        self.time_used = 0.0
        self.moves_played = 0
        self.my_role = None
        self.last_board_after_my_move = None
        self.last_att_cnt = -1
        self.last_def_cnt = -1
        self.hist_hashes = np.zeros(512, dtype=np.uint64)
        self.hist_len = 0
        self.tt_gen_counter = 1
        self.tt_game_counter = 1

        if not Player._WARMED_UP:
            self._warmup_jit()
            Player._WARMED_UP = True

    def _bump_tt_gen(self):
        self.tt_gen_counter += 1
        if self.tt_gen_counter >= 65000:
            self.tt_gen.fill(0)
            self.tt_gen_counter = 1

    def _bump_tt_game(self):
        self.tt_game_counter += 1
        if self.tt_game_counter >= 65000:
            self.tt_game.fill(0)
            self.tt_game_counter = 1

    def _record_hash(self, h):
        h_u64 = np.uint64(h)
        if self.hist_len < len(self.hist_hashes):
            if not hash_in_array(h_u64, self.hist_hashes, self.hist_len):
                self.hist_hashes[self.hist_len] = h_u64
                self.hist_len += 1

    def _reset_game_state(self, role):
        self.time_used = 0.0
        self.moves_played = 0
        self.my_role = role
        self.last_board_after_my_move = None
        self.last_att_cnt = -1
        self.last_def_cnt = -1
        self.hist_len = 0
        self.history_tbl.fill(0)
        self.killers.fill(-1)
        self._bump_tt_game()
        self._bump_tt_gen()
        self._record_hash(compute_hash(INIT_BOARD_ARR, np.int8(0), ZOBRIST_TABLE))

    def _warmup_jit(self):
        b = INIT_BOARD_ARR.copy()
        kp, na, nd = 40, 16, 8
        m_out = np.empty(MAX_MOVES, dtype=np.int32)
        s_out = np.empty(MAX_MOVES, dtype=np.int32)
        rs_out = np.empty(MAX_MOVES, dtype=np.int32)
        root_tactical_filter(b, np.int8(0), kp, na, nd, self.hist_hashes, 0, ZOBRIST_TABLE, True, True, m_out, s_out)
        root_tactical_filter(b, np.int8(1), kp, na, nd, self.hist_hashes, 0, ZOBRIST_TABLE, True, False, m_out, s_out)
        self.ctrl[0] = 0
        self.ctrl[1] = 0
        dl = time.perf_counter() + 0.5
        ab_search_root_candidates(
            b, np.int8(0), int(kp), int(na), int(nd),
            m_out, 4, 2, np.int32(-INF_SCORE), np.int32(INF_SCORE),
            self.hist_hashes, 0, self.path_hashes, ZOBRIST_TABLE,
            self.tt_key, self.tt_val, self.tt_move, self.tt_depth, self.tt_flag, self.tt_gen, self.tt_game,
            np.uint16(1), np.uint16(1),
            self.killers, self.history_tbl,
            self.moves_buf, self.scores_buf, self.tac_moves_buf, self.tac_scores_buf,
            self.cap_sq_buf, self.cap_pc_buf,
            dl, self.ctrl, rs_out
        )
        self.history_tbl.fill(0)
        self.killers.fill(-1)
        self.tt_gen.fill(0)
        self.tt_game.fill(0)

    def _compute_budget(self, board, turn, king_pos):
        rem = self.time_budget_safe - self.time_used
        if rem <= 0.15:
            return 0.01, 0.01

        if turn == 1:
            est_left = max(17.0, 30.0 - self.moves_played * 0.30)
            if rem < 14.0:
                est_left = max(est_left, 23.0)
            base = rem / est_left
            mult = 0.72 if self.moves_played < 2 else (1.08 if self.moves_played < 18 else 1.0)
            if king_pos >= 0:
                open_cnt, _ = find_king_open_rays(board, king_pos)
                if open_cnt >= 1 or EDGE_DIST[king_pos] <= 1:
                    mult *= 1.25
            base = min(base * mult, rem * 0.12, 2.0)
            max_b = min(base * 1.55, rem * 0.17, 2.9)
        else:
            est_left = max(18.0, 34.0 - self.moves_played * 0.35)
            if rem < 15.0:
                est_left = max(est_left, 24.0)
            base = rem / est_left
            mult = 0.55 if self.moves_played == 0 else (1.12 if self.moves_played < 20 else 1.0)
            if king_pos >= 0:
                open_cnt, _ = find_king_open_rays(board, king_pos)
                if open_cnt >= 1 or EDGE_DIST[king_pos] <= 1:
                    mult *= 1.25
            base = min(base * mult, rem * 0.13, 2.3)
            max_b = min(base * 1.65, rem * 0.19, 3.4)

        return max(0.03, base), max(0.04, max_b)

    def _select_move(self, py_board, turn):
        t0 = time.perf_counter()
        board, king_pos, n_att, n_def = board_from_py(py_board)

        is_new_game = (
            self.my_role != turn
            or (self.last_att_cnt >= 0 and (n_att > self.last_att_cnt or n_def > self.last_def_cnt))
            or (
                self.moves_played > 0
                and n_att == 16
                and n_def == 8
                and king_pos == 40
                and np.array_equal(board, INIT_BOARD_ARR)
            )
            or (
                self.last_board_after_my_move is not None
                and n_att == self.last_att_cnt
                and n_def == self.last_def_cnt
                and int(np.sum(board != self.last_board_after_my_move)) != 2
            )
        )
        if is_new_game:
            self._reset_game_state(turn)

        cur_hash = compute_hash(board, np.int8(turn), ZOBRIST_TABLE)
        self._record_hash(cur_hash)

        cand_moves = np.empty(256, dtype=np.int32)
        cand_scores = np.empty(256, dtype=np.int32)
        dedup_open = (turn == 0 and self.moves_played == 0 and n_att == 16 and n_def == 8 and king_pos == 40)
        # Allow Defender to consider repetition draws when severely down in material (<=2 defenders)
        avoid_rep = True if (turn == 0 or n_def >= 3) else False

        forced_m, n_cands = root_tactical_filter(
            board, np.int8(turn), king_pos, n_att, n_def,
            self.hist_hashes, self.hist_len, ZOBRIST_TABLE,
            avoid_rep, dedup_open, cand_moves, cand_scores
        )
        if forced_m >= 0:
            return self._finalize_move(board, turn, king_pos, n_att, n_def, int(forced_m), t0)
        if n_cands == 0:
            return [[0, 0], [0, 0]]
        if n_cands == 1:
            return self._finalize_move(board, turn, king_pos, n_att, n_def, int(cand_moves[0]), t0)

        # Emergency low-time return (already ordered by exact 1-ply eval_apex_attacker!)
        if self.time_budget_safe - self.time_used < 0.20:
            return self._finalize_move(board, turn, king_pos, n_att, n_def, int(cand_moves[0]), t0)

        base_budget, max_budget = self._compute_budget(board, turn, king_pos)

        # Iterative-deepening PVS + Aspiration + Symmetric Dual QSearch
        self._bump_tt_gen()
        self.killers.fill(-1)
        self.history_tbl >>= 2

        work_moves = cand_moves[:n_cands].copy()
        root_scores = np.zeros(n_cands, dtype=np.int32)
        best_move = int(work_moves[0])
        best_val = int(cand_scores[0])
        prev_val = best_val
        prev_best = -1
        stable_depths = 0
        cur_gen = np.uint16(self.tt_gen_counter)
        cur_game = np.uint16(self.tt_game_counter)

        soft_dl = t0 + base_budget
        hard_dl = t0 + max_budget
        target_dl = soft_dl

        for depth in range(1, 22):
            now = time.perf_counter()
            if depth > 1 and now >= target_dl:
                break
            rem_total = self.time_budget_safe - (self.time_used + (now - t0))
            if rem_total <= 0.05:
                break

            if depth >= 3 and abs(prev_val) < FORCED_THRESH:
                alpha = max(-int(INF_SCORE), prev_val - 180)
                beta = min(int(INF_SCORE), prev_val + 180)
            else:
                alpha = -int(INF_SCORE)
                beta = int(INF_SCORE)

            done = False
            val = prev_val
            mv = best_move
            while True:
                self.ctrl[0] = 0
                self.ctrl[1] = 0
                v_i32, m_i32, ok = ab_search_root_candidates(
                    board, np.int8(turn), int(king_pos), int(n_att), int(n_def),
                    work_moves, int(n_cands), int(depth), np.int32(alpha), np.int32(beta),
                    self.hist_hashes, int(self.hist_len), self.path_hashes, ZOBRIST_TABLE,
                    self.tt_key, self.tt_val, self.tt_move, self.tt_depth, self.tt_flag, self.tt_gen, self.tt_game,
                    cur_gen, cur_game,
                    self.killers, self.history_tbl,
                    self.moves_buf, self.scores_buf, self.tac_moves_buf, self.tac_scores_buf,
                    self.cap_sq_buf, self.cap_pc_buf,
                    hard_dl, self.ctrl, root_scores
                )
                if not ok:
                    done = False
                    break
                val = int(v_i32)
                mv = int(m_i32)
                if val <= alpha and alpha > -int(INF_SCORE):
                    alpha = -int(INF_SCORE)
                    target_dl = hard_dl
                    continue
                if val >= beta and beta < int(INF_SCORE):
                    beta = int(INF_SCORE)
                    continue
                done = True
                break

            if not done:
                break

            best_move = mv
            best_val = val

            # Explicitly promote best_move to slot 0, order remaining by descending score
            order = np.argsort(-root_scores[:n_cands])
            work_moves = work_moves[order]
            root_scores[:n_cands] = root_scores[order]
            if int(work_moves[0]) != best_move:
                pos = int(np.where(work_moves == best_move)[0][0])
                work_moves[0], work_moves[pos] = work_moves[pos], work_moves[0]
                root_scores[0], root_scores[pos] = root_scores[pos], root_scores[0]

            if best_move == prev_best:
                stable_depths += 1
            else:
                stable_depths = 0
                prev_best = best_move
                if depth >= 4:
                    target_dl = min(hard_dl, t0 + base_budget * 1.35)

            if depth >= 3 and best_val < prev_val - 120:
                target_dl = hard_dl
            prev_val = best_val

            if best_val >= FORCED_THRESH:
                break

            elapsed = time.perf_counter() - t0
            if depth >= 4 and elapsed >= base_budget * 0.56 and stable_depths >= 2:
                break

        return self._finalize_move(board, turn, king_pos, n_att, n_def, best_move, t0)

    def _finalize_move(self, board, turn, king_pos, n_att, n_def, move_code, t0):
        b_after = board.copy()
        _, na_after, nd_after, _, _ = apply_move_inplace(
            b_after, np.int32(move_code), king_pos, n_att, n_def,
            self.cap_sq_buf[0], self.cap_pc_buf[0]
        )
        h_after = compute_hash(b_after, np.int8(1 - turn), ZOBRIST_TABLE)
        self._record_hash(h_after)

        self.last_board_after_my_move = b_after
        self.last_att_cnt = int(na_after)
        self.last_def_cnt = int(nd_after)
        self.moves_played += 1
        self.time_used += time.perf_counter() - t0

        src = move_code >> 7
        dst = move_code & 127
        return [[src // 9, src % 9], [dst // 9, dst % 9]]

    def play_attacker(self, board):
        return self._select_move(board, 0)

    def play_defender(self, board):
        return self._select_move(board, 1)
