from itertools import combinations


def solve(game):
    """Find a shortest solution by testing subsets of distinct cell presses in increasing size."""
    cells = [(r, c) for r in range(game.h) for c in range(game.w)]
    for count in range(len(cells) + 1):
        for subset in combinations(cells, count):
            candidate = game.copy()
            for r, c in subset:
                candidate.apply_move(r, c)
            if candidate.is_solved():
                return list(subset)
    return None