class FixedProblems:
    """Stands in for random.Random: hands out the given (a, b) pairs in order."""

    def __init__(self, *pairs):
        self.pairs = list(pairs)

    def choice(self, _options):
        return self.pairs.pop(0)
