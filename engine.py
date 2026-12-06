"""Four in a row: the rules, Emkay's play and the game by voice. Plain
Python, no OVOS.

The board is 7 columns of 6, kept as a string of 42 characters, column by
column from the bottom: "x" is yours, "o" Emkay's, "." empty. Columns are
numbered 1 to 7 from the left, as they are said."""
import random
import time

COLS, ROWS = 7, 6
YOU, EMKAY = "x", "o"
LEVELS = {"easy": (2, 0.5), "normal": (6, 1.5), "hard": (10, 3.0)}
WIN = 1000000
ORDER = [3, 2, 4, 1, 5, 0, 6]


def cell(c, r):
    return c * ROWS + r


def _lines():
    out = []
    for c in range(COLS):
        for r in range(ROWS):
            for dc, dr in ((1, 0), (0, 1), (1, 1), (1, -1)):
                pts = [(c + k * dc, r + k * dr) for k in range(4)]
                if all(0 <= x < COLS and 0 <= y < ROWS for x, y in pts):
                    out.append(tuple(cell(x, y) for x, y in pts))
    return out


LINES = _lines()
LINES_AT = [[ln for ln in LINES if i in ln] for i in range(COLS * ROWS)]


def other(side):
    return EMKAY if side == YOU else YOU


def height(board, c):
    col = board[c * ROWS:(c + 1) * ROWS]
    return col.find(".") if "." in col else ROWS


def free(board):
    return [c for c in ORDER if height(board, c) < ROWS]


def drop(board, c, side):
    """The board after a disc in column c (0-6), and the cell it lands in."""
    i = cell(c, height(board, c))
    return board[:i] + side + board[i + 1:], i


def win_at(board, i):
    """The four in a row through cell i, or None."""
    side = board[i]
    for ln in LINES_AT[i]:
        if all(board[j] == side for j in ln):
            return list(ln)
    return None


def evaluate(board, side):
    opp = other(side)
    score = 0
    for c in range(COLS):  # the middle is worth most
        col = board[c * ROWS:(c + 1) * ROWS]
        weight = (3, 4, 5, 7, 5, 4, 3)[c]
        score += weight * (col.count(side) - col.count(opp))
    for ln in LINES:
        mine = sum(1 for j in ln if board[j] == side)
        theirs = sum(1 for j in ln if board[j] == opp)
        if mine and theirs:
            continue
        if mine == 3:
            score += 50
        elif mine == 2:
            score += 8
        elif theirs == 3:
            score -= 60
        elif theirs == 2:
            score -= 8
    return score


class _Timeout(Exception):
    pass


class Searcher:
    def __init__(self, deadline):
        self.deadline = deadline
        self.nodes = 0

    def search(self, board, side, depth, alpha, beta, ply):
        self.nodes += 1
        if self.nodes % 512 == 0 and time.time() > self.deadline:
            raise _Timeout()
        moves = free(board)
        if not moves:
            return 0
        # a win now is taken at once
        for c in moves:
            nb, i = drop(board, c, side)
            if win_at(nb, i):
                return WIN - ply
        if depth == 0:
            return evaluate(board, side)
        for c in moves:
            nb, _ = drop(board, c, side)
            score = -self.search(nb, other(side), depth - 1, -beta, -alpha, ply + 1)
            if score >= beta:
                return beta
            alpha = max(alpha, score)
        return alpha


def choose(board, side=EMKAY, level="normal", seed=0, budget=None):
    """The column (0-6) Emkay drops in."""
    rng = random.Random(seed)
    moves = free(board)
    depth, seconds = LEVELS.get(level, LEVELS["normal"])
    searcher = Searcher(time.time() + (budget or seconds))
    for c in moves:  # win if it can
        nb, i = drop(board, c, side)
        if win_at(nb, i):
            return c
    if level == "easy":
        # looks a little ahead, and plays like a child now and then
        scored = []
        for c in moves:
            nb, _ = drop(board, c, side)
            try:
                s = -searcher.search(nb, other(side), depth - 1, -WIN - 1, WIN + 1, 1)
            except _Timeout:
                s = 0
            scored.append((s + rng.randint(-120, 120), c))
        return max(scored)[1]
    # equal moves are told apart by the order they are tried in, which the seed shuffles a little
    moves = sorted(moves, key=lambda c: abs(c - 3) + rng.random() * 1.5)
    best = moves[0]
    for d in range(1, depth + 1):
        try:
            alpha, current = -WIN - 1, None
            order = [best] + [c for c in moves if c != best]
            for c in order:
                nb, _ = drop(board, c, side)
                score = -searcher.search(nb, other(side), d - 1, -WIN - 1, -alpha, 1)
                if current is None or score > alpha:
                    alpha, current = score, c
            best = current
            if abs(alpha) >= WIN - 50:
                break
        except _Timeout:
            break
    return best


