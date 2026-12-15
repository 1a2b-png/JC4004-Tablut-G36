"""
Core Numba-accelerated Tablut game engine, evaluation functions, and Hybrid MCTS.
Strictly uses only Python standard library, numpy, and numba (all in requirements.txt).
100% rule-compatible with official Tablut.py (JC4004 2026-27).
"""

import math
import random
import time
import numpy as np
from numba import njit

# Piece encoding
EMPTY = np.int8(0)
ATTACKER = np.int8(1)
DEFENDER = np.int8(2)
KING = np.int8(3)
CASTLE = np.int8(4)

# Turns
TURN_ATT = np.int8(0)
TURN_DEF = np.int8(1)

# Terminal results
RES_ONGOING = np.int8(0)
RES_ATT_WIN = np.int8(1)
RES_DEF_WIN = np.int8(2)
RES_DRAW = np.int8(3)

# Selection modes
SEL_UCT = 0
SEL_PUCT = 1

# Leaf evaluation modes
LEAF_RANDOM_ROLLOUT = 0
LEAF_HEURISTIC_ROLLOUT = 1
LEAF_STATIC_TACTICAL = 2
LEAF_MINIMAX_2PLY = 3
LEAF_STATIC_PLUS = 4

# Evaluation tiers
EVAL_BASIC = 0
EVAL_DIST = 1
EVAL_STRATEGIC = 2
EVAL_STRATEGIC_V2 = 3

# Directions: up, left, down, right (matching Tablut.py dir_row=[-1,0,1,0], dir_col=[0,-1,0,1])
DR = np.array([-1, 0, 1, 0], dtype=np.int8)
DC = np.array([0, -1, 0, 1], dtype=np.int8)

# Precompute Zobrist table identical to Tablut.py (ZOBRIST_SEED = 42)
def _build_zobrist_table():
    rng = random.Random(42)
    table = np.zeros((81, 3, 2), dtype=np.uint64)
    for sq in range(81):
        for piece in range(3):
            for turn in range(2):
                table[sq, piece, turn] = np.uint64(rng.getrandbits(64))
    return table

ZOBRIST_TABLE = _build_zobrist_table()

# Precompute orthogonal neighbor lookup and castle-cross mask
CASTLE_CROSS = np.zeros(81, dtype=np.int8)
for _sq in (31, 39, 40, 41, 49):
    CASTLE_CROSS[_sq] = 1

EDGE_MASK = np.zeros(81, dtype=np.int8)
for _r in range(9):
    for _c in range(9):
        if _r == 0 or _r == 8 or _c == 0 or _c == 8:
            EDGE_MASK[_r * 9 + _c] = 1

# Good attacker blockade ring squares (near edges/corners that restrict king rays)
BLOCKADE_BONUS = np.zeros(81, dtype=np.int8)
for _r in range(9):
    for _c in range(9):
        if (_r in (1, 7) and _c in (2, 3, 5, 6)) or (_c in (1, 7) and _r in (2, 3, 5, 6)):
            BLOCKADE_BONUS[_r * 9 + _c] = 3
        elif (_r in (2, 6) and _c in (2, 6)):
            BLOCKADE_BONUS[_r * 9 + _c] = 4
        elif (_r in (0, 8) and _c in (1, 2, 6, 7)) or (_c in (0, 8) and _r in (1, 2, 6, 7)):
            BLOCKADE_BONUS[_r * 9 + _c] = 1


def board_from_py(py_board):
    """Convert 9x9 Python list board from Tablut.py into (int8[81], king_pos, n_att, n_def)."""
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


@njit
def compute_hash(board, turn, zobrist):
    """Bit-exact Zobrist hash matching Tablut.py."""
    h = np.uint64(0)
    for sq in range(81):
        p = board[sq]
        if p == 1 or p == 2 or p == 3:
            h ^= zobrist[sq, p - 1, turn]
    return h


@njit
def hash_in_array(h, hist, hist_len):
    for i in range(hist_len):
        if hist[i] == h:
            return True
    return False


@njit
def generate_moves(board, turn, moves_out):
    """Generate all legal moves into moves_out (int32[256]). Returns count."""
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
def has_any_legal_move(board, turn):
    """Fast O(pieces) check matching Tablut.py lines 211-230."""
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
        for d in range(4):
            nr = r + DR[d]
            nc = c + DC[d]
            if 0 <= nr < 9 and 0 <= nc < 9:
                nsq = nr * 9 + nc
                cell = board[nsq]
                if cell == 0:
                    return True
                elif cell == 4:
                    # Castle is at (4,4); opposite side is always in bounds
                    nsq2 = (r + 2 * DR[d]) * 9 + (c + 2 * DC[d])
                    if board[nsq2] == 0:
                        return True
    return False


@njit
def apply_move_inplace(board, move, king_pos, n_att, n_def, cap_sq, cap_pc):
    """
    Apply a legal move in-place. Records captured squares/pieces in cap_sq/cap_pc (length 4).
    Returns (new_king_pos, new_n_att, new_n_def, n_caps, moved_piece).
    Exact semantic match to Tablut.py make_move + test_captures.
    """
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

        r1 = er + dr
        c1 = ec + dc
        sq1 = r1 * 9 + c1
        sq2 = r2 * 9 + c2
        p1 = board[sq1]
        p2 = board[sq2]

        if piece == 2 or piece == 3:
            # Case 1: Defender or King captures Attacker
            if p1 == 1 and (p2 == 2 or p2 == 3 or p2 == 4):
                board[sq1] = 0
                cap_sq[n_caps] = sq1
                cap_pc[n_caps] = 1
                n_caps += 1
                n_att -= 1
        else:
            # Case 2: Attacker captures Defender
            if p1 == 2:
                if p2 == 1 or p2 == 4:
                    board[sq1] = 0
                    cap_sq[n_caps] = sq1
                    cap_pc[n_caps] = 2
                    n_caps += 1
                    n_def -= 1
                elif p2 == 3 and sq2 == 40:
                    # Special case: King in castle surrounded by 3 attackers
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
            # Case 3: Attacker captures King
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
                    # sq1 in {31,39,40,41,49}, all 4 orthogonal neighbors are in bounds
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
def undo_move_inplace(board, move, moved_piece, cap_sq, cap_pc, n_caps):
    """Exact inverse of apply_move_inplace."""
    for i in range(n_caps):
        board[cap_sq[i]] = cap_pc[i]
    src = move >> 7
    dst = move & 127
    board[dst] = 0
    board[src] = moved_piece


@njit
def check_terminal_fast(board, next_turn, king_pos, n_att):
    """Check win/loss/no-moves (without history repetition check)."""
    if king_pos != -1:
        if EDGE_MASK[king_pos] == 1:
            return RES_DEF_WIN
    else:
        return RES_ATT_WIN
    if n_att < 2:
        return RES_DEF_WIN
    if not has_any_legal_move(board, next_turn):
        return RES_DRAW
    return RES_ONGOING


@njit
def count_king_open_edges(board, king_pos):
    """Count how many orthogonal rays from king_pos reach the board edge unobstructed."""
    if king_pos < 0:
        return 0
    r = king_pos // 9
    c = king_pos % 9
    open_cnt = 0

    # Up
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
        open_cnt += 1

    # Down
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
        open_cnt += 1

    # Left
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
        open_cnt += 1

    # Right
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
        open_cnt += 1

    return open_cnt


