from dataclasses import dataclass

NUMBERS = (2, 3, 4, 5, 6, 7, 8, 9, 11, 12)


@dataclass(frozen=True)
class Problem:
    a: int
    b: int

    def __post_init__(self):
        if self.a not in NUMBERS or self.b not in NUMBERS:
            raise ValueError(f"{self.a} x {self.b} uses a number outside the game")


def new_problem(rng) -> Problem:
    return Problem(rng.choice(NUMBERS), rng.choice(NUMBERS))


def solution(problem: Problem) -> int:
    return problem.a * problem.b


def is_correct(problem: Problem, answer: int) -> bool:
    return solution(problem) == answer
