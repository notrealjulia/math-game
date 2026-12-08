# Glossary

Terms used by the game rules in `math_game/domain/`.

- **Game number**: a number a problem may use: 2–9, 11 and 12 (`NUMBERS`).
- **Big number**: a game number of 6 or more (`SMALLEST_BIG_NUMBER`).
- **Problem**: one multiplication task, `a x b`, where both are game numbers
  and at least one is a big number. Any other problem cannot be created.
  All allowed problems are listed in `PAIRS`, and each is equally likely.
- **Solution**: the product `a * b` of a problem.
- **Answer**: the whole number the player gives for a problem.
- **Correct**: an answer equal to the solution. Any other answer is wrong.
- **History**: the player's previous problems and answers, newest first.
  It is shown by the web UI and is not a game rule.
