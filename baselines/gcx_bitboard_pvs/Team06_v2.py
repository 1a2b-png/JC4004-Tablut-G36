"""Tablut combination 06-v2."""
from finalists import make_player


class Player:
    def __init__(self):
        self._bot = make_player("06", "finals")

    def play_attacker(self, board):
        return self._bot.play_attacker(board)

    def play_defender(self, board):
        return self._bot.play_defender(board)
