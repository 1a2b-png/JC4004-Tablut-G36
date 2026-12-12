# zzx_alphabeta — the α–β family and ten presets

## Structure

```
TeamXX.py            engine (16,789 B, 402 lines, self-contained)
candidates/
  A.py … J.py        ten presets, 1–3 lines each: alias a Player subclass as Player
  common.py          shared move generation and transposition table
  search.py          α–β / PVS main search
  mcts.py            two MCTS variants (used by E, F, J)
  learning.py        inference entry point for the learned presets (G, H, I, J)
  feature_schema.py  feature definitions
  features_v2.py     V2 features (with rotation/mirror alignment)
  models/            weights for G/H/I/J (84 KB; without them those four fail)
```

`TeamXX.py` is a complete agent on its own (`class Player` at line 168, `time_budget`
defaulting to 58.0 s); `candidates/*.py` only swap parameters or the search backend.

## The ten presets

| Candidate | Approach | Entry point |
|---|---|---|
| A | balanced α–β (the engine default) | `from TeamXX import Player` |
| B | tactical reinforcement | `candidates/B.py` |
| C | spatial control | `candidates/C.py` |
| D | selective search (PVS) | `candidates/D.py` |
| E | MCTS variant one | `candidates/E.py` |
| F | MCTS variant two | `candidates/F.py` |
| G | evolutionary parameter tuning + α–β | `candidates/G.py` → `learning.EvolvedPlayer` |
| H | value network | `candidates/H.py` + `models/H_value.npz` |
| I | Q network | `candidates/I.py` + `models/I_q.npz` |
| J | policy + value networks | `candidates/J.py` + `models/J_policy.npz`, `J_value.npz` |

**The whole package has to go in together.** The modules refer to each other by
absolute `import candidates.*`, and G/H/I/J need the weights under `candidates/models/`.
Copying only the `.py` files makes those four fail on import.

## Running

The entry points sit inside a `candidates` package, so `baselines/zzx_alphabeta` has to
be on `sys.path`:

```bash
python harness/run_match.py --attacker baselines/zzx_alphabeta/TeamXX.py \
                            --defender ours/Team36.py
```

A single preset is a module inside `candidates/`, not a file path, so call the referee
directly:

```bash
cd baselines/zzx_alphabeta
python -c "
import sys; sys.path.insert(0, '../..')
from official.Tablut import Tablut
from candidates.G import Player
Tablut().play(Player(), Player())"
```

Swap `from candidates.A import Player` for another preset. The 380-game league imported
them in bulk as `candidates.<letter>` through `arena20.py`; that driver is not part of
this repository (see `docs/REPRO.md` §3).

## Known limitations (the family's own audit notes)

- The older "quadrant" features were inconsistent under rotation and mirroring, and the
  older position generator could accept duplicate terminal positions. The shipped
  models did not switch features silently.
- G and J were later retrained on official opening positions plus two-ply distillation;
  the models they replaced are backed up. H and I are unchanged.
- Passing a limited set of rule tests does not prove the training data is sound, and it
  does not demonstrate playing strength.
