from math_game.domain.game import new_problem
from math_game.ui.feedback import feedback


def ask_number(prompt: str, read, write) -> int | None:
    """Ask until a whole number is typed. Returns None if the user quits."""
    while True:
        text = read(prompt).strip()
        if text.lower() == "q":
            return None
        try:
            return int(text)
        except ValueError:
            write("Please type a whole number (or q to quit).")


def run(rng, read=input, write=print) -> None:
    write("Multiply the numbers. Type q to quit.")
    try:
        while True:
            problem = new_problem(rng)
            answer = ask_number(f"{problem.a} x {problem.b} = ", read, write)
            if answer is None:
                break
            write(feedback(problem, answer))
    except (KeyboardInterrupt, EOFError):
        write()
    write("Bye!")
