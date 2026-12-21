import random

GOAL = 1


class FlipGame:
    """Models the Flip puzzle on a w x h grid where 0 is black and 1 is white."""

    def __init__(self, w, h, board=None):
        """Initialize a w x h board, defaulting to the solved state (all GOAL)."""
        if w <= 0 or h <= 0:
            raise ValueError("Board width and height must be positive integers.")
        self.w = w
        self.h = h
        if board is None:
            self.board = [[GOAL for _ in range(w)] for _ in range(h)]
        else:
            if len(board) != h or any(len(row) != w for row in board):
                raise ValueError(f"Board must have dimensions {h} rows x {w} columns.")
            if any(cell not in (0, 1) for row in board for cell in row):
                raise ValueError("Board cells must contain only 0 or 1.")
            self.board = [[cell for cell in row] for row in board]

    def build_matrix(self):
        """Return the n x n GF(2) matrix A (n = w*h) where column j is the effect of pressing cell j."""
        n = self.w * self.h
        matrix = [[0] * n for _ in range(n)]
        for r in range(self.h):
            for c in range(self.w):
                col = r * self.w + c
                for dr, dc in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < self.h and 0 <= nc < self.w:
                        row = nr * self.w + nc
                        matrix[row][col] = 1
        return matrix

    def apply_move(self, r, c):
        """Flip cell (r, c) and its orthogonal neighbours within bounds."""
        if not (0 <= r < self.h and 0 <= c < self.w):
            raise ValueError(f"Move ({r}, {c}) is out of bounds for {self.h}x{self.w} board.")
        for dr, dc in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.h and 0 <= nc < self.w:
                self.board[nr][nc] ^= 1

    def is_solved(self):
        """Return True if every cell equals GOAL."""
        return all(cell == GOAL for row in self.board for cell in row)

    def copy(self):
        """Return an independent copy of the game."""
        return FlipGame(self.w, self.h, [row[:] for row in self.board])

    def print_board(self):
        """Print the 0/1 grid with aligned 0-indexed row and column headers."""
        col_width = max(1, len(str(self.w - 1)))
        row_width = max(1, len(str(self.h - 1)))
        header = " " * (row_width + 3) + " ".join(f"{c:>{col_width}}" for c in range(self.w))
        print(header)
        print(" " * (row_width + 1) + "-" * (len(header) - row_width - 1))
        for r, row in enumerate(self.board):
            cells = " ".join(f"{cell:>{col_width}}" for cell in row)
            print(f"{r:>{row_width}} | {cells}")

    def scramble(self, k, seed=None):
        """Reset to a solved board, apply k random moves, and return the list of moves."""
        if k < 0:
            raise ValueError("Number of scramble moves must be non-negative.")
        self.board = [[GOAL for _ in range(self.w)] for _ in range(self.h)]
        rng = random.Random(seed)
        moves = []
        for _ in range(k):
            move = (rng.randrange(self.h), rng.randrange(self.w))
            self.apply_move(*move)
            moves.append(move)
        return moves


def _run_tests():
    """Run basic sanity checks on FlipGame."""
    game = FlipGame(3, 3)
    assert game.is_solved()

    initial = [row[:] for row in game.board]
    game.apply_move(1, 1)
    assert not game.is_solved()
    game.apply_move(1, 1)
    assert game.board == initial

    scramble_moves = game.scramble(6, seed=42)
    for r, c in scramble_moves:
        game.apply_move(r, c)
    assert game.is_solved()

    matrix = game.build_matrix()
    assert len(matrix) == 9 and all(len(row) == 9 for row in matrix)
    assert matrix[4][4] == 1 and matrix[1][4] == 1 and matrix[0][4] == 0

    print("All FlipGame tests passed.")


if __name__ == "__main__":
    _run_tests()