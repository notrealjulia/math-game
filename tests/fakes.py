class FixedNumbers:
    """Stands in for random.Random: hands out the given numbers in order."""

    def __init__(self, *numbers):
        self.numbers = list(numbers)

    def choice(self, _options):
        return self.numbers.pop(0)
