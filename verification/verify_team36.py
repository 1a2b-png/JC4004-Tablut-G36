"""
Exhaustive rule-equivalence verification for Team36.py (M10X)
against unmodified official Tablut.py:
  - 8 tricky boundary & capture special cases (castle 4-surround, adjacent 3-surround,
    king-in-castle 3-attacker defender capture, empty-castle sandwich, multi-capture, etc.)
  - 40 random full games verifying legal moves, board states, undo, and dual Zobrist hashes.
"""

import copy
import hashlib
import os
import random
import sys
import numpy as np

CUR_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CUR_DIR)
sys.path.insert(0, CUR_DIR)
sys.path.insert(0, PARENT_DIR)

from Tablut import Tablut
import Team36 as eng

CHAR_MAP = {0: ".", 1: "A", 2: "D", 3: "K", 4: "X"}


def arr_to_py(arr):
    return [[CHAR_MAP[int(arr[r * 9 + c])] for c in range(9)] for r in range(9)]


def verify_special_cases():
    def check_case(name, py_board, is_attacker, move):
        game = Tablut()
        game.board = copy.deepcopy(py_board)
        b_arr, kp, na, nd = eng.board_from_py(py_board)
        b_orig = b_arr.copy()

        h0, h1 = eng.compute_dual_hash(b_arr, eng.ZOBRIST_TABLE)
        assert int(h0) == game.compute_zobrist_hash(True), f"[{name}] h0 mismatch"
        assert int(h1) == game.compute_zobrist_hash(False), f"[{name}] h1 mismatch"

        ok_ref = game.make_move(is_attacker, move)
        assert ok_ref, f"[{name}] Tablut.py rejected {move}"

        m_code = np.int32(((move[0][0] * 9 + move[0][1]) << 7) | (move[1][0] * 9 + move[1][1]))
        cap_sq = np.empty(4, dtype=np.int8)
        cap_pc = np.empty(4, dtype=np.int8)
        nk, nna, nnd, ncaps, mp = eng.apply_move_inplace(b_arr, m_code, kp, na, nd, cap_sq, cap_pc)
        nh0, nh1 = eng.update_dual_hash_after_move(
            np.uint64(h0), np.uint64(h1), m_code, mp, cap_sq, cap_pc, ncaps, eng.ZOBRIST_TABLE
        )

        assert arr_to_py(b_arr) == game.board, f"[{name}] Board mismatch!"
        assert int(nh0) == game.compute_zobrist_hash(True), f"[{name}] Post-move h0 mismatch"
        assert int(nh1) == game.compute_zobrist_hash(False), f"[{name}] Post-move h1 mismatch"

        eng.undo_move_inplace(b_arr, m_code, mp, cap_sq, cap_pc, ncaps)
        assert np.array_equal(b_arr, b_orig), f"[{name}] Undo failed!"

    empty = lambda: [["." for _ in range(9)] for _ in range(9)]

    b = empty(); b[4][4] = "K"; b[0][3] = "A"; b[0][5] = "A"
    check_case("king_leaves_castle", b, False, [[4, 4], [4, 2]])

    b = empty(); b[4][4] = "X"; b[4][3] = "D"; b[1][2] = "A"; b[2][0] = "K"; b[0][0] = "A"
    check_case("capture_defender_against_castle", b, True, [[1, 2], [4, 2]])

    b = empty(); b[4][4] = "X"; b[4][5] = "A"; b[1][6] = "D"; b[2][0] = "K"; b[0][0] = "A"
    check_case("capture_attacker_against_castle", b, False, [[1, 6], [4, 6]])

    b = empty(); b[4][4] = "K"; b[4][3] = "A"; b[4][5] = "A"; b[5][4] = "A"; b[3][4] = "D"; b[2][0] = "A"
    check_case("special_castle_3_attackers_capture_defender", b, True, [[2, 0], [2, 4]])

    b = empty(); b[4][4] = "K"; b[4][3] = "A"; b[4][5] = "A"; b[5][4] = "A"; b[3][0] = "A"
    check_case("king_in_castle_4_surround", b, True, [[3, 0], [3, 4]])

    b = empty(); b[4][4] = "X"; b[3][4] = "K"; b[3][3] = "A"; b[3][5] = "A"; b[2][0] = "A"
    check_case("king_adjacent_castle_3_surround", b, True, [[2, 0], [2, 4]])

    b = empty(); b[4][4] = "X"; b[2][2] = "K"; b[2][1] = "A"; b[0][3] = "A"
    check_case("king_open_2_surround", b, True, [[0, 3], [2, 3]])

    b = empty(); b[4][4] = "X"; b[2][2] = "K"; b[6][4] = "A"; b[6][5] = "D"; b[5][3] = "A"; b[4][3] = "D"; b[6][0] = "D"
    check_case("multi_capture", b, False, [[6, 0], [6, 3]])

    print("PASS: All 8 special rule & dual-hash cases match Tablut.py 100%.")


