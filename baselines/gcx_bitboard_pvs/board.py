"""State and moves for the JC4004 Tablut variant."""

SIZE = 9
SQUARES = SIZE * SIZE
THRONE = 40
EMPTY, A, D, K, X = range(5)
ATTACKER, DEFENDER = True, False
ATTACKER_WIN, DEFENDER_WIN, DRAW = -1, 1, 0
SYMBOLS = ".ADKX"
PIECES = {char: piece for piece, char in enumerate(SYMBOLS)}
DIRECTIONS = ((-1, 0), (0, -1), (1, 0), (0, 1))
EDGE = frozenset(
    r * SIZE + c
    for r in range(SIZE)
    for c in range(SIZE)
    if r in (0, SIZE - 1) or c in (0, SIZE - 1)
)
INITIAL_BOARD = [
    list("...AAA..."),
    list("....A...."),
    list("....D...."),
    list("A...D...A"),
    list("AADDKDDAA"),
    list("A...D...A"),
    list("....D...."),
    list("....A...."),
    list("...AAA..."),
]


def _ray(square, dr, dc):
    r, c = divmod(square, SIZE)
    r += dr
    c += dc
    while 0 <= r < SIZE and 0 <= c < SIZE:
        yield r * SIZE + c
        r += dr
        c += dc


RAYS = tuple(
    tuple(tuple(_ray(sq, dr, dc)) for dr, dc in DIRECTIONS)
    for sq in range(SQUARES)
)
ADJACENT = tuple(tuple(ray[0] for ray in rays if ray) for rays in RAYS)
CAPTURE_PAIRS = tuple(
    tuple((ray[0], ray[1]) for ray in rays if len(ray) >= 2)
    for rays in RAYS
)
SPECIAL_KING_SQUARES = frozenset((THRONE, *ADJACENT[THRONE]))


class State:
    """A mutable search position. Call push only with a legal move from moves()."""

    __slots__ = (
        "cells", "fast_state", "fast_rules", "_king", "_na", "_nd",
        "_amask", "_dmask",
    )

    def __init__(self, cells, fast_state=False, fast_rules=False):
        self.cells = cells
        self.fast_state = bool(fast_state)
        self.fast_rules = bool(fast_rules)
        self._king = -1
        self._na = self._nd = self._amask = self._dmask = 0
        if self.fast_state:
            for square, piece in enumerate(cells):
                if piece == K:
                    self._king = square
                elif piece == A:
                    self._na += 1
                    self._amask |= 1 << square
                elif piece == D:
                    self._nd += 1
                    self._dmask |= 1 << square

    @classmethod
    def from_board(cls, board, fast_state=False, fast_rules=False):
        if len(board) != SIZE or any(len(row) != SIZE for row in board):
            raise ValueError("Expected a 9 by 9 board")
        return cls([PIECES[symbol] for row in board for symbol in row],
                   fast_state, fast_rules)

    def to_board(self):
        cells = self.cells
        return [
            [SYMBOLS[cells[s]] for s in range(p, p + SIZE)]
            for p in range(0, SQUARES, SIZE)
        ]

    def key(self, attack):
        """Exact key for the position and next side, excluding prior history."""
        return bytes(self.cells), bool(attack)

    def king_and_counts(self):
        if self.fast_state:
            return self._king, self._na, self._nd
        cells = self.cells
        try:
            king = cells.index(K)
        except ValueError:
            king = -1
        return king, cells.count(A), cells.count(D)

    def _piece_squares(self, attack):
        if self.fast_state:
            if attack:
                mask = self._amask
            else:
                mask = self._dmask | (1 << self._king if self._king >= 0 else 0)
            while mask:
                bit = mask & -mask
                yield bit.bit_length() - 1
                mask ^= bit
        else:
            cells = self.cells
            if attack:
                for square, piece in enumerate(cells):
                    if piece == A:
                        yield square
            else:
                for square, piece in enumerate(cells):
                    if piece == D or piece == K:
                        yield square

    def _move_iter(self, attack):
        cells = self.cells
        if self.fast_rules:
            for square in self._piece_squares(attack):
                for ray in RAYS[square]:
                    for target in ray:
                        piece = cells[target]
                        if piece == EMPTY:
                            yield square, target
                        elif piece != X:
                            break
        else:
            for square in self._piece_squares(attack):
                for dr, dc in DIRECTIONS:
                    for target in _ray(square, dr, dc):
                        piece = cells[target]
                        if piece == EMPTY:
                            yield square, target
                        elif piece != X:
                            break

    def moves(self, attack):
        return list(self._move_iter(attack))

    def has_moves(self, attack):
        return next(self._move_iter(attack), None) is not None

    def _captures(self, piece, destination):
        """Find all captures before removing anything from the position."""
        cells = self.cells
        captured = []
        if piece == A:
            for target, support in CAPTURE_PAIRS[destination]:
                victim = cells[target]
                flank = cells[support]
                if victim == D:
                    if flank == A or flank == X:
                        captured.append((target, D))
                    elif flank == K and support == THRONE and sum(
                        cells[s] == A for s in ADJACENT[THRONE]
                    ) == 3:
                        captured.append((target, D))
                elif victim == K:
                    if target in SPECIAL_KING_SQUARES:
                        if all(cells[s] in (A, X) for s in ADJACENT[target]):
                            captured.append((target, K))
                    elif flank == A:
                        captured.append((target, K))
        else:
            for target, support in CAPTURE_PAIRS[destination]:
                if cells[target] == A and cells[support] in (D, K, X):
                    captured.append((target, A))
        return captured

    def push(self, move):
        """Apply a legal move and return its undo token."""
        start, end = move
        old_cells = None
        if not self.fast_rules:
            old_cells = self.cells
            self.cells = old_cells.copy()
        cells = self.cells
        piece = cells[start]
        meta = (self._king, self._na, self._nd, self._amask, self._dmask)
        cells[start] = X if start == THRONE else EMPTY
        cells[end] = piece
        captured = self._captures(piece, end)
        for square, _ in captured:
            cells[square] = EMPTY
        if self.fast_state:
            if piece == K:
                self._king = end
            else:
                moved_bits = (1 << start) | (1 << end)
                if piece == A:
                    self._amask ^= moved_bits
                else:
                    self._dmask ^= moved_bits
            for square, victim in captured:
                if victim == K:
                    self._king = -1
                elif victim == A:
                    self._na -= 1
                    self._amask ^= 1 << square
                else:
                    self._nd -= 1
                    self._dmask ^= 1 << square
        return old_cells, (start, end, piece, captured), meta

    def pop(self, token):
        old_cells, (start, end, piece, captured), meta = token
        if old_cells is not None:
            self.cells = old_cells
        else:
            cells = self.cells
            cells[start] = piece
            cells[end] = EMPTY
            for square, victim in captured:
                cells[square] = victim
        if self.fast_state:
            self._king, self._na, self._nd, self._amask, self._dmask = meta

    def terminal(self, attack_to_move, seen=None):
        """Match the course referee's terminal checks and their order."""
        king, attackers, _ = self.king_and_counts()
        if king in EDGE:
            return DEFENDER_WIN
        if king == -1:
            return ATTACKER_WIN
        if attackers < 2:
            return DEFENDER_WIN
        if not self.has_moves(attack_to_move):
            return DRAW
        if seen is not None and self.key(attack_to_move) in seen:
            return DRAW
        return None
