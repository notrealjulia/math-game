import re
import threading
import urllib.parse
import urllib.request
from http.server import ThreadingHTTPServer

import pytest
from fakes import FixedProblems

from math_game.ui.web import answer_page, content_length, make_handler, server_address


def submit(a, b, answer, history="", next_pairs=((4, 8),)):
    """Submit an answer the way the browser form does; return the page as text."""
    form = {"a": [str(a)], "b": [str(b)], "answer": [str(answer)], "history": [history]}
    return answer_page(form, FixedProblems(*next_pairs)).decode()


def message(page):
    return re.search(r'role="status">(.*?)</p>', page).group(1)


def problem(page):
    return re.search(r'class="problem">(.*?)</p>', page).group(1)


def history(page):
    return [re.sub(r"<.*?>", "", item) for item in re.findall(r"<li[^>]*>(.*?)</li>", page)]


def test_a_correct_answer_says_correct_and_shows_the_next_problem():
    page = submit(3, 7, 21)
    assert message(page) == "correct"
    assert problem(page) == "4 x 8 ="


def test_a_wrong_answer_shows_the_solution():
    page = submit(3, 7, 20)
    assert message(page) == "wrong, the answer is 21"


def test_text_that_is_not_a_number_keeps_the_same_problem():
    page = submit(3, 7, "abc")
    assert message(page) == "Please type a whole number."
    assert problem(page) == "3 x 7 ="


def test_answers_are_added_to_the_history_newest_first():
    page = submit(4, 8, 31, history="3,7,21")
    assert history(page) == ["4 x 8 = 31 32 &#10007;", "3 x 7 = 21 &#10003;"]


def test_the_history_keeps_the_last_twenty_answers():
    page = submit(3, 7, 21, history=";".join(["2,6,12"] * 25))
    assert len(history(page)) == 20


def test_a_tampered_problem_starts_a_new_one():
    page = submit(1, 500, 500)
    assert problem(page) == "4 x 8 ="
    assert history(page) == []


def test_tampered_history_entries_are_dropped():
    page = submit(3, 7, 21, history="<script>,1,2;1,500,500;2,2,4;2,6,12")
    assert history(page) == ["3 x 7 = 21 &#10003;", "2 x 6 = 12 &#10003;"]
    assert "<script>" not in page


@pytest.fixture
def server():
    """A real game server on a free port, serving 3 x 7 first."""
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(FixedProblems((3, 7), (4, 8))))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{httpd.server_port}/"
    httpd.shutdown()
    httpd.server_close()


def test_the_first_page_shows_a_problem(server):
    page = urllib.request.urlopen(server, timeout=5).read().decode()
    assert problem(page) == "3 x 7 ="


def test_posting_an_answer_shows_feedback(server):
    data = urllib.parse.urlencode({"a": 3, "b": 7, "answer": 21, "history": ""}).encode()
    page = urllib.request.urlopen(server, data, timeout=5).read().decode()
    assert message(page) == "correct"


@pytest.mark.parametrize(
    "header, length",
    [(None, 0), ("12", 12), ("abc", 0), ("-5", 0), ("99999", 4096)],
)
def test_the_request_body_length_is_checked(header, length):
    headers = {} if header is None else {"Content-Length": header}
    assert content_length(headers) == length


def test_the_server_listens_on_this_computer_by_default():
    assert server_address({}) == ("127.0.0.1", 8000)


def test_the_server_address_comes_from_host_and_port_settings():
    assert server_address({"HOST": "0.0.0.0", "PORT": "8181"}) == ("0.0.0.0", 8181)


def test_a_port_that_is_not_a_number_stops_the_server_starting():
    with pytest.raises(ValueError):
        server_address({"PORT": "abc"})
