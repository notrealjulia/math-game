import os
import random
import sys

if sys.argv[1:] == ["web"]:
    from math_game.ui.web import run, server_address

    run(random.Random(), server_address(os.environ))
else:
    from math_game.ui.terminal import run

    run(random.Random())
