from fakes import FixedProblems

from math_game.ui.terminal import run


def play(typed, *pairs):
    """Play a terminal game with scripted input; return everything shown."""
    typed = list(typed)
    shown = []

    def read(prompt):
        shown.append(prompt)
        if not typed:
            raise EOFError
        return typed.pop(0)

    run(FixedProblems(*pairs), read=read, write=lambda text="": shown.append(text))
    return shown


def test_a_correct_answer_says_correct_and_moves_on():
    shown = play(["21", "q"], (3, 7), (4, 8))
    assert shown[1:4] == ["3 x 7 = ", "correct", "4 x 8 = "]


def test_a_wrong_answer_shows_the_solution():
    shown = play(["20", "q"], (3, 7), (4, 8))
    assert "wrong, the answer is 21" in shown


def test_text_that_is_not_a_number_asks_the_same_problem_again():
    shown = play(["abc", "21", "q"], (3, 7), (4, 8))
    assert shown[1:5] == ["3 x 7 = ", "Please type a whole number (or q to quit).", "3 x 7 = ", "correct"]


def test_q_quits():
    shown = play(["q"], (3, 7))
    assert shown[-1] == "Bye!"


def test_end_of_input_quits():
    shown = play([], (3, 7))
    assert shown[-1] == "Bye!"
