import random

import pytest

from math_game.domain.game import Problem, is_correct, new_problem, solution


@pytest.mark.parametrize("a, b", [(1, 6), (6, 1), (10, 7), (7, 13), (0, 0)])
def test_a_problem_only_uses_game_numbers(a, b):
    with pytest.raises(ValueError):
        Problem(a, b)


@pytest.mark.parametrize("a, b", [(2, 2), (5, 5), (3, 4), (4, 3)])
def test_a_problem_needs_one_number_of_6_or_more(a, b):
    with pytest.raises(ValueError):
        Problem(a, b)


@pytest.mark.parametrize("a, b", [(6, 2), (2, 6), (12, 12)])
def test_one_number_of_6_or_more_is_enough(a, b):
    assert Problem(a, b)


def test_new_problems_always_have_a_number_of_6_or_more():
    rng = random.Random(0)
    assert all(max(p.a, p.b) >= 6 for p in (new_problem(rng) for _ in range(1000)))


def test_new_problems_use_only_the_game_numbers():
    rng = random.Random(0)
    seen = set()
    for _ in range(1000):
        problem = new_problem(rng)
        seen |= {problem.a, problem.b}
    assert seen == {2, 3, 4, 5, 6, 7, 8, 9, 11, 12}


def test_solution_is_the_product():
    assert solution(Problem(3, 7)) == 21
    assert solution(Problem(12, 11)) == 132


def test_the_right_answer_is_correct():
    assert is_correct(Problem(3, 7), 21)


def test_a_wrong_answer_is_not_correct():
    assert not is_correct(Problem(3, 7), 20)