@njit
def has_immediate_win(board, turn, king_pos, n_att, n_def):
    """
    Fast check: does `turn` have a 1-ply winning move?
    Returns winning move code, or -1 if none.
    """
    if king_pos < 0:
        return -1

    if turn == 1:
        # 1. Can King reach an edge directly?
        kr = king_pos // 9
        kc = king_pos % 9
        # Up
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
        # Down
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
        # Left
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
        # Right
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

        # 2. If n_att <= 4, can defender capture down to <2 attackers?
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
        # Attacker wins in 1 ply ONLY by capturing the King.
        # Check empty squares adjacent to King that complete a capture.
        kr = king_pos // 9
        kc = king_pos % 9
        in_cross = CASTLE_CROSS[king_pos] == 1

        # Determine which adjacent empty square(s) would complete King capture
        if in_cross:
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
            # Can any attacker slide into empty_target?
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
            # Non-cross King: need an attacker on one side and empty on opposite side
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
                        # Can any attacker slide to sq_tgt?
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
def evaluate_board(board, turn, king_pos, n_att, n_def, eval_tier):
    """
    Evaluate non-terminal board from ATTACKER's perspective in [0.0, 1.0].
    (0.5 = balanced, >0.5 favors Attacker, <0.5 favors Defender.)
    """
    if king_pos < 0:
        return 1.0
    if EDGE_MASK[king_pos] == 1 or n_att < 2:
        return 0.0

    if eval_tier == EVAL_BASIC:
        score = (n_att - 1.9 * n_def) * 0.18
        return 1.0 / (1.0 + math.exp(-score))

    kr = king_pos // 9
    kc = king_pos % 9
    open_edges = count_king_open_edges(board, king_pos)

    # Check immediate tactical threat by side to move
    if turn == 1 and open_edges >= 1:
        return 0.02
    if turn == 0 and open_edges >= 2:
        # Unstoppable double escape threat unless attacker captures King right now
        if has_immediate_win(board, 0, king_pos, n_att, n_def) >= 0:
            return 0.98
        return 0.04

    # King surround count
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

    dist_edge = min(min(kr, 8 - kr), min(kc, 8 - kc))

    if eval_tier == EVAL_DIST:
        score = (
            (n_att * 1.0 - n_def * 1.95) * 0.25
            + dist_edge * 0.22
            - open_edges * 1.15
            + surr_hostile * 0.45
            - surr_def * 0.15
        )
        return 1.0 / (1.0 + math.exp(-score))

    # EVAL_STRATEGIC: rich asymmetric domain evaluation
    # 1. Dynamic material value (low attacker count is dangerous)
    att_val = n_att * 1.05
    if n_att <= 6:
        att_val -= (7 - n_att) * 0.45
    def_val = n_def * 2.05
    score = (att_val - def_val) * 0.28

    # 2. King escape threats (direct + 1-move fork setup)
    if open_edges == 1:
        score -= 1.05 if turn == 0 else 2.80
    elif open_edges >= 2:
        score -= 3.20

    # Scan King's legal landing squares to measure mobility & 2-ply escape forks
    king_mob = 0
    king_fork_sq = 0
    king_single_escape_sq = 0
    for d in range(4):
        dr = DR[d]
        dc = DC[d]
        nr = kr + dr
        nc = kc + dc
        while 0 <= nr < 9 and 0 <= nc < 9:
            sq = nr * 9 + nc
            cell = board[sq]
            if cell == 0:
                king_mob += 1
                # Check perpendicular rays from (nr, nc) to edge (fast!)
                perp_open = 0
                if dr != 0:
                    # Check left & right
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
                    # Check up & down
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
                if perp_open >= 2:
                    king_fork_sq += 1
                elif perp_open == 1:
                    king_single_escape_sq += 1
            elif cell != 4:
                break
            nr += dr
            nc += dc

    score -= king_mob * 0.08
    score -= min(king_fork_sq, 3) * 0.55
    score -= min(king_single_escape_sq, 4) * 0.16
    if king_mob == 0:
        score += 0.90

    # 3. Rule-aware King capture / surround pressure
    in_cross = CASTLE_CROSS[king_pos] == 1
    if in_cross:
        # Need 4 hostile neighbors (empty castle counts as 1)
        if surr_hostile >= 3:
            score += 1.65 if turn == 0 else 0.85
        elif surr_hostile == 2:
            score += 0.55
        elif surr_hostile == 1:
            score += 0.15
        if king_pos == 40:
            score += 0.30  # King still locked in castle favors attacker
    else:
        # Need 2 opposite attackers
        if surr_hostile >= 2:
            score += 1.25
        elif surr_hostile == 1:
            score += 0.55 if turn == 0 else 0.25
        # Distance to edge matters more once King leaves castle
        score += (dist_edge - 2.0) * 0.18

    score -= surr_def * 0.14

    # 4. Attacker blockade & positional cohesion
    block_pts = 0
    edge_guard_pts = 0
    for sq in range(81):
        p = board[sq]
        if p == 1:
            block_pts += BLOCKADE_BONUS[sq]
            if eval_tier == EVAL_STRATEGIC_V2:
                # Extra credit for attackers flanking King's row/col or near King
                r = sq // 9
                c = sq % 9
                if abs(r - kr) <= 2 and abs(c - kc) <= 2:
                    edge_guard_pts += 2
                elif r == kr or c == kc:
                    edge_guard_pts += 1

    if eval_tier == EVAL_STRATEGIC_V2:
        # Enhanced v2 weights: penalize King fork setups and unblocked rays harder for Attacker
        score -= min(king_fork_sq, 4) * 0.40
        score -= min(king_single_escape_sq, 4) * 0.10
        score += block_pts * 0.035 + edge_guard_pts * 0.045
        if open_edges == 1 and turn == 0:
            score -= 0.35  # Even with attacker to move, 1 open edge demands a tempo to block
    else:
        score += block_pts * 0.025

    # Clamp exponent for numerical stability
    if score > 8.0:
        score = 8.0
    elif score < -8.0:
        score = -8.0
    return 1.0 / (1.0 + math.exp(-score))


