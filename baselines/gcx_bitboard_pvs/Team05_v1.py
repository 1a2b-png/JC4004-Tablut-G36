"""Tablut combination 05-v1."""
from player import Bot, COMBINATIONS


class Player(Bot):
    def __init__(self):
        super().__init__(COMBINATIONS["05"])
