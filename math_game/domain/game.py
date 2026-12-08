from dataclasses import dataclass

NUMBERS = (2, 3, 4, 5, 6, 7, 8, 9, 11, 12)
SMALLEST_BIG_NUMBER = 6

# Every problem the game may ask: both numbers are game numbers and at least
# one of them is SMALLEST_BIG_NUMBER or more.
PAIRS = tuple(
    (a, b) for a in NUMBERS for b in NUMBERS if max(a, b) >= SMALLEST_BIG_NUMBER
)


@dataclass(frozen=True)
class Problem:
    a: int
    b: int

    def __post_init__(self):
        if (self.a, self.b) not in PAIRS:
            raise ValueError(f"{self.a} x {self.b} is not a problem this game asks")


def new_problem(rng) -> Problem:
    return Problem(*rng.choice(PAIRS))


def solution(problem: Problem) -> int:
    return problem.a * problem.b


def is_correct(problem: Problem, answer: int) -> bool:
    return solution(problem) == answer
