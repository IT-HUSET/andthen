"""The stop rule for a repeated A/B of one case: when to stop starting cells.

Pure logic, no I/O, so `evals.compare` drives it with live cells and the tests
drive it with scripted landings. Each arm's pass rate gets a Beta(1,1)
posterior; at every PEEK-th outcome per arm the rule asks whether the arms
differ, are the same within MARGIN, or neither. A fixed N read once reports a
coin flip as a verdict; this rule says "undecided" when the evidence is.

Outcomes are read in submission order, never landing order: a FAIL that does
the whole run lands minutes after a PASS that stops at its question, so the
first k cells to land over-represent PASS. Peek k therefore waits until each
arm's first k outcomes, by index, have all landed - an ERROR skipped, because
it says nothing about the subject. An arm starts cells only up to the next peek,
plus one per ERROR it has landed, so a decisive peek leaves no cell running and
a wide pool cannot spend the cap while the prefix waits on a slow cell. When
ERRORs leave an arm short of the cap's peek, the last look, once every cell the
cap allows has landed, is at the outcomes both arms have. An arm reaching the
error limit without an outcome pauses new starts. A counted outcome resumes the
queue; only a drained queue can stop for lack of one.

Computed by integration on a fixed grid, not by sampling, so a verdict never
depends on a seed. Python 3 standard library only, 3.9-compatible.
"""

import functools
import math

ARMS = ("candidate", "baseline")
CAP = 20
PEEK = 5
# P(candidate better) at or beyond this, either way, is a difference.
DIFFERENCE = 0.99
# P(|difference| < MARGIN) at or above this is "no difference of MARGIN or more".
SAME = 0.95
MARGIN = 0.2
# An arm with this many errors and no counted outcome pauses new starts.
STUCK = 3

# Midpoints of GRID cells; MARGIN is a whole number of cells, so F(x ± MARGIN)
# lands on the same lattice and each posterior is two sums over one table.
GRID = 1000
SHIFT = int(round(MARGIN * GRID))


@functools.lru_cache(maxsize=None)
def _density(passes, n):
    a, b = passes + 1, n - passes + 1
    scale = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
    return tuple(math.exp(scale + (a - 1) * math.log(x) + (b - 1) * math.log1p(-x)) / GRID
                 for x in ((i + 0.5) / GRID for i in range(GRID)))


@functools.lru_cache(maxsize=None)
def _cdf(passes, n):
    """F at the midpoints i in [-SHIFT, GRID + SHIFT), offset by SHIFT. Integer
    Beta parameters make F a binomial tail: P(Beta(a, b) <= x) = P(Bin(a+b-1, x) >= a)."""
    a, top = passes + 1, n + 1

    def at(x):
        if x <= 0:
            return 0.0
        if x >= 1:
            return 1.0
        return sum(math.comb(top, j) * x ** j * (1 - x) ** (top - j)
                   for j in range(a, top + 1))

    return tuple(at((i + 0.5) / GRID) for i in range(-SHIFT, GRID + SHIFT))


@functools.lru_cache(maxsize=None)
def posterior(cand_passes, cand_n, base_passes, base_n):
    """(P(candidate rate > baseline rate), P(|difference| < MARGIN))."""
    density, cdf = _density(cand_passes, cand_n), _cdf(base_passes, base_n)
    better = sum(f * cdf[i + SHIFT] for i, f in enumerate(density))
    same = sum(f * (cdf[i + 2 * SHIFT] - cdf[i]) for i, f in enumerate(density))
    return better, same


def verdict(cand_passes, cand_n, base_passes, base_n):
    """'better', 'worse', 'same', or None for not yet decided."""
    better, same = posterior(cand_passes, cand_n, base_passes, base_n)
    if better >= DIFFERENCE:
        return "better"
    if better <= 1 - DIFFERENCE:
        return "worse"
    return "same" if same >= SAME else None


class Comparison:
    """The queue's state: which arm starts next, what has landed, and the
    decision once there is one. An outcome is True (pass), False (fail), or
    None (no outcome: an ERROR, or a cell that never reached the counted criterion)."""

    def __init__(self, cap=CAP):
        self.cap = cap
        self.started = dict((arm, 0) for arm in ARMS)
        self.landed = dict((arm, {}) for arm in ARMS)
        self.peek = min(PEEK, cap)
        self.decision = None

    def errors(self, arm):
        """Landed cells with no outcome: an ERROR, or a judge that never reached
        the counted criterion."""
        return sum(1 for outcome in self.landed[arm].values() if outcome is None)

    def in_flight(self):
        return sum(self.started[arm] - len(self.landed[arm]) for arm in ARMS)

    def next_arm(self):
        """The arm whose next cell may start now, or None. Arms alternate,
        candidate first, each bounded by the cap and by the next peek - widened
        by its ERRORs, since each one pushes that peek's last outcome one index
        further out."""
        if self.decision or any(self._may_be_stuck(arm) for arm in ARMS):
            return None
        open_arms = [arm for arm in ARMS if self.started[arm] < min(
            self.cap, self.peek + self.errors(arm))]
        return min(open_arms, key=lambda arm: self.started[arm]) if open_arms else None

    def start(self, arm):
        """Book the arm's next cell and return its index."""
        self.started[arm] += 1
        return self.started[arm] - 1

    def _may_be_stuck(self, arm):
        landed = self.landed[arm]
        return len(landed) >= STUCK and all(outcome is None for outcome in landed.values())

    def prefix(self, arm):
        """The arm's outcomes in index order, up to its first cell still running."""
        outcomes = []
        for index in range(self.started[arm]):
            if index not in self.landed[arm]:
                break
            if self.landed[arm][index] is not None:
                outcomes.append(self.landed[arm][index])
        return outcomes

    def land(self, arm, index, outcome):
        """Record one cell's outcome and settle every peek it completes. A cell
        landing after the decision is recorded but cannot change it."""
        self.landed[arm][index] = outcome
        while self.decision is None and self._step():
            pass
        return self.decision

    def _step(self):
        """Settle the next peek if its outcomes are in. True when it moved on."""
        prefixes = dict((arm, self.prefix(arm)) for arm in ARMS)
        k = self.peek
        if all(len(prefixes[arm]) >= k for arm in ARMS):
            found = verdict(sum(prefixes["candidate"][:k]), k,
                            sum(prefixes["baseline"][:k]), k)
            if found or k >= self.cap:
                self._decide(found or "undecided", prefixes, k)
                return False
            self.peek = min(k + PEEK, self.cap)
            return True
        if self.in_flight() == 0 and self.next_arm() is None:
            stuck = [arm for arm in ARMS if self._may_be_stuck(arm)]
            if stuck:
                self._decide("stuck", prefixes, stuck=stuck)
                return False
            # Every cell the cap allows has landed and ERRORs left the cap's peek
            # short, so the last look is at the outcomes both arms have.
            n = min(len(prefixes[arm]) for arm in ARMS)
            found = verdict(sum(prefixes["candidate"][:n]), n,
                            sum(prefixes["baseline"][:n]), n) if n else None
            self._decide(found or "undecided", prefixes, n)
        return False

    def _decide(self, found, prefixes, k=None, stuck=()):
        n = k if k is not None else min(len(prefixes[arm]) for arm in ARMS)
        counts = dict((arm, (sum(prefixes[arm][:n]), n)) for arm in ARMS)
        better = posterior(*(counts["candidate"] + counts["baseline"]))[0] if n else None
        self.decision = {"verdict": found, "perArm": n, "candidate": counts["candidate"],
                         "baseline": counts["baseline"], "pBetter": better,
                         "stuck": list(stuck)}