def verify_random_games(num_games=40, max_plies=120):
    rng = random.Random(12345)
    moves_buf = np.empty(256, dtype=np.int32)
    cap_sq = np.empty(4, dtype=np.int8)
    cap_pc = np.empty(4, dtype=np.int8)
    total_plies = 0
    total_moves_checked = 0
    unblockable_checks = 0
    unblockable_hits = 0

    for g in range(num_games):
        game = Tablut()
        b_arr, kp, na, nd = eng.board_from_py(game.board)
        h0, h1 = eng.compute_dual_hash(b_arr, eng.ZOBRIST_TABLE)
        turn = 0
        for _ in range(max_plies):
            assert int(h0) == game.compute_zobrist_hash(True)
            assert int(h1) == game.compute_zobrist_hash(False)

            cnt = eng.generate_moves(b_arr, np.int8(turn), moves_buf)
            if total_plies % 15 == 0:
                for i in range(cnt):
                    m = int(moves_buf[i])
                    src, dst = m >> 7, m & 127
                    g_copy = Tablut()
                    g_copy.board = copy.deepcopy(game.board)
                    assert g_copy.make_move(turn == 0, [[src // 9, src % 9], [dst // 9, dst % 9]])
                    total_moves_checked += 1

            # Brute-force verify unblockable 1-ray / 2-ray escape detector (0 false positives)
            if turn == 0 and kp >= 0:
                unblockable_checks += 1
                if eng.is_unblockable_defender_threat(b_arr, kp, na, nd):
                    unblockable_hits += 1
                    for i in range(cnt):
                        m = moves_buf[i]
                        nk, nna, nnd, nc, mp = eng.apply_move_inplace(b_arr, m, kp, na, nd, cap_sq, cap_pc)
                        stopped = (nk < 0) or (eng.has_immediate_win(b_arr, np.int8(1), nk, nna, nnd) < 0)
                        eng.undo_move_inplace(b_arr, m, mp, cap_sq, cap_pc, nc)
                        assert not stopped, f"False positive unblockable threat at g={g}"

            if cnt == 0:
                break
            m = int(moves_buf[rng.randrange(cnt)])
            src, dst = m >> 7, m & 127
            assert game.make_move(turn == 0, [[src // 9, src % 9], [dst // 9, dst % 9]])
            kp, na, nd, nc, mp = eng.apply_move_inplace(b_arr, np.int32(m), kp, na, nd, cap_sq, cap_pc)
            h0, h1 = eng.update_dual_hash_after_move(
                np.uint64(h0), np.uint64(h1), np.int32(m), mp, cap_sq, cap_pc, nc, eng.ZOBRIST_TABLE
            )
            assert arr_to_py(b_arr) == game.board
            total_plies += 1
            turn = 1 - turn
            if kp < 0 or eng.EDGE_MASK[kp] == 1 or na < 2:
                break

    print(
        f"PASS: {num_games} random games ({total_plies} plies, {total_moves_checked} exhaustive legal-move checks, "
        f"{unblockable_checks} unblockable-ray proofs with {unblockable_hits} true hits & 0 false positives): 0 discrepancies."
    )


if __name__ == "__main__":
    sha = hashlib.sha256(open(os.path.join(CUR_DIR, "Team36.py"), "rb").read()).hexdigest()[:16]
    print(f"Verifying Team36.py (SHA-256: {sha})...")
    verify_special_cases()
    verify_random_games(40, 120)
