import importlib.util
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent
SOLVERS_DIR = BASE_DIR / "solvers"

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from model import FlipGame


def prompt_int(prompt, min_value=None, max_value=None):
    """Prompt until the user enters an integer within the optional bounds."""
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
        except ValueError:
            print("Please enter a valid integer.")
            continue
        if min_value is not None and value < min_value:
            print(f"Value must be at least {min_value}.")
            continue
        if max_value is not None and value > max_value:
            print(f"Value must be at most {max_value}.")
            continue
        return value


def prompt_board(w, h):
    """Ask the user to either enter a board manually or generate a scrambled one."""
    while True:
        choice = input("Initial board — type 'manual' or 'random': ").strip().lower()
        if choice in ("manual", "random"):
            break
        print("Please enter 'manual' or 'random'.")

    if choice == "random":
        k = prompt_int("Number of random scramble moves (k >= 0): ", min_value=0)
        seed_raw = input("Optional integer seed (press Enter for none): ").strip()
        seed = None
        if seed_raw:
            while True:
                try:
                    seed = int(seed_raw)
                    break
                except ValueError:
                    seed_raw = input("Invalid seed. Enter an integer or press Enter for none: ").strip()
                    if not seed_raw:
                        seed = None
                        break
        game = FlipGame(w, h)
        game.scramble(k, seed=seed)
        return game

    print(f"Enter {h} rows (0-indexed: rows 0 to {h - 1}), each with {w} values of 0 or 1 (e.g. '1 0 1' or '101'):")
    rows = []
    for r in range(h):
        while True:
            raw = input(f"Row {r}: ").strip()
            tokens = raw.split()
            if len(tokens) == 1 and len(tokens[0]) == w and all(ch in "01" for ch in tokens[0]):
                rows.append([int(ch) for ch in tokens[0]])
                break
            if len(tokens) == w and all(tok in ("0", "1") for tok in tokens):
                rows.append([int(tok) for tok in tokens])
                break
            print(f"Invalid row. Expected {w} values of 0 or 1.")
    return FlipGame(w, h, rows)


def discover_solvers():
    """Auto-discover solver modules in solvers/ that expose a callable solve(game)."""
    solvers = {}
    if not SOLVERS_DIR.is_dir():
        return solvers
    for path in sorted(SOLVERS_DIR.glob("*.py")):
        if path.name.startswith("_"):
            continue
        spec = importlib.util.spec_from_file_location(f"solvers.{path.stem}", path)
        if spec is None or spec.loader is None:
            continue
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        solve_fn = getattr(module, "solve", None)
        if callable(solve_fn):
            solvers[path.stem] = solve_fn
    return solvers


def run_user_mode(game):
    """Run interactive play until the board is solved or the user quits."""
    print("\nInitial board:")
    game.print_board()
    if game.is_solved():
        print("Board is already solved! (0 moves)")
        return

    moves = 0
    while not game.is_solved():
        raw = input(
            f"\nEnter move as 'row col' (0-indexed: row 0..{game.h - 1}, col 0..{game.w - 1}) or 'q' to quit: "
        ).strip()
        if raw.lower() == "q":
            print(f"Quit after {moves} move(s).")
            return
        parts = raw.split()
        if len(parts) != 2:
            print("Please enter two integers separated by a space, or 'q'.")
            continue
        try:
            r, c = int(parts[0]), int(parts[1])
        except ValueError:
            print("Coordinates must be integers.")
            continue
        if not (0 <= r < game.h and 0 <= c < game.w):
            print(f"Coordinates out of range. Row must be 0..{game.h - 1}, col must be 0..{game.w - 1}.")
            continue
        game.apply_move(r, c)
        moves += 1
        print(f"\nAfter move {moves} at ({r}, {c}):")
        game.print_board()

    print(f"\nSolved in {moves} move(s)!")


def run_solver_mode(game):
    """Let the user choose an auto-discovered solver and replay its solution step by step."""
    solvers = discover_solvers()
    if not solvers:
        print(f"No solvers found in {SOLVERS_DIR}.")
        return

    names = list(solvers.keys())
    print("\nAvailable solvers:")
    for idx, name in enumerate(names, start=1):
        print(f"  {idx}. {name}")

    while True:
        choice = input("Pick a solver by number or name: ").strip()
        if choice in solvers:
            selected_name = choice
            break
        if choice.isdigit():
            idx = int(choice)
            if 1 <= idx <= len(names):
                selected_name = names[idx - 1]
                break
        print("Invalid selection. Enter a listed number or solver name.")

    print("\nInitial board:")
    game.print_board()

    moves = solvers[selected_name](game.copy())
    if moves is None:
        print(f"\nSolver '{selected_name}' found no solution.")
        return

    for step, (r, c) in enumerate(moves, start=1):
        game.apply_move(r, c)
        print(f"\nStep {step}: press ({r}, {c}) (0-indexed)")
        game.print_board()

    print(f"\nSolved: {game.is_solved()} | Moves used: {len(moves)}")


def main():
    """Entry point for the interactive Flip puzzle program."""
    print("Flip Puzzle (0 = black, 1 = white, goal = all 1s, 0-indexed coordinates)\n")
    w = prompt_int("Board width (w > 0): ", min_value=1)
    h = prompt_int("Board height (h > 0): ", min_value=1)
    game = prompt_board(w, h)

    while True:
        mode = input("Select mode ('user' or 'solver'): ").strip().lower()
        if mode in ("user", "solver"):
            break
        print("Please enter 'user' or 'solver'.")

    if mode == "user":
        run_user_mode(game)
    else:
        run_solver_mode(game)


if __name__ == "__main__":
    main()