def new_game(level="normal", first=YOU, seed=None):
    return {"board": "." * (COLS * ROWS), "turn": first, "first": first, "moves": 0, "last": None, "line": None,
            "over": None, "prev": None, "level": level if level in LEVELS else "normal",
            "seed": random.randrange(10 ** 6) if seed is None else seed}


class Game:
    """A game and the words of the language it is played in."""

    def __init__(self, g, words):
        self.g = g
        self.words = words

    def say(self, key, capital=True, **values):
        text = self.words["say"][key]
        if isinstance(text, list):
            text = random.Random(self.g["moves"]).choice(text)
        text = text.format(**values)
        return text[:1].upper() + text[1:] if capital else text

    def _said(self, utterance, key):
        from .spoken_numbers import _normalize
        said = f" {_normalize(utterance)} "
        return any(f" {_normalize(w)} " in said for w in self.words.get(key, []))

    def numbers(self, utterance):
        from .spoken_numbers import numbers_in
        return numbers_in(utterance, self.words.get("lang", "en"), top=20)

    def listing(self, items):
        items = [str(i) for i in items]
        if not items:
            return self.say("none", capital=False)
        if len(items) == 1:
            return items[0]
        return self.say("list", capital=False, items=", ".join(items[:-1]), last=items[-1])

    def count(self, side):
        return self.g["board"].count(side)

    def status(self):
        full = [c + 1 for c in range(COLS) if height(self.g["board"], c) == ROWS]
        text = self.say("status", you=self.count(YOU), me=self.count(EMKAY))
        if full:
            text += " " + self.say("full_columns", cols=self.listing(full))
        return text

    def prompt(self):
        return self.say("your_turn")

    def _play(self, side, c):
        g = self.g
        g["board"], i = drop(g["board"], c, side)
        g["moves"] += 1
        g["last"] = {"who": side, "col": c + 1, "cell": i}
        g["turn"] = other(side)
        line = win_at(g["board"], i)
        if line:
            g["line"] = line
            g["over"] = "won" if side == YOU else "lost"
            return self.say("you_win" if side == YOU else "i_win")
        if not free(g["board"]):
            g["over"] = "draw"
            return self.say("draw")
        return None

    def reply(self):
        g = self.g
        c = choose(g["board"], EMKAY, g["level"], g["seed"] + g["moves"])
        text = self.say("i_drop", col=c + 1)
        end = self._play(EMKAY, c)
        return text + " " + (end or self.prompt())

    def describe(self):
        g = self.g
        if g["over"]:
            return self.status()
        if g["moves"] == 0:
            intro = self.say("intro_rules")
            if g["turn"] == EMKAY:
                return intro + " " + self.say("i_start") + " " + self.reply()
            return intro + " " + self.prompt()
        if g["turn"] == EMKAY:
            return self.reply()
        if g["last"] and g["last"]["who"] == EMKAY:
            return self.say("i_dropped", col=g["last"]["col"]) + " " + self.prompt()
        return self.prompt()

    def handle(self, utterance):
        g = self.g
        if self._said(utterance, "help"):
            return self.say("help")
        if self._said(utterance, "undo"):
            if not g.get("prev"):
                return self.say("nothing_to_undo")
            prev = g["prev"]
            g.clear()
            g.update(prev)
            g["prev"] = None
            return self.say("undone") + " " + self.prompt()
        if self._said(utterance, "status_q"):
            return self.status() + " " + self.prompt()
        if self._said(utterance, "repeat"):
            last = g["last"]
            if last and last["who"] == EMKAY:
                return self.say("i_dropped", col=last["col"]) + " " + self.prompt()
            return self.prompt()
        if self._said(utterance, "hint"):
            return self.say("hint_col", col=choose(g["board"], YOU, "normal", g["seed"], budget=0.8) + 1)
        numbers = [n for n in self.numbers(utterance) if 1 <= n <= COLS]
        if not numbers:
            return self.say("say_column")
        c = numbers[-1] - 1
        if height(g["board"], c) == ROWS:
            return self.say("full", col=c + 1)
        g["prev"] = {k: v for k, v in g.items() if k != "prev"}
        text = self.say("you_drop", col=c + 1)
        end = self._play(YOU, c)
        if end:
            return text + " " + end
        return text + " " + self.reply()
