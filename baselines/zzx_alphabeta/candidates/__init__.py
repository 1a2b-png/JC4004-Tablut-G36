"""Ten JC4004 candidates. This package never starts tournaments on import."""

IDS = tuple("ABCDEFGHIJ")
NAMES = {
    "A": "Balanced alpha-beta",
    "B": "Threat-extended alpha-beta",
    "C": "Spatial-control alpha-beta",
    "D": "PVS with verified late-move reduction",
    "E": "Heuristic-guided MCTS",
    "F": "MCTS with tactical minimax leaves",
    "G": "Evolution-tuned evaluation with alpha-beta",
    "H": "TD(lambda) value network with alpha-beta",
    "I": "Double DQN with legal state-action features",
    "J": "Small policy-value PUCT self-play agent",
}


def player_class(candidate):
    from importlib import import_module
    name = candidate.upper()
    if name not in IDS:
        raise ValueError(f"Unknown candidate {candidate!r}; expected A-J")
    return import_module(f"candidates.{name}").Player
