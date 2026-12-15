"""Play one Tablut game between two agents under the unchanged official referee.

Every agent in this repository is a ``Player`` class living in a single module.
Three of the four baseline families also import helper modules by bare name
(``from evaluate import evaluate``), so the module has to be loaded with its own
directory first on ``sys.path``. This script does exactly that, and refuses to
run if two families would shadow each other.

    # flagship vs the strongest baseline of another family
    python harness/run_match.py \
        --attacker ours/Team36.py \
        --defender baselines/hk_hybrid_mcts/M10_v2.py

    # same pair, swapped colours, logged to JSON
    python harness/run_match.py --attacker baselines/zzx_alphabeta/TeamXX.py \
        --defender ours/Team36.py --seed 7 --record /tmp/game.json

Note: the official referee gives each side 60 s for the *whole* game, not per
move. ``--time-budget`` only exists to shorten smoke tests; leave it alone for
any number you intend to publish.
"""
from __future__ import annotations

import argparse
import importlib
import inspect
import json
import os
import pathlib
import sys
import tempfile
import time

# numba writes its JIT cache next to the source by default, which fails on a
# read-only checkout and pollutes the working tree. Redirect it before anything
# imports numba.
os.environ.setdefault("NUMBA_CACHE_DIR", str(pathlib.Path(tempfile.gettempdir()) /
                                           "tablut_numba_cache"))
os.environ.setdefault("PYTHONPYCACHEPREFIX", str(pathlib.Path(tempfile.gettempdir()) /
                                                "tablut_pycache"))

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from official.Tablut import Tablut  # noqa: E402  (path set above)


def resolve(spec: str) -> pathlib.Path:
    """Accept a path, or a dotted module path rooted at the repository."""
    path = pathlib.Path(spec)
    if path.suffix == ".py" and path.is_file():
        return path.resolve()
    dotted = pathlib.Path(*spec.split(".")).with_suffix(".py")
    if (ROOT / dotted).is_file():
        return (ROOT / dotted).resolve()
    raise SystemExit(f"cannot find agent {spec!r}: give a path to its .py file")


def load_player(spec: str):
    """Import ``Player`` from the given file with its own directory on top."""
    path = resolve(spec)
    directory = str(path.parent)
    for entry in sys.path:
        if entry == directory:
            break
    else:
        sys.path.insert(0, directory)

    name = path.stem
    module = sys.modules.get(name)
    if module is not None:
        origin = pathlib.Path(getattr(module, "__file__", "") or "").resolve()
        if origin != path:
            raise SystemExit(
                f"module {name!r} is already loaded from {origin}, not from {path}. "
                f"Two agents in this run share a file name; rename one of them.")
    else:
        module = importlib.import_module(name)

    if not hasattr(module, "Player"):
        raise SystemExit(f"{path} does not define a Player class")
    return module.Player


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--attacker", required=True,
                        help="file that plays the attacking (dark) side")
    parser.add_argument("--defender", required=True,
                        help="file that plays the defending side")
    parser.add_argument("--time-budget", type=float, default=None,
                        help="override the official 60 s per side (smoke tests only)")
    parser.add_argument("--seed", type=int, default=None,
                        help="seed passed to Player(seed=...) when it accepts one")
    parser.add_argument("--record", type=pathlib.Path, default=None,
                        help="write the result as JSON to this path")
    args = parser.parse_args()

    if args.time_budget is not None:
        # Tablut.play() reads the module-level constant, not an attribute.
        sys.modules["official.Tablut"].TIME_BUDGET = args.time_budget

    started = time.perf_counter()
    attacker_cls = load_player(args.attacker)
    defender_cls = load_player(args.defender)

    def build(cls):
        """Pass only the keywords the agent actually accepts.

        ``time_budget`` has to follow ``--time-budget`` too: a shortened smoke
        test that still lets an agent think for its fixed internal budget
        (57.2-58.8 s in this repository) would lose on the clock, which says
        nothing about the agent.
        """
        accepted = inspect.signature(cls.__init__).parameters
        keyword = any(p.kind is inspect.Parameter.VAR_KEYWORD
                      for p in accepted.values())

        def takes(name):
            return keyword or name in accepted

        kwargs = {}
        if args.seed is not None and takes("seed"):
            kwargs["seed"] = args.seed
        if args.time_budget is not None and takes("time_budget"):
            kwargs["time_budget"] = max(0.5, args.time_budget - 2.0)
        return cls(**kwargs)

    attacker, defender = build(attacker_cls), build(defender_cls)

    game = Tablut()
    game.play(attacker, defender)

    elapsed = time.perf_counter() - started
    winner = getattr(game, "winner", None)
    side = {"A": "attacker", "D": "defender", None: "unfinished"}[winner]

    print(f"attacker: {args.attacker}")
    print(f"defender: {args.defender}")
    print(f"winner:   {winner}  ({side})")
    print(f"moves:    {len(getattr(game, 'past_positions', []))}")
    print(f"wall:     {elapsed:.1f} s")

    if args.record:
        args.record.parent.mkdir(parents=True, exist_ok=True)
        args.record.write_text(json.dumps({
            "attacker": args.attacker,
            "defender": args.defender,
            "winner_side": winner,
            "winner": side,
            "plies": len(getattr(game, "past_positions", [])),
            "wall_seconds": round(elapsed, 2),
            "seed": args.seed,
            "time_budget": args.time_budget,
            "final_board": getattr(game, "board", None),
        }, indent=2), encoding="utf-8")
        print(f"recorded: {args.record}")

    return 0 if winner in ("A", "D") else 1


if __name__ == "__main__":
    raise SystemExit(main())
