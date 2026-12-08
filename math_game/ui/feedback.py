from math_game.domain.game import Problem, is_correct, solution


def feedback(problem: Problem, answer: int) -> str:
    """What every UI tells the player after an answer."""
    if is_correct(problem, answer):
        return "correct"
    return f"wrong, the answer is {solution(problem)}"
