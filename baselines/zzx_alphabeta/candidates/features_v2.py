"""Explicit V2 feature schema. Never reinterprets a legacy checkpoint."""
import numpy as np

from candidates.common import features
from TeamXX import apply_move

SCHEMA = "tablut-features-v2-symmetric-quadrants"
STATE_DIM, ACTION_DIM = 17, 39


def board_features(board):
    result = features(board)
    king = board.find(bytes((3,)))
    if king < 0:
        return result
    kr, kc = divmod(king, 9)
    occupied = set()
    for square, piece in enumerate(board):
        if piece != 1:
            continue
        dr, dc = square//9-kr, square%9-kc
        rows = (-1, 1) if dr == 0 else (1 if dr > 0 else -1,)
        cols = (-1, 1) if dc == 0 else (1 if dc > 0 else -1,)
        occupied.update((r, c) for r in rows for c in cols)
    result[11] = len(occupied)/4
    return result


def state_vector(board, attacker):
    return np.asarray(board_features(board)+[1. if attacker else -1.])


def action_vectors(board, attacker, moves):
    base = board_features(board)+[1. if attacker else -1.]
    rows = []
    for source, target in moves:
        sr, sc = divmod(source, 9)
        tr, tc = divmod(target, 9)
        rows.append(base+[sr/8, sc/8, tr/8, tc/8, float(board[source] == 1),
                          float(board[source] == 3)]
                    + board_features(apply_move(board, (source, target))))
    return np.asarray(rows).reshape(-1, ACTION_DIM)


def require_schema(metadata):
    if metadata.get("feature_schema") != SCHEMA:
        raise ValueError("V2 Player requires a V2 checkpoint; legacy model rejected")
