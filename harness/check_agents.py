"""Interface check: can every agent in this repository be loaded and move?

This is the fastest way to tell a packaging problem from a strength problem. It
does *not* play a game: it loads each entry point, builds a Player, asks for one
attacking move and one defending move, and lets the official referee validate
both. A failure here means the code does not run at all.

    python harness/check_agents.py            # every entry point
    python harness/check_agents.py ours/Team36.py

Loading is one family at a time, with that family's directory first on
``sys.path``, because three of the four baselines import helper modules by bare
name. Expect roughly 15-30 s per agent: numba compiles its kernels on first use.
"""
from __future__ import annotations

import argparse
import importlib
import inspect
import os
import pathlib
import sys
import tempfile
import time
import traceback

os.environ.setdefault("NUMBA_CACHE_DIR", str(pathlib.Path(tempfile.gettempdir()) /
                                           "tablut_numba_cache"))
os.environ.setdefault("PYTHONPYCACHEPREFIX", str(pathlib.Path(tempfile.gettempdir()) /
                                                "tablut_pycache"))

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from official.Tablut import Tablut  # noqa: E402

# The referee's own opening position, one legal attacker move, used only to give
# the defender a real board to think about.
OPENING_MOVE = ((3, 0), (3, 1))

ENTRIES = [
    "ours/Team36.py",
    "stage1/TeamXX_Champion.py",
    "baselines/hk_hybrid_mcts/M04_v2.py",
    "baselines/hk_hybrid_mcts/M07_v2.py",
    "baselines/hk_hybrid_mcts/M08_v2.py",
    "baselines/hk_hybrid_mcts/M09_v2.py",
    "baselines/hk_hybrid_mcts/M10_v2.py",
    "baselines/zzx_alphabeta/TeamXX.py",
    *[f"baselines/gcx_bitboard_pvs/Team{n:02d}_v2.py"
      for n in (3, 4, 5, 6, 10)],
    *[f"baselines/gll_numba_ab/Method_{n:02d}.py" for n in range(1, 11)],
]


def load(path: pathlib.Path):
    """Import one entry point, with just enough path for it to see its helpers.

    Two shapes occur: a self-contained single file (`Team36.py`, `Method_04.py`),
    whose own directory goes on `sys.path`; and a module inside a package
    (`candidates/G.py`, which says `from candidates.learning import ...`), where
    it is the *parent* directory that must be importable, and the module must be
    loaded under its qualified name.
    """
    package = path.parent
    if (package / "__init__.py").exists():
        directory = str(package.parent)
        name = f"{package.name}.{path.stem}"
    else:
        directory = str(package)
        name = path.stem
    if directory not in sys.path:
        sys.path.insert(0, directory)
    cached = sys.modules.get(name)
    if cached is not None:
        origin = pathlib.Path(getattr(cached, "__file__", "") or "").resolve()
        if origin != path.resolve():
            raise RuntimeError(f"{name} already imported from {origin}")
        return cached
    return importlib.import_module(name)


def build(cls):
    accepted = inspect.signature(cls.__init__).parameters
    if "seed" in accepted:
        return cls(seed=13)
    return cls()


def check(relative: str) -> dict:
    path = ROOT / relative
    record = {"agent": relative, "ok": False, "note": ""}
    started = time.perf_counter()
    try:
        module = load(path)
        if not hasattr(module, "Player"):
            raise RuntimeError("no Player class")
        player = build(module.Player)

        game = Tablut()
        move = player.play_attacker([line[:] for line in game.board])
        if not game.make_move(True, move):
            raise RuntimeError(f"illegal attacker move {move}")

        game = Tablut()
        if not game.make_move(True, [list(s) for s in OPENING_MOVE]):
            raise RuntimeError("opening move rejected")
        reply = player.play_defender([line[:] for line in game.board])
        if not game.make_move(False, reply):
            raise RuntimeError(f"illegal defender move {reply}")

        record.update(ok=True, note=f"{move} / {reply}")
    except Exception as error:  # noqa: BLE001 - report, do not abort the sweep
        record["note"] = f"{type(error).__name__}: {error}"
        traceback.print_exc(limit=2)
    record["seconds"] = round(time.perf_counter() - started, 1)
    return record


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("agents", nargs="*", default=None,
                        help="paths to check; default is every entry point")
    args = parser.parse_args()
    targets = args.agents or ENTRIES

    results = []
    for relative in targets:
        print(f"--- {relative}", flush=True)
        row = check(relative)
        results.append(row)
        print(f"    {'ok' if row['ok'] else 'FAIL'}  {row['seconds']}s  {row['note']}",
              flush=True)

    passed = sum(r["ok"] for r in results)
    print(f"\n{passed}/{len(results)} agents answered with legal moves")
    for row in results:
        if not row["ok"]:
            print(f"  FAILED  {row['agent']}  {row['note']}")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
