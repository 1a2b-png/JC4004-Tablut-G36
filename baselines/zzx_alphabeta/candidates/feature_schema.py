"""One place that decides which feature set a model was trained and run with.

Two schemas exist and must never be mixed:

* ``LEGACY_SCHEMA``    - the 16 features shipped with round 1. Feature 11
  ("surrounding quadrants") assigns an on-axis piece to one side only, so it
  changes value under rotation and mirroring. Kept because the round-1 models
  and results were produced with it.
* ``SYMMETRIC_SCHEMA`` - identical except feature 11 counts both sides for a
  piece that shares the king's row or column, which makes it invariant under
  the eight symmetries of the board.

A checkpoint records its schema in ``metadata["feature_schema"]``. Loading a
checkpoint with the wrong backend is silently wrong numerically, so every
consumer goes through :func:`schema_of` instead of importing ``features``.
"""
from __future__ import annotations

import numpy as np

from candidates.common import apply_move
from candidates.common import features as legacy_board_features
from candidates.features_v2 import SCHEMA as SYMMETRIC_SCHEMA
from candidates.features_v2 import board_features as symmetric_board_features

LEGACY_SCHEMA = "tablut-features-v1-legacy-quadrants"
DEFAULT_SCHEMA = LEGACY_SCHEMA

STATE_DIM = 17
ACTION_DIM = 39

_BACKENDS = {
    LEGACY_SCHEMA: legacy_board_features,
    SYMMETRIC_SCHEMA: symmetric_board_features,
}


def supported():
    """Schemas accepted by this build, in a stable order."""
    return (LEGACY_SCHEMA, SYMMETRIC_SCHEMA)


def coerce(schema):
    """Validate a schema name, treating None as the legacy default."""
    if schema is None:
        return DEFAULT_SCHEMA
    if schema not in _BACKENDS:
        raise ValueError(f"unknown feature schema {schema!r}; "
                         f"expected one of {supported()}")
    return schema


def schema_of(metadata, default=None):
    """Read the schema declared by a checkpoint.

    Old checkpoints predate the field; ``default`` says what to assume for
    them, and callers pass ``LEGACY_SCHEMA`` for the shipped round-1 models.
    """
    declared = (metadata or {}).get("feature_schema")
    if declared is None:
        return coerce(default)
    return coerce(declared)


def board_features(board, schema=None):
    """16-value feature vector for ``board`` under ``schema``."""
    return list(_BACKENDS[coerce(schema)](board))


def state_vector(board, attacker, schema=None):
    """Value-network input: features plus the side to move."""
    return np.asarray(board_features(board, schema) + [1. if attacker else -1.])


def action_vectors(board, attacker, moves, schema=None):
    """Action-network input: shared board features plus move and resulting board."""
    backend = _BACKENDS[coerce(schema)]
    base = backend(board) + [1. if attacker else -1.]
    rows = []
    for source, target in moves:
        sr, sc = divmod(source, 9)
        tr, tc = divmod(target, 9)
        rows.append(base + [sr / 8, sc / 8, tr / 8, tc / 8,
                            float(board[source] == 1), float(board[source] == 3)]
                    + backend(apply_move(board, (source, target))))
    return np.asarray(rows, dtype=np.float64).reshape(-1, ACTION_DIM)


def require(metadata, schema):
    """Raise unless the checkpoint was trained with exactly ``schema``."""
    declared = schema_of(metadata)
    if declared != coerce(schema):
        raise ValueError(
            f"checkpoint feature schema {declared!r} does not match {schema!r}; "
            "retrain instead of reinterpreting weights")


def is_symmetric(board):
    """True when feature 11 of ``board`` is stable under all eight symmetries."""
    reference = board_features(board, SYMMETRIC_SCHEMA)[11]
    grid = np.frombuffer(board, dtype=np.uint8).reshape(9, 9)
    for k in range(4):
        for flip in (False, True):
            view = np.rot90(grid, k)
            if flip:
                view = np.fliplr(view)
            if abs(board_features(view.tobytes(), SYMMETRIC_SCHEMA)[11] - reference) > 1e-12:
                return False
    return True