@njit
def score_moves_heuristic(board, turn, king_pos, n_att, n_def, moves, n_moves, scores_out):
    """
    Fast move scoring for PUCT priors, Progressive Widening sorting, and heuristic playouts.
    Higher score = stronger tactical/strategic candidate.
    """
    kr = king_pos // 9
    kc = king_pos % 9
    cap_sq = np.empty(4, dtype=np.int8)
    cap_pc = np.empty(4, dtype=np.int8)

    # Identify king open-edge blocking rays if attacker's turn
    king_open = count_king_open_edges(board, king_pos) if king_pos >= 0 else 0

    for i in range(n_moves):
        m = moves[i]
        src = m >> 7
        dst = m & 127
        piece = board[src]
        er = dst // 9
        ec = dst % 9
        s = 1.0

        # Apply move quickly to inspect exact captures & terminal status
        nk, na, nd, n_caps, mp = apply_move_inplace(board, m, king_pos, n_att, n_def, cap_sq, cap_pc)

        if turn == 1:
            # Defender move
            if nk != -1 and EDGE_MASK[nk] == 1:
                s = 1000.0
            elif na < 2:
                s = 950.0
            else:
                if n_caps > 0:
                    s += 45.0 * n_caps
                if piece == 3:
                    # King move: check open rays from new square
                    new_open = count_king_open_edges(board, nk)
                    if new_open >= 2:
                        s += 120.0
                    elif new_open == 1:
                        s += 38.0
                    # Prefer moving toward edges when safe
                    old_d = min(min(kr, 8 - kr), min(kc, 8 - kc))
                    new_d = min(min(er, 8 - er), min(ec, 8 - ec))
                    s += (old_d - new_d) * 8.0
                    if src == 40:
                        s += 10.0
                else:
                    # Defender piece move: did it open an edge ray for King?
                    if (src // 9 == kr or src % 9 == kc) and not (er == kr or ec == kc):
                        new_open = count_king_open_edges(board, nk)
                        if new_open > king_open:
                            s += 42.0 * (new_open - king_open)
                    # Near king protection or edge-control
                    dk = abs(er - kr) + abs(ec - kc)
                    if dk == 1:
                        s += 8.0
                    elif dk == 2:
                        s += 4.0
        else:
            # Attacker move
            if nk < 0:
                s = 1000.0
            else:
                if n_caps > 0:
                    s += 55.0 * n_caps
                # Blocking an open King ray to the edge!
                if king_open > 0 and (er == kr or ec == kc):
                    new_open = count_king_open_edges(board, nk)
                    if new_open < king_open:
                        s += 95.0 * (king_open - new_open)
                # Moving adjacent to King (surround pressure)
                dk = abs(er - kr) + abs(ec - kc)
                if dk == 1:
                    s += 32.0
                    # Extra bonus if opposite side already has an attacker/castle
                    opp_r = 2 * kr - er
                    opp_c = 2 * kc - ec
                    if 0 <= opp_r < 9 and 0 <= opp_c < 9:
                        opp_p = board[opp_r * 9 + opp_c]
                        if opp_p == 1 or opp_p == 4:
                            s += 28.0
                elif dk == 2:
                    s += 8.0
                s += BLOCKADE_BONUS[dst] * 2.5

        undo_move_inplace(board, m, mp, cap_sq, cap_pc, n_caps)
        scores_out[i] = s


@njit
def sort_moves_desc(moves, scores, n_moves):
    """In-place insertion sort (fast for n_moves <= 160)."""
    for i in range(1, n_moves):
        km = moves[i]
        ks = scores[i]
        j = i - 1
        while j >= 0 and scores[j] < ks:
            moves[j + 1] = moves[j]
            scores[j + 1] = scores[j]
            j -= 1
        moves[j + 1] = km
        scores[j + 1] = ks


@njit
def scores_to_priors(scores, n_moves, temp, priors_out):
    """Convert move scores to softmax prior probabilities."""
    if n_moves == 0:
        return
    max_s = scores[0]
    for i in range(1, n_moves):
        if scores[i] > max_s:
            max_s = scores[i]
    total = 0.0
    for i in range(n_moves):
        v = (scores[i] - max_s) / temp
        if v < -20.0:
            v = -20.0
        e = math.exp(v)
        priors_out[i] = e
        total += e
    inv = 1.0 / total
    for i in range(n_moves):
        priors_out[i] *= inv


@njit
def xorshift64(state):
    x = state
    x ^= (x << np.uint64(13))
    x ^= (x >> np.uint64(7))
    x ^= (x << np.uint64(17))
    return x


@njit
def has_defender_double_escape_threat(board, king_pos, n_att, n_def):
    """
    Fast check (when Defender is to move): can Defender in 1 move reach a position where
    King has >= 2 unobstructed edge rays and Attacker has no immediate King capture?
    """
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
        # Only King moves or Defender moves leaving King's row/col can increase King's open edges
        if src != king_pos and (src // 9 != kr and src % 9 != kc):
            continue
        nk, na, nd, nc, mp = apply_move_inplace(board, m, king_pos, n_att, n_def, cap_sq, cap_pc)
        found = False
        if nk >= 0:
            if EDGE_MASK[nk] == 1 or na < 2:
                found = True
            elif count_king_open_edges(board, nk) >= 2:
                if has_immediate_win(board, 0, nk, na, nd) < 0:
                    found = True
        undo_move_inplace(board, m, mp, cap_sq, cap_pc, nc)
        if found:
            return True
    return False


@njit
def playout_leaf(board, turn, king_pos, n_att, n_def, leaf_mode, eval_tier, rollout_depth, mm_w1, mm_w2, rng_state):
    """
    Evaluate a leaf node from ATTACKER's perspective in [0.0, 1.0].
    Returns (value_for_attacker, new_rng_state).
    """
    # Always check terminal first
    res = check_terminal_fast(board, turn, king_pos, n_att)
    if res == RES_ATT_WIN:
        return 1.0, rng_state
    elif res == RES_DEF_WIN:
        return 0.0, rng_state
    elif res == RES_DRAW:
        return 0.5, rng_state

    if leaf_mode == LEAF_STATIC_TACTICAL:
        # 1-ply immediate win check + strategic static eval
        win_m = has_immediate_win(board, turn, king_pos, n_att, n_def)
        if win_m >= 0:
            return (1.0 if turn == 0 else 0.0), rng_state
        return evaluate_board(board, turn, king_pos, n_att, n_def, eval_tier), rng_state

    if leaf_mode == LEAF_STATIC_PLUS:
        # Fast quiescence-gated tactical static leaf:
        # 1. Immediate 1-ply win check
        win_m = has_immediate_win(board, turn, king_pos, n_att, n_def)
        if win_m >= 0:
            return (1.0 if turn == 0 else 0.0), rng_state
        # 2. If Defender to move, check 1-ply double-escape fork threat
        if turn == 1 and has_defender_double_escape_threat(board, king_pos, n_att, n_def):
            return 0.05, rng_state
        # 3. If King has an open edge or >=2 attackers nearby, do narrow 2-ply verification
        open_e = count_king_open_edges(board, king_pos)
        if open_e >= 1:
            val = minimax_tactical_2ply(board, turn, king_pos, n_att, n_def, eval_tier, 8, 6, True)
            return val, rng_state
        return evaluate_board(board, turn, king_pos, n_att, n_def, eval_tier), rng_state

    if leaf_mode == LEAF_MINIMAX_2PLY:
        # Hybrid selective 2-ply tactical Alpha-Beta at leaf
        detect_fork = (eval_tier == EVAL_STRATEGIC_V2)
        val = minimax_tactical_2ply(board, turn, king_pos, n_att, n_def, eval_tier, mm_w1, mm_w2, detect_fork)
        return val, rng_state

    # Rollout modes (random or epsilon-greedy heuristic)
    b = board.copy()
    t = turn
    kp = king_pos
    na = n_att
    nd = n_def
    moves = np.empty(256, dtype=np.int32)
    scores = np.empty(256, dtype=np.float64)
    cap_sq = np.empty(4, dtype=np.int8)
    cap_pc = np.empty(4, dtype=np.int8)

    for _ in range(rollout_depth):
        if leaf_mode == LEAF_HEURISTIC_ROLLOUT:
            win_m = has_immediate_win(b, t, kp, na, nd)
            if win_m >= 0:
                return (1.0 if t == 0 else 0.0), rng_state

        cnt = generate_moves(b, t, moves)
        if cnt == 0:
            return 0.5, rng_state

        rng_state = xorshift64(rng_state)
        if leaf_mode == LEAF_RANDOM_ROLLOUT:
            chosen = moves[int(rng_state % np.uint64(cnt))]
        else:
            # 85% heuristic best among sampled/all moves, 15% random
            if (rng_state & np.uint64(1023)) < np.uint64(154):
                rng_state = xorshift64(rng_state)
                chosen = moves[int(rng_state % np.uint64(cnt))]
            else:
                score_moves_heuristic(b, t, kp, na, nd, moves, cnt, scores)
                best_idx = 0
                best_s = scores[0]
                for i in range(1, cnt):
                    if scores[i] > best_s:
                        best_s = scores[i]
                        best_idx = i
                chosen = moves[best_idx]

        kp, na, nd, _, _ = apply_move_inplace(b, chosen, kp, na, nd, cap_sq, cap_pc)
        t = np.int8(1 - t)

        if kp < 0:
            return 1.0, rng_state
        if EDGE_MASK[kp] == 1 or na < 2:
            return 0.0, rng_state

    return evaluate_board(b, t, kp, na, nd, eval_tier), rng_state


@njit
def minimax_tactical_2ply(board, turn, king_pos, n_att, n_def, eval_tier, w1, w2, detect_fork):
    """
    Fast selective 2-ply Alpha-Beta tactical search returning value for ATTACKER in [0, 1].
    Checks immediate wins exhaustively + explores top tactical candidates with AB cutoffs.
    """
    # Ply 0 immediate win check
    if has_immediate_win(board, turn, king_pos, n_att, n_def) >= 0:
        return 1.0 if turn == 0 else 0.0

    moves1 = np.empty(256, dtype=np.int32)
    scores1 = np.empty(256, dtype=np.float64)
    cnt1 = generate_moves(board, turn, moves1)
    if cnt1 == 0:
        return 0.5

    score_moves_heuristic(board, turn, king_pos, n_att, n_def, moves1, cnt1, scores1)
    sort_moves_desc(moves1, scores1, cnt1)

    limit1 = w1 if cnt1 > w1 else cnt1
    cap_sq1 = np.empty(4, dtype=np.int8)
    cap_pc1 = np.empty(4, dtype=np.int8)
    moves2 = np.empty(256, dtype=np.int32)
    scores2 = np.empty(256, dtype=np.float64)
    cap_sq2 = np.empty(4, dtype=np.int8)
    cap_pc2 = np.empty(4, dtype=np.int8)

    alpha = 0.0
    beta = 1.0
    opp = np.int8(1 - turn)

    if turn == 0:
        # Attacker maximizes
        best_val = 0.0
        for i in range(limit1):
            m1 = moves1[i]
            nk1, na1, nd1, nc1, mp1 = apply_move_inplace(board, m1, king_pos, n_att, n_def, cap_sq1, cap_pc1)
            if nk1 < 0:
                undo_move_inplace(board, m1, mp1, cap_sq1, cap_pc1, nc1)
                return 1.0
            if EDGE_MASK[nk1] == 1 or na1 < 2:
                val = 0.0
            elif has_immediate_win(board, opp, nk1, na1, nd1) >= 0:
                val = 0.0
            else:
                # Opponent (Defender) minimizes over top replies
                cnt2 = generate_moves(board, opp, moves2)
                if cnt2 == 0:
                    val = 0.5
                else:
                    score_moves_heuristic(board, opp, nk1, na1, nd1, moves2, cnt2, scores2)
                    sort_moves_desc(moves2, scores2, cnt2)
                    limit2 = w2 if cnt2 > w2 else cnt2
                    val = 1.0
                    for j in range(limit2):
                        m2 = moves2[j]
                        nk2, na2, nd2, nc2, mp2 = apply_move_inplace(board, m2, nk1, na1, nd1, cap_sq2, cap_pc2)
                        if nk2 >= 0 and (EDGE_MASK[nk2] == 1 or na2 < 2):
                            v2 = 0.0
                        elif has_immediate_win(board, 0, nk2, na2, nd2) >= 0:
                            v2 = 0.99
                        elif detect_fork and nk2 >= 0 and count_king_open_edges(board, nk2) >= 2:
                            v2 = 0.03
                        else:
                            v2 = evaluate_board(board, 0, nk2, na2, nd2, eval_tier)
                        undo_move_inplace(board, m2, mp2, cap_sq2, cap_pc2, nc2)
                        if v2 < val:
                            val = v2
                            if val <= alpha:
                                break
            undo_move_inplace(board, m1, mp1, cap_sq1, cap_pc1, nc1)
            if val > best_val:
                best_val = val
            if best_val > alpha:
                alpha = best_val
            if alpha >= beta:
                break
        return best_val
    else:
        # Defender minimizes attacker value
        best_val = 1.0
        for i in range(limit1):
            m1 = moves1[i]
            nk1, na1, nd1, nc1, mp1 = apply_move_inplace(board, m1, king_pos, n_att, n_def, cap_sq1, cap_pc1)
            if nk1 >= 0 and (EDGE_MASK[nk1] == 1 or na1 < 2):
                undo_move_inplace(board, m1, mp1, cap_sq1, cap_pc1, nc1)
                return 0.0
            if nk1 < 0:
                val = 1.0
            elif has_immediate_win(board, opp, nk1, na1, nd1) >= 0:
                val = 1.0
            elif detect_fork and nk1 >= 0 and count_king_open_edges(board, nk1) >= 2:
                val = 0.02
            else:
                # Opponent (Attacker) maximizes over top replies
                cnt2 = generate_moves(board, opp, moves2)
                if cnt2 == 0:
                    val = 0.5
                else:
                    score_moves_heuristic(board, opp, nk1, na1, nd1, moves2, cnt2, scores2)
                    sort_moves_desc(moves2, scores2, cnt2)
                    limit2 = w2 if cnt2 > w2 else cnt2
                    val = 0.0
                    for j in range(limit2):
                        m2 = moves2[j]
                        nk2, na2, nd2, nc2, mp2 = apply_move_inplace(board, m2, nk1, na1, nd1, cap_sq2, cap_pc2)
                        if nk2 < 0:
                            v2 = 1.0
                        elif has_immediate_win(board, 1, nk2, na2, nd2) >= 0:
                            v2 = 0.01
                        else:
                            v2 = evaluate_board(board, 1, nk2, na2, nd2, eval_tier)
                        undo_move_inplace(board, m2, mp2, cap_sq2, cap_pc2, nc2)
                        if v2 > val:
                            val = v2
                            if val >= beta:
                                break
            undo_move_inplace(board, m1, mp1, cap_sq1, cap_pc1, nc1)
            if val < best_val:
                best_val = val
            if best_val < beta:
                beta = best_val
            if alpha >= beta:
                break
        return best_val


@njit
def root_tactical_filter(board, turn, king_pos, n_att, n_def, hist, hist_len, zobrist,
                         check_2ply_win, guard_2ply_fork, avoid_root_rep, moves_out, scores_out):
    """
    Generate root legal moves, detect immediate 1-ply win, filter out moves that allow
    an immediate opponent 1-ply win (and optionally 2-ply double-escape fork for Attacker
    or unnecessary immediate repetition draws).
    Returns (forced_move_or_minus1, n_safe_moves).
    """
    raw_moves = np.empty(256, dtype=np.int32)
    cnt = generate_moves(board, turn, raw_moves)
    if cnt == 0:
        return -1, 0

    cap_sq = np.empty(4, dtype=np.int8)
    cap_pc = np.empty(4, dtype=np.int8)
    opp = np.int8(1 - turn)

    # 1. Check for immediate 1-ply win
    for i in range(cnt):
        m = raw_moves[i]
        nk, na, nd, nc, mp = apply_move_inplace(board, m, king_pos, n_att, n_def, cap_sq, cap_pc)
        won = False
        if turn == 0:
            if nk < 0:
                won = True
        else:
            if nk >= 0 and (EDGE_MASK[nk] == 1 or na < 2):
                won = True
        undo_move_inplace(board, m, mp, cap_sq, cap_pc, nc)
        if won:
            return m, 1

    # 2. Filter moves that blunder immediate opponent 1-ply win (and optionally track non-fork / non-rep subsets)
    safe_moves = np.empty(256, dtype=np.int32)
    safe_cnt = 0
    super_safe_moves = np.empty(256, dtype=np.int32)
    super_safe_cnt = 0

    for i in range(cnt):
        m = raw_moves[i]
        nk, na, nd, nc, mp = apply_move_inplace(board, m, king_pos, n_att, n_def, cap_sq, cap_pc)
        opp_win = has_immediate_win(board, opp, nk, na, nd)

        h_after = compute_hash(board, opp, zobrist)
        is_rep = hash_in_array(h_after, hist, hist_len)

        # Optional 2-ply forced win check for Defender (king gets >=2 open edges with no attacker capture)
        forced_2ply = False
        if check_2ply_win and opp_win < 0 and (not is_rep) and turn == 1 and nk >= 0:
            if count_king_open_edges(board, nk) >= 2:
                forced_2ply = True

        # Optional 2-ply fork guard for Attacker
        allows_fork = False
        if guard_2ply_fork and opp_win < 0 and turn == 0 and nk >= 0:
            allows_fork = has_defender_double_escape_threat(board, nk, na, nd)

        undo_move_inplace(board, m, mp, cap_sq, cap_pc, nc)

        if forced_2ply:
            return m, 1
        if opp_win < 0:
            safe_moves[safe_cnt] = m
            safe_cnt += 1
            if (not allows_fork) and (not (avoid_root_rep and is_rep)):
                super_safe_moves[super_safe_cnt] = m
                super_safe_cnt += 1

    if super_safe_cnt > 0:
        for i in range(super_safe_cnt):
            moves_out[i] = super_safe_moves[i]
        final_cnt = super_safe_cnt
    elif safe_cnt > 0:
        # If all non-blunder moves allow fork/rep, still try avoiding immediate repetition if possible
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

    score_moves_heuristic(board, turn, king_pos, n_att, n_def, moves_out, final_cnt, scores_out)
    sort_moves_desc(moves_out, scores_out, final_cnt)
    return -1, final_cnt


@njit
def expand_node(
    node_idx, board, turn, king_pos, n_att, n_def,
    parent_arr, move_arr, first_child_arr, num_children_arr,
    visits_arr, value_arr, prior_arr, solved_arr,
    rave_visits_arr, rave_value_arr,
    pool_next, max_nodes,
    use_prior, prior_temp, use_pw
):
    """Expand a leaf node in the flat-array MCTS tree. Returns updated pool_next."""
    moves = np.empty(256, dtype=np.int32)
    cnt = generate_moves(board, turn, moves)
    if cnt == 0:
        first_child_arr[node_idx] = -1
        num_children_arr[node_idx] = 0
        return pool_next

    if pool_next + cnt > max_nodes:
        return pool_next

    scores = np.empty(256, dtype=np.float64)
    priors = np.empty(256, dtype=np.float64)
    if use_prior or use_pw:
        score_moves_heuristic(board, turn, king_pos, n_att, n_def, moves, cnt, scores)
        if use_pw:
            sort_moves_desc(moves, scores, cnt)
        if use_prior:
            scores_to_priors(scores, cnt, prior_temp, priors)
        else:
            inv = 1.0 / cnt
            for i in range(cnt):
                priors[i] = inv
    else:
        inv = 1.0 / cnt
        for i in range(cnt):
            priors[i] = inv

    fc = pool_next
    first_child_arr[node_idx] = fc
    num_children_arr[node_idx] = cnt

    for i in range(cnt):
        cidx = fc + i
        parent_arr[cidx] = node_idx
        move_arr[cidx] = moves[i]
        first_child_arr[cidx] = -1
        num_children_arr[cidx] = -1  # -1 means unexpanded
        visits_arr[cidx] = 0
        value_arr[cidx] = 0.0
        prior_arr[cidx] = priors[i]
        solved_arr[cidx] = 0
        rave_visits_arr[cidx] = 0
        rave_value_arr[cidx] = 0.0

    return pool_next + cnt


@njit
def run_mcts_batch(
    n_iters,
    root_idx,
    root_board, root_turn, root_kp, root_na, root_nd,
    hist_hashes, hist_len, zobrist,
    parent_arr, move_arr, first_child_arr, num_children_arr,
    visits_arr, value_arr, prior_arr, solved_arr,
    rave_visits_arr, rave_value_arr,
    pool_next, max_nodes,
    sel_mode, c_explore,
    use_prior, prior_temp,
    use_pw, pw_k, pw_alpha, pw_base,
    use_rave, rave_k,
    use_solver, use_history,
    leaf_mode, eval_tier, rollout_depth,
    mm_w1, mm_w2, draw_val_root,
    rng_box
):
    """Run n_iters MCTS simulations in-place on flat arrays. Returns pool_next."""
    rng_state = rng_box[0]
    cap_sq = np.empty(4, dtype=np.int8)
    cap_pc = np.empty(4, dtype=np.int8)
    path_nodes = np.empty(256, dtype=np.int32)
    path_turns = np.empty(256, dtype=np.int8)
    path_hashes = np.empty(256, dtype=np.uint64)
    path_moves = np.empty(256, dtype=np.int32)

    root_hash = compute_hash(root_board, root_turn, zobrist) if use_history else np.uint64(0)

    for _ in range(n_iters):
        # Stop early if root is already proven won or lost under solver
        if use_solver and solved_arr[root_idx] != 0:
            break

        b = root_board.copy()
        t = root_turn
        kp = root_kp
        na = root_na
        nd = root_nd

        node = root_idx
        depth = 0
        path_nodes[0] = node
        path_turns[0] = t
        path_hashes[0] = root_hash

        terminal_res = RES_ONGOING

        # 1. SELECTION
        while True:
            n_ch = num_children_arr[node]
            if n_ch <= 0:
                break
            fc = first_child_arr[node]
            n_parent = visits_arr[node]

            # Progressive widening cap
            if use_pw:
                allowed = pw_base + int(pw_k * (float(n_parent + 1) ** pw_alpha))
                if allowed > n_ch:
                    allowed = n_ch
                if allowed < 1:
                    allowed = 1
            else:
                allowed = n_ch

            best_child = -1
            best_score = -1e18

            # Solver shortcut: pick proven win child immediately
            if use_solver:
                for i in range(allowed):
                    cidx = fc + i
                    if solved_arr[cidx] == 1:
                        best_child = cidx
                        break

            if best_child == -1:
                log_p = math.log(float(n_parent) + 1.0)
                sqrt_p = math.sqrt(float(n_parent) + 1.0)
                rave_beta = 0.0
                if use_rave:
                    rave_beta = math.sqrt(rave_k / (3.0 * float(n_parent) + rave_k))

                for i in range(allowed):
                    cidx = fc + i
                    if use_solver and solved_arr[cidx] == -1:
                        continue
                    vc = visits_arr[cidx]
                    if sel_mode == SEL_UCT:
                        if vc == 0:
                            # Slight random/prior tiebreak so unvisited children aren't strictly positional
                            rng_state = xorshift64(rng_state)
                            sc = 1e9 + float(rng_state & np.uint64(1023)) * 1e-4 + prior_arr[cidx]
                        else:
                            q = value_arr[cidx] / float(vc)
                            if use_rave and rave_visits_arr[cidx] > 0:
                                q_rave = rave_value_arr[cidx] / float(rave_visits_arr[cidx])
                                q = (1.0 - rave_beta) * q + rave_beta * q_rave
                            sc = q + c_explore * math.sqrt(log_p / float(vc))
                    else:
                        # PUCT
                        q = (value_arr[cidx] / float(vc)) if vc > 0 else 0.5
                        if use_rave and rave_visits_arr[cidx] > 0:
                            q_rave = rave_value_arr[cidx] / float(rave_visits_arr[cidx])
                            q = (1.0 - rave_beta) * q + rave_beta * q_rave
                        sc = q + c_explore * prior_arr[cidx] * (sqrt_p / (1.0 + float(vc)))

                    if sc > best_score:
                        best_score = sc
                        best_child = cidx

                if best_child == -1:
                    # If PW hid remaining unsolved children, open the first unsolved child beyond `allowed`
                    if use_pw and use_solver and allowed < n_ch:
                        for i in range(allowed, n_ch):
                            cidx = fc + i
                            if solved_arr[cidx] != -1:
                                best_child = cidx
                                break
                    if best_child == -1:
                        # All children are proven losses; pick first
                        best_child = fc

            m = move_arr[best_child]
            kp, na, nd, _, _ = apply_move_inplace(b, m, kp, na, nd, cap_sq, cap_pc)
            t = np.int8(1 - t)
            node = best_child
            if depth < 254:
                path_moves[depth] = m
                depth += 1
                path_nodes[depth] = node
                path_turns[depth] = t

            # Check terminal
            terminal_res = check_terminal_fast(b, t, kp, na)
            if terminal_res == RES_ONGOING and use_history:
                h_cur = compute_hash(b, t, zobrist)
                path_hashes[depth] = h_cur
                if hash_in_array(h_cur, hist_hashes, hist_len):
                    terminal_res = RES_DRAW
                else:
                    # Also check repetition within current search path
                    for pi in range(depth):
                        if path_hashes[pi] == h_cur:
                            terminal_res = RES_DRAW
                            break

            if terminal_res != RES_ONGOING:
                break
            if depth >= 250:
                break

        # 2. EXPANSION & EVALUATION
        proven_leaf = 0  # +1 if parent (who just moved to `node`) won, -1 if lost, 0 otherwise
        if terminal_res != RES_ONGOING:
            if terminal_res == RES_ATT_WIN:
                val_att = 1.0
                # Parent's turn was (1 - t)
                proven_leaf = 1 if (1 - t) == 0 else -1
            elif terminal_res == RES_DEF_WIN:
                val_att = 0.0
                proven_leaf = 1 if (1 - t) == 1 else -1
            else:
                # Contempt-adjusted draw value from Attacker's perspective
                val_att = draw_val_root if root_turn == 0 else (1.0 - draw_val_root)
        else:
            # Expand leaf if unexpanded, visited enough times, and pool has space
            expand_min_v = 1 if (leaf_mode == LEAF_MINIMAX_2PLY or leaf_mode == LEAF_STATIC_PLUS) else 2
            if num_children_arr[node] == -1 and (visits_arr[node] >= expand_min_v or node == root_idx):
                pool_next = expand_node(
                    node, b, t, kp, na, nd,
                    parent_arr, move_arr, first_child_arr, num_children_arr,
                    visits_arr, value_arr, prior_arr, solved_arr,
                    rave_visits_arr, rave_value_arr,
                    pool_next, max_nodes,
                    use_prior, prior_temp, use_pw
                )
            val_att, rng_state = playout_leaf(
                b, t, kp, na, nd, leaf_mode, eval_tier, rollout_depth, mm_w1, mm_w2, rng_state
            )

        # 3. BACKPROPAGATION (+ MCTS-Solver + RAVE)
        if use_solver and proven_leaf != 0:
            solved_arr[node] = np.int8(proven_leaf)

        for pi in range(depth, -1, -1):
            n_id = path_nodes[pi]
            visits_arr[n_id] += 1
            if pi > 0:
                # Player who CHOSE move into n_id is path_turns[pi - 1]
                mover = path_turns[pi - 1]
                v_mover = val_att if mover == 0 else (1.0 - val_att)
                value_arr[n_id] += v_mover

                # RAVE update for sibling moves at parent node
                if use_rave:
                    p_id = path_nodes[pi - 1]
                    p_fc = first_child_arr[p_id]
                    p_nc = num_children_arr[p_id]
                    if p_nc > 0:
                        # Update children whose move appeared later in the path for `mover`
                        for fi in range(pi - 1, depth, 2):
                            fm = path_moves[fi]
                            for ci in range(p_nc):
                                cidx = p_fc + ci
                                if move_arr[cidx] == fm:
                                    rave_visits_arr[cidx] += 1
                                    rave_value_arr[cidx] += v_mover
                                    break

            # Solver backpropagation to parent
            if use_solver and pi > 0:
                c_sol = solved_arr[n_id]
                if c_sol != 0:
                    p_id = path_nodes[pi - 1]
                    if solved_arr[p_id] == 0:
                        if c_sol == 1:
                            # Parent has a proven winning move -> p_id is a proven LOSS for grandparent
                            solved_arr[p_id] = np.int8(-1)
                        elif c_sol == -1:
                            # Check if ALL children of p_id are proven losses (-1)
                            p_fc = first_child_arr[p_id]
                            p_nc = num_children_arr[p_id]
                            if p_nc > 0:
                                all_lost = True
                                for ci in range(p_nc):
                                    if solved_arr[p_fc + ci] != -1:
                                        all_lost = False
                                        break
                                if all_lost:
                                    solved_arr[p_id] = np.int8(1)

    rng_box[0] = rng_state
    return pool_next


# =====================================================================
# Configurable Hybrid MCTS Player
# =====================================================================
class HybridMCTSPlayer:
    """
    Unified, configurable Hybrid MCTS Player implementing the A-E module framework.
    Each bot preset (M01-M10 and v2 upgrades) configures this cleanly.
    """
    _WARMED_UP = False

    def __init__(
        self,
        name="HybridMCTS",
        sel_mode=SEL_PUCT,
        c_explore=1.41,
        use_prior=True,
        prior_temp=35.0,
        use_pw=False,
        pw_k=2.2,
        pw_alpha=0.50,
        pw_base=5,
        use_rave=False,
        rave_k=250.0,
        use_solver=False,
        use_history=True,
        use_root_guard=False,
        check_2ply_win=False,
        guard_2ply_fork=False,
        avoid_root_rep=False,
        draw_contempt=0.50,
        mm_w1=10,
        mm_w2=8,
        leaf_mode=LEAF_HEURISTIC_ROLLOUT,
        eval_tier=EVAL_DIST,
        rollout_depth=16,
        use_tree_reuse=False,
        adaptive_time=False,
        time_scale=1.0,
        max_nodes=800000,
        batch_iters=128,
        seed=42,
    ):
        self.name = name
        self.sel_mode = int(sel_mode)
        self.c_explore = float(c_explore)
        self.use_prior = bool(use_prior)
        self.prior_temp = float(prior_temp)
        self.use_pw = bool(use_pw)
        self.pw_k = float(pw_k)
        self.pw_alpha = float(pw_alpha)
        self.pw_base = int(pw_base)
        self.use_rave = bool(use_rave)
        self.rave_k = float(rave_k)
        self.use_solver = bool(use_solver)
        self.use_history = bool(use_history)
        self.use_root_guard = bool(use_root_guard)
        self.check_2ply_win = bool(check_2ply_win)
        self.guard_2ply_fork = bool(guard_2ply_fork)
        self.avoid_root_rep = bool(avoid_root_rep)
        self.draw_contempt = float(draw_contempt)
        self.mm_w1 = int(mm_w1)
        self.mm_w2 = int(mm_w2)
        self.leaf_mode = int(leaf_mode)
        self.eval_tier = int(eval_tier)
        self.rollout_depth = int(rollout_depth)
        self.use_tree_reuse = bool(use_tree_reuse)
        self.adaptive_time = bool(adaptive_time)
        self.time_scale = float(time_scale)
        self.max_nodes = int(max_nodes)
        self.batch_iters = int(batch_iters)
        self.seed = int(seed)
        seed_u64 = ((self.seed * 6364136223846793005 + 1442695040888963407) & 0xFFFFFFFFFFFFFFFF) | 1
        self.rng_box = np.array([seed_u64], dtype=np.uint64)

        # Pre-allocate flat MCTS tree pool in __init__ (outside 60s game clock!)
        self._alloc_pool()

        # Per-game tracking state
        self.time_budget_safe = 57.5  # 2.5s safety margin under official 60.0s
        self.time_used = 0.0
        self.moves_played = 0
        self.my_role = None
        self.last_board_after_my_move = None
        self.last_root_idx = -1
        self.hist_hashes = np.zeros(512, dtype=np.uint64)
        self.hist_len = 0

        # Warm up Numba JIT once in __init__ so game clock never pays JIT overhead
        if not HybridMCTSPlayer._WARMED_UP:
            self._warmup_jit()
            HybridMCTSPlayer._WARMED_UP = True

    def _alloc_pool(self):
        n = self.max_nodes
        self.parent_arr = np.full(n, -1, dtype=np.int32)
        self.move_arr = np.zeros(n, dtype=np.int32)
        self.first_child_arr = np.full(n, -1, dtype=np.int32)
        self.num_children_arr = np.full(n, -1, dtype=np.int32)
        self.visits_arr = np.zeros(n, dtype=np.int32)
        self.value_arr = np.zeros(n, dtype=np.float64)
        self.prior_arr = np.zeros(n, dtype=np.float64)
        self.solved_arr = np.zeros(n, dtype=np.int8)
        self.rave_visits_arr = np.zeros(n, dtype=np.int32)
        self.rave_value_arr = np.zeros(n, dtype=np.float64)
        self.pool_next = 0

    def _reset_tree(self):
        self.parent_arr[0] = -1
        self.move_arr[0] = 0
        self.first_child_arr[0] = -1
        self.num_children_arr[0] = -1
        self.visits_arr[0] = 0
        self.value_arr[0] = 0.0
        self.prior_arr[0] = 1.0
        self.solved_arr[0] = 0
        self.rave_visits_arr[0] = 0
        self.rave_value_arr[0] = 0.0
        self.pool_next = 1
        return 0

    def _reset_game_state(self, role):
        self.time_used = 0.0
        self.moves_played = 0
        self.my_role = role
        self.last_board_after_my_move = None
        self.last_root_idx = -1
        self.hist_len = 0
        # Record official initial position (attacker's turn) to match Tablut.py line 257
        init_py = [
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
        ib, _, _, _ = board_from_py(init_py)
        self._record_hash(compute_hash(ib, np.int8(0), ZOBRIST_TABLE))

    def _record_hash(self, h):
        h_u64 = np.uint64(h)
        if self.hist_len < len(self.hist_hashes):
            if not hash_in_array(h_u64, self.hist_hashes, self.hist_len):
                self.hist_hashes[self.hist_len] = h_u64
                self.hist_len += 1

    def _warmup_jit(self):
        """Trigger Numba compilation of all core paths during __init__."""
        init_py = [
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
        b, kp, na, nd = board_from_py(init_py)
        m_out = np.empty(256, dtype=np.int32)
        s_out = np.empty(256, dtype=np.float64)
        root_tactical_filter(b, np.int8(0), kp, na, nd, self.hist_hashes, 0, ZOBRIST_TABLE, True, True, True, m_out, s_out)
        # Warm all leaf modes briefly (exact same argument types as _select_move)
        for lm in (LEAF_RANDOM_ROLLOUT, LEAF_HEURISTIC_ROLLOUT, LEAF_STATIC_TACTICAL, LEAF_MINIMAX_2PLY, LEAF_STATIC_PLUS):
            root_idx = self._reset_tree()
            self.pool_next = int(run_mcts_batch(
                4, int(root_idx), b, np.int8(0), int(kp), int(na), int(nd),
                self.hist_hashes, 0, ZOBRIST_TABLE,
                self.parent_arr, self.move_arr, self.first_child_arr, self.num_children_arr,
                self.visits_arr, self.value_arr, self.prior_arr, self.solved_arr,
                self.rave_visits_arr, self.rave_value_arr,
                int(self.pool_next), int(self.max_nodes),
                int(SEL_PUCT), 1.4, True, 35.0,
                True, 2.2, 0.5, 5,
                True, 250.0,
                True, True,
                int(lm), int(EVAL_STRATEGIC_V2), 4,
                10, 8, 0.42,
                self.rng_box
            ))
        self._reset_tree()

    def _find_child_move(self, parent_idx, move_code):
        fc = self.first_child_arr[parent_idx]
        nc = self.num_children_arr[parent_idx]
        if fc < 0 or nc <= 0:
            return -1
        for i in range(nc):
            cidx = fc + i
            if self.move_arr[cidx] == move_code:
                return cidx
        return -1

    def _infer_opponent_move(self, prev_board, cur_board, opp_turn):
        """Infer opponent's last move by diffing prev_board and cur_board."""
        src = -1
        dst = -1
        for sq in range(81):
            p_old = prev_board[sq]
            p_new = cur_board[sq]
            if p_old == p_new:
                continue
            if opp_turn == 0:
                if p_old == ATTACKER and (p_new == EMPTY or p_new == CASTLE):
                    src = sq
                elif p_new == ATTACKER and p_old == EMPTY:
                    dst = sq
            else:
                if (p_old == DEFENDER or p_old == KING) and (p_new == EMPTY or p_new == CASTLE):
                    src = sq
                elif (p_new == DEFENDER or p_new == KING) and p_old == EMPTY:
                    dst = sq
        if src >= 0 and dst >= 0:
            return (src << 7) | dst
        return -1

    def _compute_move_budget(self, board, turn, king_pos):
        """Compute base and max time budget for the current move."""
        rem = self.time_budget_safe - self.time_used
        if rem <= 0.15:
            return 0.01, 0.01

        est_left = max(12.0, (34.0 / self.time_scale) - self.moves_played * 0.60)
        if rem < 7.0:
            est_left = max(est_left, 20.0)

        base = rem / est_left
        if not self.adaptive_time:
            base = min(base, 2.4 * self.time_scale, rem * 0.16)
            return max(0.03, base), max(0.03, base)

        # Adaptive time: boost in sharp tactical situations
        mult = 1.0
        if self.moves_played < 2:
            mult = 0.78
        elif self.moves_played < 20:
            mult = 1.20

        if king_pos >= 0:
            open_e = count_king_open_edges(board, king_pos)
            kr, kc = king_pos // 9, king_pos % 9
            dist_e = min(min(kr, 8 - kr), min(kc, 8 - kc))
            if open_e >= 1 or dist_e <= 1:
                mult *= 1.35

        base = min(base * mult, rem * 0.18, 3.6 * self.time_scale)
        max_b = min(base * 1.75, rem * 0.25, 5.2 * self.time_scale)
        return max(0.03, base), max(0.04, max_b)

    def _select_move(self, py_board, turn):
        t0 = time.perf_counter()
        board, king_pos, n_att, n_def = board_from_py(py_board)

        # Auto-detect fresh game (even if Player instance was reused)
        if self.my_role != turn or (
            self.last_board_after_my_move is not None
            and (n_att + n_def > int(np.sum(self.last_board_after_my_move == ATTACKER)) + int(np.sum(self.last_board_after_my_move == DEFENDER)))
        ):
            self._reset_game_state(turn)

        # Record current board hash (matches Tablut.py past_positions)
        cur_hash = compute_hash(board, np.int8(turn), ZOBRIST_TABLE)
        self._record_hash(cur_hash)

        # Fast fallback legal move generation + optional root safety filter
        cand_moves = np.empty(256, dtype=np.int32)
        cand_scores = np.empty(256, dtype=np.float64)

        if self.use_root_guard:
            forced_m, n_cands = root_tactical_filter(
                board, np.int8(turn), king_pos, n_att, n_def,
                self.hist_hashes, self.hist_len, ZOBRIST_TABLE,
                self.check_2ply_win, self.guard_2ply_fork, self.avoid_root_rep,
                cand_moves, cand_scores
            )
            if forced_m >= 0:
                return self._finalize_move(board, turn, king_pos, n_att, n_def, int(forced_m), -1, t0)
        else:
            n_cands = generate_moves(board, np.int8(turn), cand_moves)
            if n_cands == 0:
                return [[0, 0], [0, 0]]
            # Always grab instant 1-ply win if obvious (even baseline should take a winning move if found)
            win_m = has_immediate_win(board, np.int8(turn), king_pos, n_att, n_def)
            if win_m >= 0 and self.use_solver:
                return self._finalize_move(board, turn, king_pos, n_att, n_def, int(win_m), -1, t0)
            score_moves_heuristic(board, np.int8(turn), king_pos, n_att, n_def, cand_moves, n_cands, cand_scores)
            sort_moves_desc(cand_moves, cand_scores, n_cands)

        if n_cands == 0:
            return [[0, 0], [0, 0]]
        if n_cands == 1:
            return self._finalize_move(board, turn, king_pos, n_att, n_def, int(cand_moves[0]), -1, t0)

        fallback_move = int(cand_moves[0])
        base_budget, max_budget = self._compute_move_budget(board, turn, king_pos)

        # Emergency low-time return
        if self.time_budget_safe - self.time_used < 0.20:
            return self._finalize_move(board, turn, king_pos, n_att, n_def, fallback_move, -1, t0)

        # Tree reuse or fresh root
        root_idx = -1
        if (
            self.use_tree_reuse
            and self.last_root_idx >= 0
            and self.last_board_after_my_move is not None
            and self.pool_next < int(self.max_nodes * 0.72)
        ):
            opp_m = self._infer_opponent_move(self.last_board_after_my_move, board, 1 - turn)
            if opp_m >= 0:
                reused = self._find_child_move(self.last_root_idx, opp_m)
                if reused >= 0 and self.num_children_arr[reused] != 0:
                    root_idx = reused
                    self.parent_arr[root_idx] = -1

        if root_idx < 0:
            root_idx = self._reset_tree()
            # Manually populate root children from cand_moves (so root guard filter is honored!)
            fc = self.pool_next
            self.first_child_arr[root_idx] = fc
            self.num_children_arr[root_idx] = n_cands
            priors = np.empty(n_cands, dtype=np.float64)
            if self.use_prior:
                scores_to_priors(cand_scores, n_cands, self.prior_temp, priors)
            else:
                priors[:] = 1.0 / n_cands
            for i in range(n_cands):
                cidx = fc + i
                self.parent_arr[cidx] = root_idx
                self.move_arr[cidx] = cand_moves[i]
                self.first_child_arr[cidx] = -1
                self.num_children_arr[cidx] = -1
                self.visits_arr[cidx] = 0
                self.value_arr[cidx] = 0.0
                self.prior_arr[cidx] = priors[i]
                self.solved_arr[cidx] = 0
                self.rave_visits_arr[cidx] = 0
                self.rave_value_arr[cidx] = 0.0
            self.pool_next = fc + n_cands
        elif self.use_root_guard:
            # If reusing subtree with root_guard, disable any unsafe root children
            safe_set = set(int(cand_moves[i]) for i in range(n_cands))
            fc = self.first_child_arr[root_idx]
            nc = self.num_children_arr[root_idx]
            if fc >= 0 and nc > 0:
                for i in range(nc):
                    cidx = fc + i
                    if int(self.move_arr[cidx]) not in safe_set:
                        self.solved_arr[cidx] = np.int8(-1)

        # Iterative MCTS batch loop with time control
        best_child = -1
        last_best_child = -1
        stable_checks = 0
        target_budget = base_budget
        batch = self.batch_iters

        while True:
            elapsed = time.perf_counter() - t0
            if elapsed >= target_budget:
                break
            rem_total = self.time_budget_safe - (self.time_used + elapsed)
            if rem_total <= 0.0:
                break

            rem_move = target_budget - elapsed
            cur_batch = batch
            if rem_total < 3.0 or rem_move < 0.15:
                cur_batch = min(cur_batch, 8)
            elif rem_total < 8.0 or rem_move < 0.35:
                cur_batch = min(cur_batch, 16)

            self.pool_next = int(run_mcts_batch(
                int(cur_batch), int(root_idx),
                board, np.int8(turn), int(king_pos), int(n_att), int(n_def),
                self.hist_hashes, int(self.hist_len), ZOBRIST_TABLE,
                self.parent_arr, self.move_arr, self.first_child_arr, self.num_children_arr,
                self.visits_arr, self.value_arr, self.prior_arr, self.solved_arr,
                self.rave_visits_arr, self.rave_value_arr,
                int(self.pool_next), int(self.max_nodes),
                int(self.sel_mode), float(self.c_explore),
                bool(self.use_prior), float(self.prior_temp),
                bool(self.use_pw), float(self.pw_k), float(self.pw_alpha), int(self.pw_base),
                bool(self.use_rave), float(self.rave_k),
                bool(self.use_solver), bool(self.use_history),
                int(self.leaf_mode), int(self.eval_tier), int(self.rollout_depth),
                int(self.mm_w1), int(self.mm_w2), float(self.draw_contempt),
                self.rng_box
            ))

            # Inspect root children
            fc = self.first_child_arr[root_idx]
            nc = self.num_children_arr[root_idx]
            if fc < 0 or nc <= 0:
                break

            # Solver proven win early stop
            if self.use_solver:
                proven_c = -1
                for i in range(nc):
                    if self.solved_arr[fc + i] == 1:
                        proven_c = fc + i
                        break
                if proven_c >= 0:
                    best_child = proven_c
                    break

            # Track top-1 and top-2 children by visits
            top1_c = -1
            top1_v = -1
            top2_v = -1
            total_v = 0
            for i in range(nc):
                cidx = fc + i
                if self.use_solver and self.solved_arr[cidx] == -1:
                    continue
                v = int(self.visits_arr[cidx])
                total_v += v
                if v > top1_v:
                    top2_v = top1_v
                    top1_v = v
                    top1_c = cidx
                elif v > top2_v:
                    top2_v = v

            if top1_c >= 0:
                best_child = top1_c
                if best_child == last_best_child:
                    stable_checks += 1
                else:
                    stable_checks = 0
                    last_best_child = best_child

            elapsed = time.perf_counter() - t0
            min_early_v = 320 if self.time_scale > 1.05 else 160
            min_early_frac = 0.55 if self.time_scale > 1.05 else 0.40
            dom_ratio = 3.0 if self.time_scale > 1.05 else 2.4
            if self.adaptive_time and total_v >= min_early_v:
                # Early stop if dominant and stable
                if elapsed >= base_budget * min_early_frac and stable_checks >= 5 and top2_v >= 0:
                    if top1_v > total_v * 0.72 and top1_v > top2_v * dom_ratio + 30:
                        break
                # Extend if top-2 are very close or best move just flipped
                if elapsed >= base_budget * 0.85 and target_budget < max_budget:
                    if stable_checks <= 1 or (top2_v > 0 and top1_v < top2_v * 1.25):
                        target_budget = max_budget

        # Final move choice from root
        chosen_move = fallback_move
        chosen_child = -1
        fc = self.first_child_arr[root_idx]
        nc = self.num_children_arr[root_idx]
        if fc >= 0 and nc > 0:
            # Prefer proven win
            if self.use_solver:
                for i in range(nc):
                    if self.solved_arr[fc + i] == 1:
                        chosen_child = fc + i
                        chosen_move = int(self.move_arr[chosen_child])
                        break

            if chosen_child < 0:
                # Robust child (highest visits; tie-break by win rate)
                best_v = -1
                best_q = -1.0
                for i in range(nc):
                    cidx = fc + i
                    if self.use_solver and self.solved_arr[cidx] == -1:
                        continue
                    v = int(self.visits_arr[cidx])
                    q = (self.value_arr[cidx] / v) if v > 0 else -1.0
                    if v > best_v or (v == best_v and q > best_q):
                        best_v = v
                        best_q = q
                        chosen_child = cidx
                if chosen_child >= 0 and best_v > 0:
                    chosen_move = int(self.move_arr[chosen_child])

        return self._finalize_move(board, turn, king_pos, n_att, n_def, chosen_move, chosen_child, t0)

    def _finalize_move(self, board, turn, king_pos, n_att, n_def, move_code, chosen_child, t0):
        # Update internal post-move board and history hash
        b_after = board.copy()
        cap_sq = np.empty(4, dtype=np.int8)
        cap_pc = np.empty(4, dtype=np.int8)
        apply_move_inplace(b_after, np.int32(move_code), king_pos, n_att, n_def, cap_sq, cap_pc)
        h_after = compute_hash(b_after, np.int8(1 - turn), ZOBRIST_TABLE)
        self._record_hash(h_after)

        self.last_board_after_my_move = b_after
        self.last_root_idx = chosen_child if self.use_tree_reuse else -1
        self.moves_played += 1
        self.time_used += time.perf_counter() - t0

        src = move_code >> 7
        dst = move_code & 127
        return [[src // 9, src % 9], [dst // 9, dst % 9]]

    def play_attacker(self, board):
        return self._select_move(board, 0)

    def play_defender(self, board):
        return self._select_move(board, 1)


# =====================================================================
# Official Tablut.py Entry Point (M10_v2 - M10_v2_旗舰防分叉混合)
# =====================================================================
class Player(HybridMCTSPlayer):
    """Drop-in Player class for JC4004 Tablut.py framework (M10_v2_旗舰防分叉混合)."""

    def __init__(self, seed=42):
        super().__init__(
            name='M10_v2_旗舰防分叉混合',
            seed=seed,
            sel_mode=1,
            c_explore=1.55,
            use_prior=True,
            prior_temp=30.0,
            use_pw=True,
            pw_k=2.8,
            pw_alpha=0.52,
            pw_base=7,
            use_rave=False,
            use_solver=True,
            use_history=True,
            use_root_guard=True,
            check_2ply_win=True,
            guard_2ply_fork=True,
            avoid_root_rep=True,
            draw_contempt=0.38,
            mm_w1=14,
            mm_w2=10,
            leaf_mode=3,
            eval_tier=3,
            use_tree_reuse=True,
            adaptive_time=True,
            time_scale=1.4,
            batch_iters=48,
        )
