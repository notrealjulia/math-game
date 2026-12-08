from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from string import Template
from urllib.parse import parse_qs

from math_game.domain.game import Problem, is_correct, new_problem, solution
from math_game.ui.feedback import feedback

HISTORY_SIZE = 20
MAX_BODY = 4096

PAGE = Template("""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Times Tables</title>
<link href="https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">
<style>
  :root {
    --bg-yellow: #fff1b8;
    --bg-pink: #ffc8d6;
    --bg-orange: #ffc59e;
    --window: #fff6e6;
    --ink: #6b4636;
    --light: #fffdf7;
    --dark: #c98f72;
    --button: #ffd6a5;
    --correct: #c7e8b5;
    --wrong: #ffb3a7;
    --hint: #fde8a6;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    min-height: 100vh;
    display: grid;
    justify-items: center;
    align-content: start;
    padding: 48px 16px 16px;
    font-family: "Space Mono", monospace;
    color: var(--ink);
    background: linear-gradient(160deg, var(--bg-yellow), var(--bg-pink), var(--bg-orange)) fixed;
  }
  main {
    width: min(440px, 100%);
    padding: 24px 20px;
    text-align: center;
    background: var(--window);
    border: 4px solid;
    border-color: var(--light) var(--dark) var(--dark) var(--light);
    box-shadow: 8px 8px 0 var(--dark);
  }
  .message {
    min-height: 44px;
    margin: 0 0 20px;
    padding: 12px;
    font-size: 15px;
    line-height: 1.4;
    border: 2px dashed var(--dark);
  }
  .message:empty { visibility: hidden; }
  .correct { background: var(--correct); }
  .wrong { background: var(--wrong); }
  .hint { background: var(--hint); }
  .problem { font-size: 38px; font-weight: 700; margin: 8px 0 24px; }
  form { display: flex; gap: 12px; justify-content: center; flex-wrap: wrap; }
  input, button { font: inherit; color: var(--ink); border: 4px solid; }
  input {
    width: 6ch;
    padding: 8px;
    font-size: 24px;
    text-align: center;
    background: var(--light);
    border-color: var(--dark) var(--light) var(--light) var(--dark);
    -moz-appearance: textfield;
  }
  input::-webkit-inner-spin-button, input::-webkit-outer-spin-button { -webkit-appearance: none; }
  button {
    padding: 10px 20px;
    font-size: 18px;
    font-weight: 700;
    background: var(--button);
    border-color: var(--light) var(--dark) var(--dark) var(--light);
    cursor: pointer;
  }
  button:active { border-color: var(--dark) var(--light) var(--light) var(--dark); }
  input:focus-visible, button:focus-visible { outline: 3px dotted var(--ink); outline-offset: 3px; }
  .history {
    list-style: none;
    margin: 24px 0 0;
    padding: 16px 0 0;
    max-height: 220px;
    overflow-y: auto;
    border-top: 2px dashed var(--dark);
    font-size: 15px;
  }
  .history li { padding: 8px; margin-bottom: 6px; }
  .history s { opacity: .6; }
</style>
</head>
<body>
  <main>
    <p class="message $mood" role="status">$message</p>
    <p class="problem">$a x $b =</p>
    <form method="post" action="/">
      <input type="hidden" name="a" value="$a">
      <input type="hidden" name="b" value="$b">
      <input type="hidden" name="history" value="$history_value">
      <input type="number" name="answer" aria-label="Your answer" required autofocus autocomplete="off">
      <button type="submit">OK</button>
    </form>
    $history_list
  </main>
</body>
</html>
""")


# History lives in a hidden form field as "a,b,answer;a,b,answer;...", newest first.
# It comes from the browser, so it is parsed back to ints only and never echoed raw.
def parse_history(text: str) -> list[tuple[Problem, int]]:
    entries = []
    for item in text.split(";"):
        try:
            a, b, answer = (int(n) for n in item.split(","))
            entries.append((Problem(a, b), answer))
        except ValueError:
            continue
    return entries[:HISTORY_SIZE]


def encode_history(entries: list[tuple[Problem, int]]) -> str:
    return ";".join(f"{p.a},{p.b},{answer}" for p, answer in entries)


def history_list(entries: list[tuple[Problem, int]]) -> str:
    rows = []
    for p, answer in entries:
        if is_correct(p, answer):
            rows.append(f'<li class="correct">{p.a} x {p.b} = {answer} &#10003;</li>')
        else:
            rows.append(f'<li class="wrong">{p.a} x {p.b} = <s>{answer}</s> {solution(p)} &#10007;</li>')
    return f'<ul class="history" aria-label="Previous answers">{"".join(rows)}</ul>' if rows else ""


def render(problem: Problem, history: list, message: str = "", mood: str = "") -> bytes:
    return PAGE.substitute(
        a=problem.a,
        b=problem.b,
        message=message,
        mood=mood,
        history_value=encode_history(history),
        history_list=history_list(history),
    ).encode()


def content_length(headers) -> int:
    """How many body bytes to read: 0 when missing or invalid, never more than MAX_BODY."""
    try:
        length = int(headers.get("Content-Length", 0))
    except ValueError:
        return 0
    return min(max(length, 0), MAX_BODY)


def answer_page(form: dict[str, list[str]], rng) -> bytes:
    """The page shown after the player submits the answer form."""
    history = parse_history(form.get("history", [""])[0])
    try:
        problem = Problem(int(form["a"][0]), int(form["b"][0]))
    except (KeyError, ValueError):
        return render(new_problem(rng), history)
    try:
        answer = int(form["answer"][0])
    except (KeyError, ValueError):
        return render(problem, history, "Please type a whole number.", "hint")
    history = [(problem, answer)] + history[: HISTORY_SIZE - 1]
    mood = "correct" if is_correct(problem, answer) else "wrong"
    return render(new_problem(rng), history, feedback(problem, answer), mood)


def make_handler(rng):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_page(render(new_problem(rng), []))

        def do_POST(self):
            body = self.rfile.read(content_length(self.headers))
            form = parse_qs(body.decode(errors="replace"))
            self.send_page(answer_page(form, rng))

        def send_page(self, body: bytes):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    return Handler


def server_address(environ) -> tuple[str, int]:
    """Where to listen, from the HOST and PORT settings. Defaults to this computer only."""
    return environ.get("HOST", "127.0.0.1"), int(environ.get("PORT", "8000"))


def run(rng, address: tuple[str, int] = ("127.0.0.1", 8000)) -> None:
    server = ThreadingHTTPServer(address, make_handler(rng))
    host, port = address
    print(f"Game running at http://{host}:{port}  (Ctrl+C to stop)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nBye!")
